"""The seededfire and circuit condition kinds (scripts/conditions/) on a small
test layer.

The mock engine models only verified behaviour, so this file stubs the engine
calls these kinds need, each named by its assumption ID in
docs/assumptions/kinds-fire-circuit.md:
  A110  SpawnFire starts a fire at a point; QueryAabbFireCount counts the fires
        inside a box (stubbed: a list of fire points, engine.fireAt)
  A112  FindVehicles, GetPlayerVehicle, IsVehicleInTrigger, GetVehicleBody
        (stubbed: vehicle entities with a position, engine.driving[player])
  A113  GetBodyVelocity on a vehicle body (engine.velocity)
"""

import os
import tempfile

from harness import Engine, RECORD, check, start

LAYER = """<prefab version="2.0.0">
<group name="fire and circuit test">
		<trigger tags="dc_test_yard" pos="0 0 0" type="box" size="4 3 4"/>
		<location tags="dc_test_seed" pos="0 0.5 0"/>
		<trigger tags="dc_test_yard2" pos="20 0 0" type="box" size="4 3 4"/>
		<location tags="dc_test_seed2" pos="30 0.5 0"/>
		<trigger tags="dc_test_gate=1" pos="0 0 20" type="box" size="4 3 1"/>
		<trigger tags="dc_test_gate=2" pos="10 0 20" type="box" size="4 3 1"/>
		<trigger tags="dc_test_gate=3" pos="20 0 20" type="box" size="4 3 1"/>
		<trigger tags="dc_test_park" pos="30 0 20" type="box" size="4 3 6"/>
</group>
</prefab>
"""

STUBS = """
-- A110: fires as points; SpawnFire adds one, the count is per box.
engine.fireAt = {}
function SpawnFire(pos) engine.fireAt[#engine.fireAt + 1] = { pos[1], pos[2], pos[3] } end
function QueryAabbFireCount(lower, upper)
	local n = 0
	for _, p in ipairs(engine.fireAt) do
		if p[1] >= lower[1] and p[1] <= upper[1] and p[2] >= lower[2] and p[2] <= upper[2]
				and p[3] >= lower[3] and p[3] <= upper[3] then n = n + 1 end
	end
	return n
end
-- A112: vehicles are entities of kind "vehicle" with a pos; a vehicle is in a
-- trigger when its pos is; engine.driving[player] = vehicle handle.
engine.driving = {}
engine.velocity = {}
function FindVehicles(tag)
	local found = {}
	for h, e in pairs(engine.entities) do
		if e.kind == "vehicle" and not e.deleted and e.tags[tag] ~= nil then found[#found + 1] = h end
	end
	table.sort(found)
	return found
end
function GetPlayerVehicle(p) return engine.driving[p] or 0 end
function IsVehicleInTrigger(t, v) return IsPointInTrigger(t, engine.entities[v].pos) end
function GetVehicleBody(v) return v end
-- A113
function GetBodyVelocity(b) return engine.velocity[b] or { 0, 0, 0 } end
"""


def contract(conditions, points=2):
    return ('Contracts.catalog.testkinds = { sceneId = "t", file = "MOD/t.xml", title = "T", sender = "S",'
            ' subject = "Kinds", message = "", awards = { { name = "Test", required = true, points = %d,'
            ' conditions = { %s } } } }' % (points, conditions))


FIRE = ('{ kind = "seededfire", name = "Yard", zones = "dc_test_yard", seeds = "dc_test_seed" }')
CIRCUIT = ('{ kind = "circuit", name = "the forklift", vehicle = "dc_test_forklift", gates = "dc_test_gate",'
           ' park = "dc_test_park", place = "in the service box" }')


def site(layer, conditions, vehicles=1, players=(0,)):
    engine = Engine({RECORD: "1;best.marinaclearance=2"}, [layer], "testkinds", multiplayer=len(players) > 1,
                    players=players, extra_lua=STUBS)
    lua = engine.lua
    handles = []
    for _ in range(vehicles):
        index = max(int(k) for k in engine.e.entities.keys()) + 1
        engine.e.entities[index] = lua.table_from({"kind": "vehicle", "pos": lua.table_from([0, 0.5, 10]),
                                                   "tags": lua.table_from({"dc_test_forklift": ""})})
        handles.append(index)
    engine.load("career.lua", before_main=contract(conditions))
    start(engine)
    return engine, handles


def shared(engine):
    return engine.lua.globals().shared


def sample(engine):
    engine.lua.globals().server.tick(1.1)
    return shared(engine).awards[1].conditions[1]


def drive(engine, vehicle, x, z, driver=0):
    engine.e.entities[vehicle].pos = engine.lua.table_from([x, 0.5, z])
    engine.e.driving = engine.lua.table()
    if driver is not None:
        engine.e.driving[driver] = vehicle
    engine.tick()


def test_seededfire(layer):
    print("seededfire kind")
    engine, _ = site(layer, FIRE)
    check(shared(engine).jobError is None, "loads (%s)" % shared(engine).jobError)
    check(len(engine.e.fireAt) == 1, "one fire is seeded at dispatch")
    condition = sample(engine)
    check(not condition["pass"] and condition.text == "1 burning", "the yard shows its fire")
    engine.tick(60)
    check(len(engine.e.fireAt) == 1, "the seed is not repeated")
    engine.e.fireAt = engine.lua.table()
    condition = sample(engine)
    check(condition["pass"] and condition.text == "No fire", "putting it out passes")
    engine.e.fireAt[1] = engine.lua.table_from([0.5, 1, 0.5])
    check(not sample(engine)["pass"], "a fire that spreads back in fails again")

    outside = ('{ kind = "seededfire", name = "Yard 2", zones = "dc_test_yard2", seeds = "dc_test_seed2" }')
    bad, _ = site(layer, outside)
    check(bad.lua.globals().shared.jobError == "A fire seed for Yard 2 is outside its inspection zone.",
          "a seed outside its box fails at load")
    check(len(bad.e.fireAt) == 0, "and seeds nothing")
    missing, _ = site(layer, '{ kind = "seededfire", name = "Yard", zones = "dc_test_yard", seeds = "dc_none" }')
    check(missing.lua.globals().shared.jobError is not None, "missing seeds fail at load")


def test_circuit(layer):
    print("circuit kind")
    engine, (lift,) = site(layer, CIRCUIT)
    check(shared(engine).jobError is None, "loads (%s)" % shared(engine).jobError)
    condition = sample(engine)
    check(condition.text == "Gate 0 of 3" and not condition["pass"], "starts at gate 0")
    drive(engine, lift, 10, 20)
    check(sample(engine).text == "Gate 0 of 3", "gate 2 before gate 1 does not count")
    drive(engine, lift, 0, 20, driver=None)
    check(sample(engine).text == "Gate 0 of 3", "a pushed, undriven vehicle does not count")
    drive(engine, lift, 0, 20)
    drive(engine, lift, 10, 20)
    check(sample(engine).text == "Gate 2 of 3", "gates in order count while driven")
    drive(engine, lift, 20, 20)
    drive(engine, lift, 30, 20)
    engine.e.velocity[lift] = engine.lua.table_from([2, 0, 0])
    condition = sample(engine)
    check(not condition["pass"] and condition.text.startswith("Drive done"), "a moving vehicle is not parked")
    engine.e.velocity[lift] = engine.lua.table_from([0.1, 0, 0])
    condition = sample(engine)
    check(condition["pass"] and condition.text == "Parked", "drive complete and parked at rest passes")
    drive(engine, lift, 40, 20)
    check(not sample(engine)["pass"], "the park is live: driving out fails")
    drive(engine, lift, 30, 20)
    check(sample(engine)["pass"], "the completed drive latches")

    # A replaced vehicle starts over.
    engine.e.entities[lift].deleted = True
    index = max(int(k) for k in engine.e.entities.keys()) + 1
    lua = engine.lua
    engine.e.entities[index] = lua.table_from({"kind": "vehicle", "pos": lua.table_from([30, 0.5, 20]),
                                               "tags": lua.table_from({"dc_test_forklift": ""})})
    engine.tick()
    check(sample(engine).text == "Gate 0 of 3", "a replacement vehicle invalidates the earlier drive")

    two, _ = site(layer, CIRCUIT, vehicles=2)
    check(two.lua.globals().shared.jobError == "Expected one vehicle tagged for the forklift.",
          "two tagged vehicles fail at load")

    coop, (lift2,) = site(layer, CIRCUIT, players=(1, 2))
    drive(coop, lift2, 0, 20, driver=2)
    check(sample(coop).text == "Gate 1 of 3", "a guest driving counts")


def run():
    folder = tempfile.mkdtemp()
    layer = os.path.join(folder, "kinds-layer.xml")
    with open(layer, "w") as handle:
        handle.write(LAYER)
    test_seededfire(layer)
    test_circuit(layer)
