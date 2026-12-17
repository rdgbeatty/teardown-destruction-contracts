"""Job 4 · villaglass (Glass allowance, Villa Gordon) on the mocked engine.

The job targets the stock greenhouse furniture in two areas. The mock
fakes occupancy per trigger: the columns occupied at load are derived here
from the stock tables' boxes (table_greenhouse instances, read from the map
XML into the layer frame), which also gives the baseline to expect in game.

Coordinates are in the frame of Villa Gordon's "Everything" group, as the
layer's are.
"""

import math

from harness import RECORD, check, job, start, briefing_lines
from stock_layout import check_layer, check_scene

import footprint_grid

LAYER = "villaglass-site.xml"
# Career score 9: the minimum a required-only route reaches job 4 with
# (2 + 3 + 4), which unlocks the blowtorch but not the shotgun.
REGISTRY = {RECORD: "1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;"
                    "mail.marinaclearance=1;mail.beachshade=1;mail.leeboatslot=1;mail.villaglass=1"}

FLOOR = 27.4
# Stock greenhouse tables (3 x 1 m props, legs from the floor, top plank to
# y 28.1), from the instance positions; +-0.1 m.
NORTH_TABLES = [
    ([54.2, FLOOR, 84.4], [57.2, 28.1, 85.4]), ([57.6, FLOOR, 84.4], [60.6, 28.1, 85.4]),
    ([61.0, FLOOR, 84.4], [64.0, 28.1, 85.4]),                                            # mid_2
    ([54.2, FLOOR, 89.4], [57.2, 28.1, 90.4]), ([57.6, FLOOR, 89.4], [60.6, 28.1, 90.4]),
    ([61.0, FLOOR, 89.4], [64.0, 28.1, 90.4]),                                            # mid_3
    ([67.5, FLOOR, 84.7], [68.5, 28.1, 87.7]), ([67.5, FLOOR, 88.1], [68.5, 28.1, 91.1]),  # east edge
    ([49.5, FLOOR, 84.7], [50.5, 28.1, 87.7]), ([49.5, FLOOR, 88.1], [50.5, 28.1, 91.1]),  # west edge
]
SOUTH_TABLES = [
    ([x - 1.5, FLOOR, 73.4], [x + 1.5, 28.1, 74.4]) for x in (52.2, 55.6, 59.0)
]
KEPT_TABLES = [
    ([60.9, FLOOR, 73.4], [63.9, 28.1, 74.4]), ([64.3, FLOOR, 73.4], [67.3, 28.1, 74.4]),
    ([54.2, FLOOR, 78.5], [57.2, 28.1, 79.5]), ([57.6, FLOOR, 78.5], [60.6, 28.1, 79.5]),  # mid_1
    ([67.5, FLOOR, 81.3], [68.5, 28.1, 84.3]),                                            # east edge by the line
    ([49.5, FLOOR, 74.9], [50.5, 28.1, 77.9]),                                            # west edge, pots
]
RIB = ([58.85, 28.35, 73.45], [59.05, 36.0, 93.0])   # the shell's glazed rib (static)
NORTH_WALL_Z = 93.05
SIDE_WALLS_X = (49.5, 68.5)                           # inner faces of the low cement walls
DOOR_Z = (80.3, 83.5)


def overlaps(a, b, eps=1e-6):
    return all(a[0][i] < b[1][i] - eps and b[0][i] < a[1][i] - eps for i in range(3))


def box(entity):
    return list(entity.lower.values()), list(entity.upper.values())


def expected_baseline(engine, grid="dc_villa_beds_column", tables=NORTH_TABLES):
    return [h for h in engine.handles(grid)
            if any(overlaps(box(engine.e.entities[h]), t) for t in tables)]


def setup(registry=REGISTRY):
    engine = job(registry, "villaglass", LAYER)
    baseline = expected_baseline(engine)
    south = expected_baseline(engine, "dc_villa_starter_column", SOUTH_TABLES)
    for handle in baseline + south:
        engine.e.occupied[handle] = 28.1
    start(engine)
    return engine, baseline, south


def debug_lines(engine):
    return [str(engine.reg("level.dcdebug.n%d" % i)) for i in range(1, int(engine.reg("level.dcdebug.count") or 0) + 1)]


def test_layer():
    print("villaglass: job layer, grid and stock layout")
    new, old = footprint_grid.render("villaglass", LAYER)
    check(new == old, "each grid in %s is up to date (tools/footprint_grid.py villaglass)" % LAYER)
    engine = job(REGISTRY, "villaglass", LAYER)
    zone = box(engine.e.entities[engine.handle("dc_villa_beds")])
    columns = engine.handles("dc_villa_beds_column")
    check(len(columns) == 47 * 21, "the 18.8 x 8.4 m beds have 47 x 21 columns at 0.4 m (%d)" % len(columns))
    check(zone[1][1] < RIB[0][1] and not overlaps(zone, RIB), "the survey ceiling stays under the glazed rib")
    check(SIDE_WALLS_X[0] <= zone[0][0] and zone[1][0] <= SIDE_WALLS_X[1] and zone[1][2] < NORTH_WALL_Z,
          "the beds stay inside the cement walls and the glass north wall")
    check(all(t[0][0] >= SIDE_WALLS_X[0] - 1e-6 and overlaps(zone, t) for t in NORTH_TABLES),
          "every north table reaches into the beds")
    check(not any(overlaps(zone, t) for t in KEPT_TABLES), "no kept table reaches into the beds")
    check(zone[0][2] >= DOOR_Z[1], "the beds start north of the west door")
    baseline = expected_baseline(engine)
    print("  info  stock baseline: %d of %d columns, %d to clear" % (len(baseline), len(columns), math.ceil(0.85 * len(baseline))))
    check(200 <= len(baseline) <= 400, "the north tables fill a fair share of the grid (%d)" % len(baseline))
    starter = engine.handles("dc_villa_starter_column")
    check(len(starter) == 75, "the south starter row has its own 25 × 3 grid")
    bounds = [box(engine.e.entities[h]) for h in starter]
    check(all(any(overlaps(b, t) for b in bounds) for t in SOUTH_TABLES), "each starter table contributes")
    check(all(b[0][2] > 73.4 and b[1][1] < RIB[0][1] and not any(overlaps(b, t) for t in KEPT_TABLES)
              for b in bounds), "the grid clears the wall, rib and all kept tables")
    cabinet = engine.e.entities[engine.handle("dc_villa_fuel")]
    check(cabinet.pos[3] < zone[0][2] - 0.4 + 0.3 and cabinet.pos[3] > DOOR_Z[1],
          "the cabinet stands against the west wall between the door and the beds")
    check_layer("villaglass", LAYER, [], {"dc_abort unbreakable", "dc_villa_fuel unbreakable"})


def test_scene():
    print("villaglass: scene spec")
    check_scene("villaglass", "villaglass.xml", LAYER, "villaglass", {"dc_villa_keep": 4},
                kept=['<group name="mid_2" pos="0.0 0.0 1.5">', '<group name="mid_3" pos="0.0 0.0 6.5">'])


def test_required_and_bonus():
    print("villaglass: required work, bonus and replay")
    engine, baseline, south = setup()
    shared = engine.lua.globals().shared
    check(shared.jobError is None, "job 4 loads without errors (%s)" % shared.jobError)
    needed = math.ceil(0.85 * len(baseline))
    check(any(l.startswith("footprint: North beds baseline %d of %d columns, %d to clear (" % (len(baseline), 47 * 21, needed))
              for l in debug_lines(engine)), "the footprint kind logs its baseline at load")
    engine.tick()
    check(engine.e.tools["0:blowtorch"] is True and engine.e.tools["0:shotgun"] is False, "score 9 brings the blowtorch only")
    check(engine.e.ammo["0:blowtorch"] == 20, "20 torch fuel on arrival (%s)" % engine.e.ammo["0:blowtorch"])
    texts = engine.draw()
    check("North beds  •  0% clear / 85%" in texts, "HUD shows the beds share")
    check("South starter row  •  0% clear / 85%" in texts, "HUD shows a separate south share")
    check("Gardener's planters (bonus)  •  4 / 4 intact" in texts, "HUD shows the planter seals")
    check(any("Garden entrance cabinet: 10 fuel" in t for t in texts), "HUD lists the fuel cabinet")
    check(engine.finish() is None, "submitting with nothing done is refused")

    for handle in baseline:
        engine.e.occupied[handle] = None
    check(engine.finish() is None, "even a fully cleared north cannot cover an untouched south row")
    south_needed = math.ceil(0.85 * len(south))
    for handle in south[:south_needed]:
        engine.e.occupied[handle] = None
    engine.lua.globals().server.tick(5.1)
    check(shared.awards[1]["pass"], "clearing the south threshold passes")
    engine.e.occupied[south[0]] = 28.1
    check(engine.finish() is None, "one table fragment back in the starter row blocks handoff")
    for handle in south:
        engine.e.occupied[handle] = None
    for handle in baseline[needed - 1:]:
        engine.e.occupied[handle] = 28.1
    check(engine.finish() is None, "one column short of 85% blocks the handoff")
    engine.e.occupied[baseline[needed - 1]] = None
    engine.e.occupied[baseline[0]] = 27.9  # a toppled planter lands on cleared ground
    check(engine.finish() is None, "rubble on cleared ground blocks the handoff again")
    engine.e.occupied[baseline[0]] = None
    keep = engine.handles("dc_villa_keep")
    check(len(keep) == 4, "four planter seals")
    engine.e.entities[keep[1]].pos = engine.lua.table_from([55.7, FLOOR, 79.7])  # knocked off the mid_1 table
    engine.lua.globals().server.tick(5.1)
    awards = shared.awards
    check(awards[1]["pass"] and not awards[2]["pass"] and shared.requiredLost is False,
          "a planter knocked off the kept table costs only the bonus")
    result = engine.finish()
    check(result is not None and result.points == 4 and result.gained == 4, "required-only finish pays 4")
    check("best.villaglass=4" in engine.reg(RECORD), "best saved for job 4")

    replay, baseline, south = setup(dict(engine.e.reg.items()))
    for handle in baseline + south:
        replay.e.occupied[handle] = None
    result = replay.finish()
    check(result is not None and result.points == 6 and result.best == 6 and result.gained == 2,
          "a full-bonus replay pays 6 and raises the best by 2")


def test_cabinet():
    print("villaglass: fuel cabinet")
    engine, _, _ = setup()
    engine.tick()
    engine.e.ammo["0:blowtorch"] = 5
    engine.e.aim[0] = engine.handle("dc_villa_fuel")
    engine.press(0, "interact")
    engine.tick()
    check(engine.e.ammo["0:blowtorch"] == 15, "the garden entrance cabinet tops up 10 fuel")


def test_briefing():
    print("villaglass: briefing")
    engine = job(REGISTRY, "villaglass", LAYER)
    lines = briefing_lines(engine, "villaglass")
    check(lines == "Clear 85% of North beds above 0.4 m|Clear 85% of South starter row above 0.4 m|Keep all 4 Middle-table planters intact",
          "briefing lines (%s)" % lines)


def run():
    test_layer()
    test_scene()
    test_required_and_bonus()
    test_cabinet()
    test_briefing()
