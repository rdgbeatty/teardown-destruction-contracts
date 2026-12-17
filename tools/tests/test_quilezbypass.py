"""Job 11 · stock factory bounds, mock dispatch, live inspection and crew supplies."""
from harness import (RECORD, briefing_lines, check, footprint_columns, job, occupy_footprint,
                     set_footprint_share, start)
from stock_layout import check_layer, check_scene, entities, inside, overlaps, tagged

LAYER = "quilezbypass-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;"
          "best.fruststage=7;best.islatents=7")
FEED, ELBOW, GLASS = "dc_qb_feed", "dc_qb_elbow", "dc_qb_glass"


def test_layout():
    check_scene("quilezbypass", "quilezbypass.xml", LAYER, "quilezbypass", {"dc_qb_press": 3},
                kept=['object="b_conveyor"', 'object="conveyor_corner"', 'object="b_conveyor_glass"'])
    check_layer("quilezbypass", LAYER, [(zone, zone + "_ground", 0.35, None) for zone in (FEED, ELBOW)],
                {"dc_abort unbreakable", "dc_qb_supply unbreakable"})
    found = entities(LAYER)
    # Source survey in world coordinates. The layer sits under yaw 180.
    for label, lo, hi in [(FEED, [54.5, 21.85, -18.35], [59.9, 24.3, -16.45]),
                          (ELBOW, [64.2, 21.85, -21.65], [65.9, 24.3, -16.2]),
                          (GLASS, [74.65, 21.85, -8.7], [77.15, 24.2, -2.3])]:
        zone = tagged(found, label)[0]
        low, high = zone["lower"], zone["upper"]
        world = [-high[0], low[1], -high[2], -low[0], high[1], -low[2]]
        check(all(abs(a - b) < 1e-6 for a, b in zip(world, lo + hi)), label + " matches the world survey")
        ground = tagged(found, label + "_ground")[0]["pos"]
        check(ground[1] == 21.8 and inside(ground, ground, low, high, axes=(0, 2)), label + " uses its own floor")
        for obstacle, lower, upper in [
            ("feed control", [57.7, 21.8, -16.4], [59.7, 24, -15.3]),
            ("feed barrier", [55.6, 21.8, -19.7], [61.7, 25.7, -18.4]),
            ("side guard", [55.5, 21.8, -16.3], [56, 23.9, -12.8]),
            ("large station", [66, 21.8, -22.8], [74.8, 27.7, -18.3]),
            ("upper conveyor", [74.3, 24.4, -20.8], [77.6, 26.8, -7.8]),
            ("safe door", [72.53, 22.28, -3.96], [74.51, 22.72, -2.9]),
        ]:
            check(not overlaps(world[:3], world[3:], lower, upper), label + " avoids " + obstacle)
    for tag in ("dc_spawn", "dc_qb_supply", "dc_abort"):
        for item in tagged(found, tag):
            x, y, z = item["pos"]
            check(-63 < x < -57 and y == 21.8 and 11.8 < z < 14.5, tag + " in clear aisle on #849")


def site(players=(0,)):
    engine = job({RECORD: CAREER}, "quilezbypass", LAYER, multiplayer=len(players) > 1, players=players)
    engine.e.occupied[engine.handle(FEED)] = 23.9
    engine.e.occupied[engine.handle(ELBOW)] = 23.8
    occupy_footprint(engine, GLASS, top=23.9)
    start(engine)
    engine.tick()
    check(engine.lua.globals().shared.jobError is None, "job 11 loads at 49 points")
    return engine


def clear(engine):
    for tag in (FEED, ELBOW):
        engine.e.occupied[engine.handle(tag)] = 22.15
    set_footprint_share(engine, GLASS, 0.9, top=23)


def test_handoff():
    engine = site()
    lines = briefing_lines(engine, "quilezbypass")
    for text in ("Lower Feed to 0.35 m", "Lower Elbow to 0.35 m", "Clear 90% of Glass line above 0.35 m",
                 "Keep all 3 Presses intact"):
        check(text in lines, "briefing includes " + text)
    shared = engine.lua.globals().shared
    check(all(not c["pass"] for c in shared.awards[1].conditions.values()), "all three lines start blocked")
    columns = footprint_columns(engine, GLASS)
    check(len(columns) == 260, "260 generated cells")
    for tag in (FEED, ELBOW):
        clear(engine)
        engine.e.occupied[engine.handle(tag)] = 22.16
        check(engine.finish() is None, tag + " alone blocks a centimetre above the limit")
    clear(engine)
    engine.tick(dt=5.1)
    check(shared.awards[1]["pass"], "two 35 cm stubs and 234/260 columns clear pass")
    engine.e.occupied[columns[0]] = 23
    check(engine.finish() is None, "233/260 columns clear fails")
    clear(engine)
    engine.e.occupied[engine.handle(FEED)] = 23.9
    check(engine.finish() is None, "a safe put back on the feed blocks handoff")
    clear(engine)
    check(engine.finish().points == 11, "three intact presses earn the full 8 + 3")


def test_bonus():
    for i in range(3):
        engine = site()
        clear(engine)
        seal = engine.handles("dc_qb_press")[i]
        if i == 0:
            engine.e.entities[seal].pos[1] += 0.3
        else:
            engine.e.voxels[seal] = int(engine.e.entities[seal].voxels * 0.94)
        result = engine.finish()
        check(result and result.points == 8, "losing press %d costs only the bonus" % (i + 1))


def test_cabinet():
    engine = site((1, 2, 3, 4))

    def stock(tool):
        return sum(engine.e.ammo[str(i) + ":" + tool] or 0 for i in range(1, 5))

    fuel, shells = stock("blowtorch"), stock("shotgun")
    for i in (1, 2):
        engine.e.aim[i] = engine.handle("dc_qb_supply")
        engine.press(i, "interact")
    engine.tick()
    check(stock("blowtorch") == fuel + 20 and stock("shotgun") == shells + 6,
          "simultaneous pickups share one 20 fuel and 6 shell refill")


def run():
    test_layout()
    test_handoff()
    test_bonus()
    test_cabinet()
