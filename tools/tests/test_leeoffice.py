"""Job 13 · Down one floor. Geometry and live scoring on a simulated dispatch."""
from harness import (Engine, RECORD, briefing_lines, check, footprint_columns, occupy_footprint,
                     set_footprint_share, start)
from stock_layout import check_layer, check_scene, entities, tagged

LAYER = "leeoffice-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7;"
          "best.islatents=7;best.quilezbypass=8;best.beachbar=8")
LAB = "dc_office_lab"
WALL = "dc_office_wall"
LOWER = "dc_office_lower"
GREEN = "dc_office_green"
# A110/A183. Point fires only, no spread model.
FIRE_STUB = """
function QueryAabbFireCount(lo, hi)
    local p = engine.fire
    if not p then return 0 end
    for i = 1, 3 do if p[i] < lo[i] or p[i] > hi[i] then return 0 end end
    return 1
end
"""


def site(multiplayer=False):
    engine = Engine({RECORD: CAREER}, [LAYER], "leeoffice", multiplayer, (1, 2) if multiplayer else (0,),
                    extra_lua=FIRE_STUB)
    engine.load("career.lua")
    engine.e.occupied[engine.handle(WALL)] = 9
    engine.e.occupied[engine.handle(LOWER)] = 3.9
    occupy_footprint(engine, LAB, top=7.2)
    start(engine)
    engine.tick()
    check(engine.lua.globals().shared.jobError is None, "office loads at the 65-point minimum")
    return engine


def sample(engine):
    engine.lua.globals().server.tick(5.1)
    return engine.lua.globals().shared.awards


def clear(engine):
    engine.e.occupied[engine.handle(WALL)] = 6.65
    engine.e.occupied[engine.handle(LOWER)] = 2.45
    set_footprint_share(engine, LAB, 0.90, top=7.2)
    engine.e.fire = None


def test_layout():
    check_scene("leeoffice", "leeoffice.xml", LAYER, "leeoffice", {GREEN: 2},
                kept=['object="long_wall_metal-security"', 'object="long_wall"', 'object="stairs"',
                      'object="acoustic_panels"', 'gastank_red_narrow.vox'])
    check_layer("leeoffice", LAYER, [(WALL, WALL + "_floor", 0.55, None), (LOWER, LOWER + "_floor", 0.45, None)],
                {"dc_abort unbreakable", "dc_office_supply unbreakable"})
    found = entities(LAYER)
    for tag, lower, upper in [
            (WALL, [59.3, 6.15, -2.5], [59.85, 9, 10.3]),
            (LAB, [59.85, 6.15, -2.4], [63.85, 8.65, 9.5]),
            (LOWER, [59.9, 2.05, 1], [63.75, 5.3, 6.3]),
            ("dc_office_fire", [59.9, 2, 1], [63.75, 5.3, 6.3])]:
        box = tagged(found, tag)[0]
        check(all(abs(a - b) < 1e-5 for a, b in zip(box["lower"] + box["upper"], lower + upper)),
              tag + " matches the surveyed cut")
    for tag in ("dc_spawn", "dc_abort", "dc_office_supply"):
        for entity in tagged(found, tag):
            x, y, z = entity["pos"]
            check(58.7 < x < 63.4 and 2 <= y <= 2.1 and -9.45 < z < -7, tag + " stays on the clear landing")


def test_work():
    engine = site()
    lines = briefing_lines(engine, "leeoffice")
    for label in ("Lower Long wall to 0.55 m", "Clear 90% of Office fittings above 0.35 m",
                  "Lower Understorey to 0.45 m", "Put out all fires: Lower shelves", "Keep all 2 Green walls intact"):
        check(label in lines, "briefing shows " + label)
    check(engine.e.tools["0:wire"] and engine.e.ammo["0:wire"] == 6, "default wires available")
    cols = footprint_columns(engine, LAB)
    check(len(cols) == 768, "office has a 16 by 48 grid")
    awards = sample(engine)
    check(all(not awards[1].conditions[i]["pass"] for i in (1, 2, 3)) and awards[1].conditions[4]["pass"],
          "three work areas start blocked and no fire is seeded")
    clear(engine)
    check(sample(engine)[1]["pass"], "both limits and 692 of 768 clear columns pass")
    engine.e.occupied[cols[691]] = 7.1
    check(engine.finish() is None, "one fewer cleared column blocks submission")
    for tag, level in ((WALL, 6.66), (LOWER, 2.46)):
        clear(engine)
        engine.e.occupied[engine.handle(tag)] = level
        check(engine.finish() is None, tag + " one centimetre above the limit blocks submission")
    clear(engine)
    engine.e.fire = engine.lua.table_from([63, 6.4, 4])
    check(sample(engine)[1]["pass"], "upper fire is outside the lower inspection")
    engine.e.fire = engine.lua.table_from([63, 2.1, 4])
    check(not sample(engine)[1].conditions[4]["pass"] and engine.finish() is None, "lower fire blocks handoff")
    engine.e.fire = None
    check(sample(engine)[1]["pass"], "extinction clears inspection")
    engine.e.fire = engine.lua.table_from([63.5, 3.7, 5])
    check(engine.finish() is None, "new fire on the tank shelf blocks a fresh handoff")
    clear(engine)
    engine.e.occupied[engine.handle(LOWER)] = 3.3
    check(engine.finish() is None, "a plank dropped from upstairs blocks the lower floor again")
    clear(engine)
    result = engine.finish()
    check(result and result.points == 12 and "best.leeoffice=12" in engine.reg(RECORD), "intact walls pay 8 + 4")


def test_seals_and_stock():
    for index in (0, 1):
        engine = site()
        clear(engine)
        wall = engine.handles(GREEN)[index]
        shape = engine.e.entities[wall]
        if index == 0:
            shape.pos = engine.lua.table_from([shape.pos[1] + 0.3, shape.pos[2], shape.pos[3]])
        else:
            engine.e.voxels[wall] = int(shape.voxels * 0.9)
        check(sample(engine)[2].conditions[1].text == "1 / 2 intact", "one green wall lost")
        result = engine.finish()
        check(result and result.points == 8, "lost wall leaves the required eight available")
    crew = site(multiplayer=True)
    crew.e.aim[2] = crew.handle("dc_office_supply")
    crew.press(2, "interact")
    crew.tick()
    for tool, total in (("wire", 10), ("blowtorch", 40)):
        check(sum(crew.e.ammo[f"{player}:{tool}"] for player in (1, 2)) == total, "shared refill for " + tool)


def run():
    test_layout()
    test_work()
    test_seals_and_stock()
