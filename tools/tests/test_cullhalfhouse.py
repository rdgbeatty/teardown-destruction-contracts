"""Job 15, Half a house. The stock lamp is a stand-in. No wall physics are simulated."""
from harness import Engine, RECORD, briefing_lines, check, start
from stock_layout import check_layer, check_scene, entities, overlaps, tagged
from test_measure import clear_piles, pile

LAYER = "cullhalfhouse-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7;"
          "best.islatents=7;best.quilezbypass=8;best.beachbar=8;best.leeoffice=8;best.villapitlane=9")
LIGHT = "dc_half_light"
SLAB = "dc_half_slab"
# Zone tag, stock top, passing top (world Y), surveyed stock bounds.
TARGETS = [
    ("dc_half_end", 18.8, 13.05, ([7.5, 12.5, -21.2], [14.7, 18.8, -21])),
    ("dc_half_return", 18.8, 13.05, ([14.5, 12.5, -21], [14.7, 18.8, -7.9])),
    ("dc_half_pile", 14.3, 12.65, ([5.68, 13.3, -21.32], [7.1, 14.3, -20.09])),
]


def site(multiplayer=False):
    engine = Engine({RECORD: CAREER}, [LAYER], "cullhalfhouse", multiplayer, (1, 2) if multiplayer else (0,))
    engine.load("career.lua")
    for tag, top, _, _ in TARGETS:
        engine.e.occupied[engine.handle(tag)] = top
    start(engine)
    engine.tick()
    check(engine.lua.globals().shared.jobError is None, "the site loads at 82 points")
    return engine


def sample(engine):
    engine.lua.globals().server.tick(5.1)
    return engine.lua.globals().shared.awards


def clear(engine):
    for tag, _, limit, _ in TARGETS:
        engine.e.occupied[engine.handle(tag)] = limit


def test_layout():
    check_scene("cullhalfhouse", "cullhalfhouse.xml", LAYER, "cullhalfhouse", {LIGHT: 1},
                kept=['size="80 4 143"', 'name="wall 1"', 'name="wall 2"', 'name="wall 3"', 'name="wall 4"',
                      'name="longbeam 2"', 'floor_spotlight_industrial_small.vox', 'crate_set.vox'])
    check_layer("cullhalfhouse", LAYER, [(tag, tag + "_floor", limit - (12.3 if tag == "dc_half_pile" else 12.5), None)
                                         for tag, _, limit, _ in TARGETS],
                {"dc_abort unbreakable", "dc_half_supply unbreakable"})
    found = entities(LAYER)
    for tag, _, _, box in TARGETS:
        zone = tagged(found, tag)[0]
        check(overlaps(zone["lower"], zone["upper"], *box), tag + " intersects its stock target")
        check(zone["lower"][0] >= 7.95 - 1e-6 or zone["upper"][0] <= 7.1 + 1e-6, tag + " avoids wall 4")
        check(zone["upper"][2] < -8, tag + " avoids wall 3")
    cells = sorted(tagged(found, SLAB), key=lambda e: int(e["tags"][SLAB]))
    check(len(cells) == 6, "the slab uses six cells")
    for i, cell in enumerate(cells):
        expected = [8.05, 12.6, -18.5 + i * 1.7, 14.2, 18.7, -18.5 + (i + 1) * 1.7]
        check(all(abs(a - b) < 1e-6 for a, b in zip(cell["lower"] + cell["upper"], expected)),
              "slab strip %d spans the slab and meets its neighbours" % (i + 1))


def test_inspection():
    engine = site()
    lines = briefing_lines(engine, "cullhalfhouse")
    for label in ("Lower End wall to 0.55 m", "Lower Long return to 0.55 m", "Open Slab 6.15 × 6.2 m",
                  "Lower Corner pile to 0.35 m", "Keep the Site light intact"):
        check(label in lines, "briefing shows " + label)
    awards = sample(engine)
    check(all(not awards[1].conditions[i]["pass"] for i in (1, 2, 4)) and awards[1].conditions[3]["pass"],
          "three work areas start blocked and slab starts clear")
    clear(engine)
    check(sample(engine)[1]["pass"], "all three exact height limits pass")
    for tag, _, limit, _ in TARGETS:
        engine.e.occupied[engine.handle(tag)] = limit + 0.01
        check(engine.finish() is None, tag + " alone blocks handoff")
        clear(engine)
    for cell in engine.handles(SLAB):
        engine.e.occupied[cell] = 12.8
        check(engine.finish() is None, "each strip rejects low heavy debris")
        engine.e.occupied[cell] = None
    pile(engine, [10, 12.5, -12], [11, 12.95, -11])
    check(sample(engine)[1]["pass"], "45 cm of loose rubble from the slab surface passes")
    pile(engine, [10, 12.5, -12], [11, 12.96, -11])
    check(engine.finish() is None, "a fresh heap 46 cm high blocks a previously clear slab")
    clear_piles(engine)
    result = engine.finish()
    check(result and result.points == 13 and "best.cullhalfhouse=13" in engine.reg(RECORD), "the intact lamp pays 9 + 4")


def test_bonus_and_kit():
    for moved in (True, False):
        engine = site()
        clear(engine)
        lamp = engine.handle(LIGHT)
        if moved:
            engine.e.entities[lamp].pos = engine.lua.table_from([10.2, 12.5, -19.6])
        else:
            engine.e.voxels[lamp] = 439  # below 95% of 463
        result = engine.finish()
        check(result and result.points == 9, "moving or breaking the lamp costs only the bonus")
    crew = site(multiplayer=True)
    crew.e.aim[2] = crew.handle("dc_half_supply")
    crew.press(2, "interact")
    crew.tick()
    for tool in ("wire", "booster"):
        check(sum(crew.e.ammo[f"{player}:{tool}"] for player in (1, 2)) == 10, "six plus four shared " + tool)


def run():
    test_layout()
    test_inspection()
    test_bonus_and_kit()
