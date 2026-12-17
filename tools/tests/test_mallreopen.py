"""Job 19 · Evertides. Survey bounds, independent floor checks, TV seals and supplies."""
import math

from harness import RECORD, briefing_lines, check, footprint_columns, job, start
from stock_layout import check_layer, check_scene, entities, inside, overlaps, tagged

LAYER = "mallreopen-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7;"
          "best.islatents=7;best.quilezbypass=8;best.beachbar=8;best.leeoffice=8;best.villapitlane=9;"
          "best.cullhalfhouse=9;best.islaslipway=10;best.frustmarket=10;best.rockthreeshifts=10")
CAFE, FLAT = "dc_reopen_cafe", "dc_reopen_flat"
ISLAND, WINDOW = "dc_reopen_island", "dc_reopen_window"

# World-space survey. The layer and stock stand-ins are local to the mall's 180° yaw.
BOUNDS = {
    CAFE: ([26.95, 18.35, -50], [34.25, 20.5, -37.85]),
    FLAT: ([27.1, 14.05, -42.3], [31.9, 17.35, -33]),
    ISLAND: ([27.45, 9.75, -45], [33.15, 12, -43]),
    WINDOW: ([26.7, 9.75, -42.15], [31.45, 12, -40.95]),
}


def test_layout():
    check_scene("mallreopen", "mallreopen.xml", LAYER, "mallreopen", {"dc_reopen_tv": 3},
                kept=['/cafe_counter.vox"', '/table_wood_wall_mounted.vox"', 'name="deltaStairs"'])
    check_layer("mallreopen", LAYER, [(tag, tag + "_floor", 0.3, None) for tag in (ISLAND, WINDOW)],
                {"dc_abort unbreakable", "dc_locker unbreakable", "dc_reopen_supply unbreakable"})
    found = entities(LAYER)
    for tag, (low, high) in BOUNDS.items():
        box = tagged(found, tag)[0]
        a, b = box["lower"], box["upper"]
        world = [-b[0], a[1], -b[2], -a[0], b[1], -a[2]]
        check(all(abs(u - v) < 1e-6 for u, v in zip(world, low + high)), tag + " matches surveyed floor and cap")
        origin = tagged(found, tag + "_floor")[0]["pos"]
        check(inside(origin, origin, a, b, axes=(0, 2)) and abs(a[1] - origin[1] - 0.05) < 1e-6,
              tag + " uses the local floor")
    check(not overlaps(*BOUNDS[WINDOW], [26.4, 9.7, -40.9], [31.8, 13.7, -40.6]), "rear wall stays outside")
    drop = [29, 0, -41.5]
    check(all(inside(drop, drop, *BOUNDS[t], axes=(0, 2)) for t in (CAFE, FLAT, WINDOW))
          and not inside(drop, drop, *BOUNDS[ISLAND], axes=(0, 2)), "the possible chute misses the island")
    for tag in ("dc_spawn", "dc_locker", "dc_abort", "dc_reopen_supply"):
        for item in tagged(found, tag):
            x, y, z = item["pos"]
            check(-37 < x < -34.25 and y == 14 and 31 < z < 38, tag + " on middle concourse outside every drop")


def site(crew=False):
    engine = job({RECORD: CAREER}, "mallreopen", LAYER, multiplayer=crew, players=(1, 2, 3, 4) if crew else (0,))
    for tag, count in ((CAFE, 1421), (FLAT, 703)):
        columns = footprint_columns(engine, tag)
        check(len(columns) == count, tag + " generated grid count")
        # Only a subset is occupied at dispatch. Choose uneven counts to exercise rounding.
        for column in columns[::3]:
            engine.e.occupied[column] = 20 if tag == CAFE else 15.8
    engine.e.occupied[engine.handle(ISLAND)] = 11.3
    engine.e.occupied[engine.handle(WINDOW)] = 11.6
    start(engine)
    engine.tick()
    check(engine.lua.globals().shared.jobError is None, "job 19 loads at 121 points")
    return engine


def clear(engine):
    for tag, share in ((CAFE, 0.9), (FLAT, 0.85)):
        occupied = footprint_columns(engine, tag)[::3]
        for column in occupied[:math.ceil(len(occupied) * share)]:
            engine.e.occupied[column] = None
    for tag in (ISLAND, WINDOW):
        engine.e.occupied[engine.handle(tag)] = 10.0


def test_handoff():
    engine = site()
    shared = engine.lua.globals().shared
    lines = briefing_lines(engine, "mallreopen")
    for text in ("Clear 90% of Café above 0.35 m", "Clear 85% of Show flat above 0.4 m",
                 "Lower Computer island to 0.3 m", "Lower Window display to 0.3 m", "Keep all 3 TVs intact"):
        check(text in lines, "briefing includes " + text)
    check(all(not c["pass"] for c in shared.awards[1].conditions.values()), "all four conditions start red")
    check(engine.e.ammo["0:blowtorch"] == 20 and engine.e.ammo["0:bomb"] == 6, "solo receives stock at dispatch")
    clear(engine)
    engine.tick(dt=1.1)
    check(shared.requirementsMet, "both footprint thresholds and 0.3 m remnants pass")
    for tag, top in ((CAFE, 19.4), (FLAT, 15.5)):
        column = footprint_columns(engine, tag)[0]
        engine.e.occupied[column] = top
        check(engine.finish() is None, tag + " one original column short blocks handoff")
        engine.e.occupied[column] = None
    for tag in (ISLAND, WINDOW):
        engine.e.occupied[engine.handle(tag)] = 10.01
        check(engine.finish() is None, tag + " alone reblocks after a drop")
        engine.e.occupied[engine.handle(tag)] = 10
    result = engine.finish()
    check(result and result.points == 15, "three retained TVs pay 11 + 4")


def test_bonus_and_crew():
    engine = site(crew=True)

    def total(tool):
        return sum(engine.e.ammo[str(i) + ":" + tool] or 0 for i in range(1, 5))

    check(total("blowtorch") == total("bomb") == 0, "co-op kit starts in the locker")
    for tag, players, multiplier in (("dc_locker", (1, 2), 1), ("dc_reopen_supply", (3, 4), 2)):
        for player in players:
            engine.e.aim[player] = engine.handle(tag)
            engine.press(player, "interact")
        engine.tick()
        check(total("blowtorch") == multiplier * 20 and total("bomb") == multiplier * 6,
              tag + " simultaneous pickups share one stock")
    clear(engine)
    shared = engine.lua.globals().shared
    for i, screen in enumerate(engine.handles("dc_reopen_tv")):
        shape = engine.e.entities[screen]
        if i == 0:
            shape.pos[1] += 0.3
        else:
            engine.e.voxels[screen] = int(shape.voxels * 0.94)
        engine.tick(dt=1.1)
        check(shared.requirementsMet and not shared.awards[2]["pass"] and not shared.requiredLost,
              "displacement or damage to screen %d loses only the bonus" % (i + 1))
        if i == 0:
            shape.pos[1] -= 0.3
        elif i == 1:
            engine.e.voxels[screen] = shape.voxels
    result = engine.finish(player=2)
    check(result and result.points == 11, "a broken screen still allows the crew to finish")


def run():
    test_layout()
    test_handoff()
    test_bonus_and_crew()
