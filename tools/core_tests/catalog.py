"""Core tests: script syntax, the mission catalog, scene specs and job layers."""

import os
import re

from harness import Engine, MOD, check


def test_syntax():
    print("Syntax")
    for script, screen in (("career.lua", False), ("terminal.lua", True)):
        engine = Engine({}, [], None, screen=screen)
        try:
            engine.load(script)
            check(True, script + " loads under Lua 5.1" + (" as a screen script" if screen else ""))
        except Exception as error:  # noqa: BLE001
            check(False, "%s: %s" % (script, error))
    # A5: version 2 callbacks do not exist in a screen script.
    engine = Engine({}, [], None, screen=True)
    try:
        engine.lua.execute("function server.init() end")
        check(False, "a version 2 callback fails in a screen script")
    except Exception:  # noqa: BLE001
        check(True, "a version 2 callback fails in a screen script")


def test_catalog():
    print("Catalog")
    engine = Engine({}, [], None)
    engine.load("career.lua")
    totals = engine.lua.execute("""
		local req, max, ids = 0, 0, 0
		for _, id in ipairs(_T.contractOrder) do
			local r, b = _T.contractPoints(_T.contracts[id])
			req = req + r; max = max + r + b; ids = ids + 1
		end
		return req, max, ids
	""")
    check(totals == (144, 204, 20), "20 contracts, 144 required and 204 total points (got %s)" % (totals,))
    import run_ingame
    check([name for name, _ in run_ingame.playable_contracts()] == run_ingame.contract_order(),
          "all twenty contracts have playable definitions in unlock order")
    points = engine.lua.eval("_T.contractPoints")
    catalog = engine.lua.eval("_T.contracts")
    check(run_ingame.REQUIRED_POINTS == {key: points(catalog[key])[0] for key in engine.lua.eval("_T.contractOrder").values()},
          "every runner fixture credits the minimum score for each predecessor")
    # One file per mission, all listed in the manifest, all in the career order.
    scripts = os.path.join(MOD, "scripts")
    files = sorted(os.path.splitext(n)[0] for n in os.listdir(os.path.join(scripts, "missions")) if n.endswith(".lua"))
    order = sorted(engine.lua.eval("_T.contractOrder").values())
    check(files == order, "scripts/missions has exactly one file per contract in the order")
    with open(os.path.join(scripts, "mission-files.lua"), encoding="utf-8") as handle:
        manifest = handle.read()
    check(all('#include "missions/%s.lua"' % i for i in order) and
          all(('#include "missions/%s.lua"' % i) in manifest for i in order), "mission-files.lua includes every mission file")
    missing = engine.lua.execute("""
		local missing = {}
		for _, id in ipairs(_T.contractOrder) do
			local c = _T.contracts[id]
			if not c or not c.title then missing[#missing + 1] = id end
		end
		return table.concat(missing, ",")
	""")
    check(missing == "", "every contract in the order is registered under its own ID (%s)" % missing)
    unknown = engine.lua.execute("""
		local unknown = {}
		for _, id in ipairs(_T.contractOrder) do
			for _, award in ipairs(_T.contracts[id].awards or {}) do
				for _, condition in ipairs(award.conditions) do
					if not Objectives.kind(condition.kind) then unknown[#unknown + 1] = id .. ":" .. tostring(condition.kind) end
				end
			end
		end
		return table.concat(unknown, ",")
	""")
    check(unknown == "", "every condition of a playable contract has a registered kind (%s)" % unknown)
    problems = engine.lua.execute("return table.concat(Objectives.validate(), '; ')")
    check(problems == "", "every registered kind has load, evaluate and summary (%s)" % problems)


def test_scene_specs():
    print("Scene specs (tools/scenes)")
    import career_scene
    specs = career_scene.load_specs()
    for name, scene in sorted(specs.items()):
        if not os.path.isfile(os.path.join(career_scene.ROOT, "maps", scene["namespace"], "main.xml")):
            print("  skip  %s: maps/%s not imported" % (name, scene["namespace"]))
            continue
        try:
            lines = career_scene.build(scene, write=False)
            paths = set(re.findall(r'(?:file|brush)="MOD/([^"]+)"', "\n".join(lines)))
            missing = sorted(path for path in paths if not os.path.isfile(os.path.join(MOD, path)))
            check(not missing, "%s applies to maps/%s with no missing files or brushes %s"
                  % (name, scene["namespace"], missing))
        except career_scene.SpecError as error:
            check(False, "%s: %s" % (name, error))


def test_job_layers():
    print("Job layers")
    import xml.etree.ElementTree as ET
    root = MOD
    for name in sorted(os.listdir(root)):
        if not name.endswith(".xml"):
            continue
        tree = ET.parse(os.path.join(root, name)).getroot()
        if tree.tag != "prefab":
            continue
        check(len(list(tree)) == 1, "%s has one root element (A17: an instance loads only the first)" % name)
        lost = [e.get("tags") for c in tree.iter("compound") for e in c.iter() if e is not c and e.get("tags")]
        check(not lost, "%s tags nothing inside a <compound> (A61: those tags are not findable) %s" % (name, lost or ""))
