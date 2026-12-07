"""Pile-height measurement (scripts/measure.lua) through the height, lane and
footprint kinds, on a small synthetic layer.

The mock world (tools/lua/mock_engine.lua): engine.e.piles are light loose
boxes that the plain test and rays see and the demolition filter does not;
engine.e.occupied is material both tests see; engine.e.vehicles are vehicle
boxes the plain test sees and rays can reject (A87).
"""

import os
import tempfile

from harness import Engine, check

import footprint_grid

LAYER = """<prefab version="2.0.0">
	<group name="Test">
		<trigger tags="m_zone" pos="0 0 0" type="box" size="4 5 4"/>
		<location tags="m_ground" pos="0 0 0"/>
		<trigger tags="m_lane=1" pos="10 0.1 0" type="box" size="2 2 2"/>
		<trigger tags="m_lane=2" pos="10 0.1 2" type="box" size="2 2 2"/>
		<trigger tags="m_bay" pos="20 0 0" type="box" size="1 2 1"/>
		<location tags="m_bay_floor" pos="20 0 0"/>
	</group>
</prefab>
"""

HEIGHT = '{ kind = "height", name = "Test zone", zone = "m_zone", ground = "m_ground", limit = 0.6 }'
LANE = '{ kind = "lane", name = "Test lane", cells = "m_lane", width = 2, headroom = 2 }'
LANE_WIDE = '{ kind = "lane", name = "Test lane", cells = "m_lane", width = 2, headroom = 2, rubble = 0.6 }'
BAY = {"name": "Test bay", "zone": "m_bay", "ground": "m_bay_floor", "cutoff": 0.4, "share": 1,
       "cell": 0.5, "columns": None}
BAY_LUA = ('{ kind = "footprint", name = "Test bay", zone = "m_bay", ground = "m_bay_floor", cutoff = 0.4,'
           ' share = 1, cell = 0.5 }')


def write_layer(folder):
    path = os.path.join(folder, "layer.xml")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(LAYER)
    tag, lines = footprint_grid.grid(BAY, footprint_grid.tagged(path))
    head, tail = LAYER.rsplit("\t</group>", 1)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(head + footprint_grid.block(BAY, tag, lines, "\t\t", "\n") + "\n\t</group>" + tail)
    return path


def engine_for(path):
    engine = Engine({}, [path], None)
    engine.load("career.lua")
    return engine


def box(engine, lower, upper):
    return engine.lua.table_from({"lower": engine.lua.table_from(lower), "upper": engine.lua.table_from(upper)})


def pile(engine, lower, upper):
    engine.e.piles[len(engine.e.piles) + 1] = box(engine, lower, upper)


def clear_piles(engine):
    engine.e.piles = engine.lua.table()


def vehicle(engine, lower, upper, handle=900):
    entry = box(engine, lower, upper)
    entry.vehicle = handle
    entry.body = handle + 1
    engine.e.vehicles[len(engine.e.vehicles) + 1] = entry


def load(engine, condition):
    kind = condition.split('"')[1]
    return engine.lua.execute("local c = " + condition + " _T.c = c local t, e = ObjectiveKinds." + kind
                              + ".load(c) _T.t = t _T.kind = '" + kind + "' return t ~= nil, e")


def evaluate(engine):
    return engine.lua.execute("local p, text, m = ObjectiveKinds[_T.kind].evaluate(_T.c, _T.t)"
                              " return p, text, m[1].text, m[1].pos[1], m[1].pos[2], m[1].pos[3]")


def test_height(path):
    print("Pile height: height kind")
    engine = engine_for(path)
    ok, error = load(engine, HEIGHT)
    check(not ok and "No material" in error, "an empty zone does not load (%s)" % error)
    vehicle(engine, [-1, 0, -1], [1, 2, 1])
    ok, error = load(engine, HEIGHT)
    check(not ok and "No material" in error, "a parked vehicle alone is not material (%s)" % error)
    pile(engine, [-2, 0, -2], [2, 1.5, 2])
    ok, error = load(engine, HEIGHT)
    check(ok, "light loose material counts at load (%s)" % error)
    passed, text, label, *_ = evaluate(engine)
    check(not passed and text.startswith("1.5 m high"), "a 1.5 m heap holds the zone, vehicle aside (%s)" % text)
    check(label == "Test zone", "no pointer while most of the floor is high (%s)" % label)

    clear_piles(engine)
    pile(engine, [-2, 0, -2], [2, 0.2, 2])
    passed, text, *_ = evaluate(engine)
    check(passed and text.startswith("Clear"), "a scatter under the limit is clear, vehicle in the zone (%s)" % text)

    pile(engine, [1, 0, 1], [1.5, 0.9, 1.5])
    passed, text, label, x, y, z = evaluate(engine)
    check(not passed and text.startswith("0.9 m high"), "one 0.9 m heap holds the zone (%s)" % text)
    check(label == "Test zone: tallest piece" and 1 <= x <= 1.5 and 1 <= z <= 1.5 and y > 0.9,
          "the pointer stands over the heap once the floor is mostly low (%s at %.2f %.2f %.2f)" % (label, x, y, z))

    clear_piles(engine)
    engine.e.vehicles = engine.lua.table()
    vehicle(engine, [-1, 0, -1], [1, 2, 1])
    pile(engine, [-1.5, 0, -1.5], [-1.2, 0.9, -1.2])
    passed, text, *_ = evaluate(engine)
    check(not passed and text.startswith("0.9 m high"),
          "rays under a taller vehicle still find the heap beside it (%s)" % text)


def test_lane(path):
    print("Pile height: lane kind")
    engine = engine_for(path)
    ok, error = load(engine, LANE)
    check(ok, "the lane loads (%s)" % error)
    passed, text, *_ = evaluate(engine)
    check(passed, "an empty lane is open (%s)" % text)
    pile(engine, [9.5, 0, -0.5], [10, 0.35, 0])
    passed, text, *_ = evaluate(engine)
    check(passed, "scraps within the rubble allowance leave it open (%s)" % text)
    pile(engine, [9.5, 0, 2], [10, 0.6, 2.5])
    passed, text, label, x, y, z = evaluate(engine)
    check(not passed and text == "1 of 2 sections blocked", "a 0.6 m pile blocks its cell (%s)" % text)
    check(label == "Test lane blocked" and abs(x - 9.75) < 0.01 and abs(z - 2.25) < 0.01,
          "the marker stands over the pile (%.2f %.2f)" % (x, z))
    load(engine, LANE_WIDE)
    passed, text, *_ = evaluate(engine)
    check(passed, "a condition can widen the allowance (%s)" % text)
    clear_piles(engine)
    load(engine, LANE)
    cell = engine.handle("m_lane")
    engine.e.occupied[cell] = 0.2
    passed, text, *_ = evaluate(engine)
    check(not passed, "a low stub the filter sees still blocks, as before (%s)" % text)
    engine.e.occupied[cell] = None
    vehicle(engine, [9.2, 0, -0.8], [10.8, 1.8, 2.8])
    passed, text, *_ = evaluate(engine)
    check(passed, "a stuck vehicle in the lane does not block it (%s)" % text)


def test_footprint(path):
    print("Pile height: footprint kind")
    engine = engine_for(path)
    pile(engine, [19.5, 0, -0.5], [20.5, 1.2, 0.5])
    ok, error = load(engine, BAY_LUA)
    check(ok, "a standing prop over the bay counts at load (%s)" % error)
    passed, text, *_ = evaluate(engine)
    check(not passed and text.startswith("0%"), "nothing cleared yet (%s)" % text)
    clear_piles(engine)
    vehicle(engine, [19.5, 0, -0.5], [20.5, 1.5, 0.5])
    passed, text, *_ = evaluate(engine)
    check(passed and text.startswith("100%"), "a vehicle parked on the cleared bay does not hold it (%s)" % text)
    pile(engine, [19.5, 0, -0.5], [20, 0.3, 0])
    passed, text, *_ = evaluate(engine)
    check(passed, "scraps under the cutoff are forgiven (%s)" % text)
    pile(engine, [19.5, 0, -0.5], [20, 0.8, 0])
    passed, text, *_ = evaluate(engine)
    check(not passed and text.startswith("75%"), "a heap above the cutoff holds its column (%s)" % text)


def run():
    with tempfile.TemporaryDirectory() as folder:
        path = write_layer(folder)
        test_height(path)
        test_lane(path)
        test_footprint(path)
