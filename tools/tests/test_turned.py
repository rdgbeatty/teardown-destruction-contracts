"""Turned landmarks in the offline tools: the layer parser composes rotations
(A75 to A77), tools/footprint_grid.py lays a turned zone's grid out in the
zone's own frame, and the footprint kind accepts it. Also checks that every
contract's footprint grids are up to date, which the kind cannot check in
game for a turned grid.
"""

import glob
import os
import tempfile

from harness import MOD, Engine, check
from layer_parser import parse_layer

import footprint_grid

# The A75/A76 probe geometry (tools/autorun/probes/stock_props.xml): in game
# the cube at +1 +1 from the centre is inside the box turned 45 degrees, the
# one at +1 -1 is not (run 20261205-204045).
PROBE = """<prefab version="2.0.0">
	<group name="Probe">
		<trigger tags="rot_a" pos="-8 0.1 8" rot="0 45 0" type="box" size="0.6 2 4"/>
		<group name="Turned frame C" pos="4 0 8" rot="0 45 0">
			<trigger tags="grp_c" pos="0 0.1 0" type="box" size="0.6 2 4"/>
			<location tags="grp_mark" pos="0 0 2"/>
		</group>
	</group>
</prefab>
"""

TURNED = """<prefab version="2.0.0">
	<group name="Test">
		<group name="Landmark frame" pos="5 0 5" rot="0 30 0">
			<trigger tags="t_bay" pos="0 0 0" type="box" size="2 2 1"/>
			<location tags="t_floor" pos="0 0 0"/>
		</group>
	</group>
</prefab>
"""

BAY = {"name": "Turned bay", "zone": "t_bay", "ground": "t_floor", "cutoff": 0.2, "share": 0.5,
       "cell": 0.25, "columns": None}
BAY_LUA = ('{ kind = "footprint", name = "Turned bay", zone = "t_bay", ground = "t_floor", cutoff = 0.2,'
           ' share = 0.5, cell = 0.25 }')


def write(folder, name, text):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def with_grid(folder, text, condition, edit=None):
    path = write(folder, "turned.xml", text)
    tag, lines = footprint_grid.grid(condition, footprint_grid.tagged(path))
    if edit:
        lines = edit(lines)
    head, tail = text.rsplit("\t</group>", 1)
    write(folder, "turned.xml", head + footprint_grid.block(condition, tag, lines, "\t\t", "\n") + "\n\t</group>" + tail)
    return path, lines


def test_parser(folder):
    print("Turned triggers in the layer parser")
    path = write(folder, "probe.xml", PROBE)
    engine = Engine({}, [path], None)
    engine.load("career.lua")
    lua = engine.lua
    inside = lua.eval("function(h, x, y, z) return IsPointInTrigger(h, Vec(x, y, z)) end")
    a, c = engine.handle("rot_a"), engine.handle("grp_c")
    check(inside(a, -7, 0.2, 9) and not inside(a, -7, 0.2, 7), "own rot: the +1 +1 cube is inside, +1 -1 is not (A75)")
    check(inside(c, 5, 0.2, 9) and not inside(c, 5, 0.2, 7), "group rot: the same (A76)")
    entity = engine.e.entities[a]
    half = (entity.upper[1] - entity.lower[1]) / 2
    check(abs(half - 1.626) < 0.01, "a turned trigger's bounds are the world box around it (A77: %.3f)" % half)
    mark = [e for e in parse_layer(path) if "grp_mark" in e["tags"]][0]["pos"]
    check(abs(mark[0] - (4 + 2 ** 0.5)) < 1e-6 and abs(mark[2] - (8 + 2 ** 0.5)) < 1e-6,
          "a child of a turned group is placed in the turned frame (%.3f %.3f)" % (mark[0], mark[2]))


def test_turned_grid(folder):
    print("Turned footprint grid")
    path, lines = with_grid(folder, TURNED, BAY)
    check(len(lines) == 32 and all('rot="0 30 0"' in line for line in lines),
          "a 2 x 1 m zone turned 30 degrees gets 32 columns, all turned (%d)" % len(lines))
    engine = Engine({}, [path], None)
    engine.load("career.lua")
    columns = sorted(engine.handles("t_bay_column"))
    zone = engine.handle("t_bay")
    inside = engine.lua.eval("function(h, x, y, z) return IsPointInTrigger(h, Vec(x, y, z)) end")
    centres = [engine.e.entities[h].pos for h in columns]
    check(all(inside(zone, p[1], p[2] + 0.1, p[3]) for p in centres), "every column centre lies inside the turned zone")
    for column in columns:
        engine.e.occupied[column] = 1.5
    ok, error = engine.lua.execute("local c = " + BAY_LUA + " _T.c = c local t, e = ObjectiveKinds.footprint.load(c)"
                                   " _T.t = t return t ~= nil, e")
    check(ok, "the footprint kind loads a turned grid (%s)" % error)
    for column in columns[:16]:
        engine.e.occupied[column] = None
    passed, text = engine.lua.execute("local p, text = ObjectiveKinds.footprint.evaluate(_T.c, _T.t) return p, text")
    check(passed and text.startswith("50%"), "half the turned columns cleared passes 50%% (%s)" % text)

    def unturn_one(found):
        return [found[0].replace(' rot="0 30 0"', "")] + found[1:]

    path, _ = with_grid(folder, TURNED, BAY, unturn_one)
    engine = Engine({}, [path], None)
    engine.load("career.lua")
    for column in engine.handles("t_bay_column"):
        engine.e.occupied[column] = 1.5
    ok, error = engine.lua.execute("local c = " + BAY_LUA + " local t, e = ObjectiveKinds.footprint.load(c)"
                                   " return t ~= nil, e")
    check(not ok and "does not match" in (error or ""), "a column that lost its turn is refused (%s)" % error)

    mixed = TURNED.replace('<location tags="t_floor"', '<trigger tags="t_bay" pos="0 0 1" rot="0 10 0" type="box"'
                           ' size="1 2 1"/>\n\t\t\t<location tags="t_floor"')
    path = write(folder, "mixed.xml", mixed)
    try:
        footprint_grid.grid(BAY, footprint_grid.tagged(path))
        refused = False
    except footprint_grid.GridError as error:
        refused = "different angles" in str(error)
    check(refused, "zone triggers turned by different angles are refused")


def test_contract_grids():
    print("Every footprint grid is up to date")
    for mission in sorted(glob.glob(os.path.join(MOD, "scripts", "missions", "*.lua"))):
        contract = os.path.basename(mission)[:-4]
        if not footprint_grid.footprint_conditions(contract):
            continue
        layer = footprint_grid.layer_name(contract)
        new, old = footprint_grid.render(contract, layer)
        check(new == old, "%s: %s grid is current" % (contract, layer))


def run():
    with tempfile.TemporaryDirectory() as folder:
        test_parser(folder)
        test_turned_grid(folder)
    test_contract_grids()
