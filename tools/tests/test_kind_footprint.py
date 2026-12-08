"""Footprint condition kind (scripts/conditions/footprint.lua) and its grid
generator (tools/footprint_grid.py), on small synthetic layers.

The kind measures with IsTriggerEmpty(column, true), which the shared mock
already fakes per trigger (engine.e.occupied), so no local stub is needed.
What the real engine does on thin column triggers (A40 to A45) is probed in
tools/autorun/probes/footprint_columns.xml.
"""

import os
import tempfile

from harness import Engine, check

import footprint_grid

SYNTHETIC = """<prefab version="2.0.0">
	<group name="Test">
		<trigger tags="fp_zone" pos=".5 0 .25" type="box" size="1 2 .5"/>
		<location tags="fp_ground" pos=".5 0 .25"/>
		<group pos="10 0 0">
			<trigger tags="fp_l" pos=".5 1 .5" type="box" size="1 1 1"/>
			<trigger tags="fp_l" pos="1.5 1 .25" type="box" size="1 2 .5"/>
			<location tags="fp_l_ground" pos="1 1 .5"/>
		</group>
		<trigger tags="fp_empty" pos="20 0 0" type="box" size="1 2 1"/>
		<location tags="fp_empty_ground" pos="20 0 0"/>
	</group>
</prefab>
"""

ZONE = {"name": "Test bay", "zone": "fp_zone", "ground": "fp_ground", "cutoff": 0.4, "share": 0.75,
        "cell": None, "columns": None}
L_ZONE = {"name": "L bay", "zone": "fp_l", "ground": "fp_l_ground", "cutoff": 0.2, "share": 0.5,
          "cell": 0.5, "columns": "fp_l_cells"}
EMPTY = {"name": "Empty bay", "zone": "fp_empty", "ground": "fp_empty_ground", "cutoff": 0.4, "share": 0.9,
         "cell": 0.5, "columns": None}

LUA_CONDITIONS = {
    "zone": '{ kind = "footprint", name = "Test bay", zone = "fp_zone", ground = "fp_ground", cutoff = 0.4, share = 0.75 }',
    "l": '{ kind = "footprint", name = "L bay", zone = "fp_l", ground = "fp_l_ground", cutoff = 0.2, share = 0.5,'
         ' cell = 0.5, columns = "fp_l_cells" }',
    "empty": '{ kind = "footprint", name = "Empty bay", zone = "fp_empty", ground = "fp_empty_ground", cutoff = 0.4,'
             ' share = 0.9, cell = 0.5 }',
}


def write_layer(folder, conditions, drop=0):
    """A synthetic layer with generated grids; `drop` removes that many columns
    of the first grid to make it stale."""
    path = os.path.join(folder, "layer.xml")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(SYNTHETIC)
    entries = footprint_grid.tagged(path)
    blocks = []
    for index, condition in enumerate(conditions):
        tag, lines = footprint_grid.grid(condition, entries)
        if index == 0 and drop:
            lines = lines[drop:]
        blocks.append(footprint_grid.block(condition, tag, lines, "\t\t", "\n"))
    with open(path, "w", encoding="utf-8") as handle:
        # Inside the root group, as tools/footprint_grid.py writes it (A17).
        head, tail = SYNTHETIC.rsplit("\t</group>", 1)
        handle.write(head + "\n".join(blocks) + "\n\t</group>" + tail)
    return path


def engine_for(path):
    engine = Engine({}, [path], None)
    engine.load("career.lua")
    return engine


def load(engine, key):
    return engine.lua.execute("local c = " + LUA_CONDITIONS[key] + " _T.c = c"
                              " local t, e = ObjectiveKinds.footprint.load(c) _T.t = t return t ~= nil, e")


def evaluate(engine):
    return engine.lua.execute("local p, text, m = ObjectiveKinds.footprint.evaluate(_T.c, _T.t)"
                              " return p, text, m[1].pos[1], m[1].pos[2], m[1].pos[3], m[1].pass")


def columns(engine, tag):
    return sorted(engine.handles(tag), key=lambda h: (engine.e.entities[h].pos[1], engine.e.entities[h].pos[3]))


def debug_lines(engine):
    return [str(engine.reg("level.dcdebug.n%d" % i)) for i in range(1, int(engine.reg("level.dcdebug.count") or 0) + 1)]


def test_generator(folder):
    path = write_layer(folder, [ZONE, L_ZONE, EMPTY])
    entries = footprint_grid.tagged(path)
    tag, lines = footprint_grid.grid(ZONE, entries)
    check(tag == "fp_zone_column" and len(lines) == 8, "a 1 x 0.5 m zone at the default 0.25 m cell has 8 columns (%d)" % len(lines))
    check('pos="0.125 0.45 0.125" type="box" size="0.25 1.55 0.25"' in lines[0],
          "columns start at ground + cutoff + 0.05 and reach the zone top (%s)" % lines[0])
    tag, lines = footprint_grid.grid(L_ZONE, entries)
    check(tag == "fp_l_cells" and len(lines) == 6, "an L of two zone triggers keeps only cells inside them (%d)" % len(lines))
    check(all('size="0.5 1.75 0.5"' in line for line in lines), "the ceiling is the highest zone top (2 m above y 0.25 base)")
    try:
        footprint_grid.grid(dict(ZONE, cutoff=3), entries)
        check(False, "a cutoff above the ceiling is refused")
    except footprint_grid.GridError:
        check(True, "a cutoff above the ceiling is refused")
    rotated = os.path.join(folder, "rotated.xml")
    with open(rotated, "w", encoding="utf-8") as handle:
        handle.write(SYNTHETIC.replace('<group name="Test">', '<group name="Test" rot="0 90 0">'))
    try:
        footprint_grid.grid(ZONE, footprint_grid.tagged(rotated))
        check(False, "a zone under a rotated group is refused")
    except footprint_grid.GridError:
        check(True, "a zone under a rotated group is refused")


def test_load(folder):
    engine = engine_for(write_layer(folder, [ZONE, L_ZONE, EMPTY]))
    ok, error = load(engine, "empty")
    check(not ok and "No material" in str(error), "a zone with nothing in it fails to load (%s)" % error)

    cells = columns(engine, "fp_zone_column")
    for handle in cells[:6]:
        engine.e.occupied[handle] = 1.0
    engine.e.occupied[engine.handle("fp_zone", "trigger")] = 1.9  # the zone trigger itself is never measured
    ok, error = load(engine, "zone")
    check(ok, "the zone loads with six occupied columns (%s)" % error)
    check(engine.lua.eval("#_T.t.baseline") == 6 and engine.lua.eval("_T.t.needed") == 5,
          "baseline is the 6 occupied columns and 5 must clear")
    check(any(line.startswith("footprint: Test bay baseline 6 of 8 columns, 5 to clear (") for line in debug_lines(engine)),
          "load logs the baseline count")

    stale = engine_for(write_layer(folder, [ZONE], drop=1))
    ok, error = load(stale, "zone")
    check(not ok and "out of date" in str(error) and "footprint_grid.py" in str(error),
          "a grid with a missing column is reported as stale (%s)" % error)
    moved = engine_for(write_layer(folder, [ZONE]))
    moved.lua.execute('for _, e in ipairs(engine.entities) do if e.tags.fp_ground then e.pos[2] = 0.3 end end')
    ok, error = load(moved, "zone")
    check(not ok and "does not match" in str(error), "a grid for another cutoff height is refused (%s)" % error)
    bare = engine_for(_write(folder, "bare.xml", SYNTHETIC))
    ok, error = load(bare, "zone")
    check(not ok and "Missing the footprint grid" in str(error), "a zone without a grid is refused (%s)" % error)
    error = bare.lua.execute('return select(2, ObjectiveKinds.footprint.load({ kind = "footprint", name = "X",'
                             ' zone = "nothing", ground = "fp_ground", cutoff = 0.4, share = 0.75 }))')
    check("Check the zone" in str(error), "a missing zone trigger is refused (%s)" % error)


def _write(folder, name, text):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def test_evaluate(folder):
    engine = engine_for(write_layer(folder, [ZONE, L_ZONE]))
    cells = columns(engine, "fp_zone_column")  # x-major: cells[0..1] at x 0.125, cells[6..7] at x 0.875
    for handle in cells[:6]:
        engine.e.occupied[handle] = 1.0
    load(engine, "zone")
    passed, text, x, y, z, marker_pass = evaluate(engine)
    check(not passed and text == "0% clear / 75%", "nothing cleared yet (%s)" % text)
    check(abs(y - 2.4) < 1e-6 and marker_pass is False, "the marker floats 0.4 m over the ceiling")
    check(0 <= x <= 1 and 0 <= z <= 0.5, "the marker is over the occupied part (%.2f, %.2f)" % (x, z))

    for handle in cells[:4]:
        engine.e.occupied[handle] = None
    passed, text, x, y, z, _ = evaluate(engine)
    check(not passed and text == "66% clear / 75%", "four of six cleared fails (%s)" % text)
    check(0.5 <= x <= 1.0, "the marker moves to the remaining material (x %.3f)" % x)

    engine.e.occupied[cells[7]] = 1.2  # rubble on a column that was empty at load does not count
    engine.e.occupied[cells[4]] = None
    passed, text, _, _, _, marker_pass = evaluate(engine)
    check(passed and text == "83% clear / 75%" and marker_pass, "five of six passes; new rubble outside the baseline is ignored (%s)" % text)

    engine.e.occupied[cells[0]] = 0.9  # a falling frame covers ground already cleared
    passed, text, _, _, _, _ = evaluate(engine)
    check(not passed and text == "66% clear / 75%", "rubble on a cleared baseline column counts again (%s)" % text)

    for handle in cells:
        engine.e.occupied[handle] = None
    passed, text, x, _, z, marker_pass = evaluate(engine)
    check(passed and text == "100% clear / 75%" and marker_pass and abs(x - 0.5) < 1e-6 and abs(z - 0.25) < 1e-6,
          "all clear: marker over the middle of the zone (%s)" % text)

    # Exactly the required share passes: 2 of 4 at 50 %.
    lcells = columns(engine, "fp_l_cells")
    for handle in lcells[:4]:
        engine.e.occupied[handle] = 1.5
    ok, error = load(engine, "l")
    check(ok, "the L-shaped zone loads (%s)" % error)
    engine.e.occupied[lcells[0]] = None
    engine.e.occupied[lcells[1]] = None
    passed, text, _, _, _, _ = evaluate(engine)
    check(passed and text == "50% clear / 50%", "exactly the required share passes (%s)" % text)

    summary = engine.lua.execute("return ObjectiveKinds.footprint.summary(" + LUA_CONDITIONS["zone"] + ")"
                                 " .. '|' .. ObjectiveKinds.footprint.summary(" + LUA_CONDITIONS["l"] + ")")
    check(summary == "Clear 75% of Test bay above 0.4 m|Clear 50% of L bay above 0.2 m", "briefing summaries (%s)" % summary)


def run():
    print("Footprint kind")
    with tempfile.TemporaryDirectory() as folder:
        test_generator(folder)
        test_load(folder)
        test_evaluate(folder)
