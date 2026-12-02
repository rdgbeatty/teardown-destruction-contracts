"""Offline tests for the Demolition Career scripts (mocked engine, tools/harness.py).

Runs the core career tests below, then every tools/tests/test_*.py module's
run() function. Each mission or condition kind owns its own test file there.

Usage:
    pip install lupa
    python3 tools/test_career.py              # everything
    python3 tools/test_career.py villaglass   # core tests plus test files whose name contains "villaglass"
"""

import glob
import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import (Engine, RECORD, check, failures, job, office, start)  # noqa: E402,F401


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
    # One file per mission, all listed in the manifest, all in the career order.
    scripts = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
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


def test_solo_loop():
    print("Solo office -> Muratori Beach -> office")
    hq = office({RECORD: "1;best.marinaclearance=2;latest.marinaclearance=2;mail.marinaclearance=1"})
    check(hq.reg("level.democareer.office.mail.count") == 2, "an MVP two-point save opens job 2")
    check(hq.reg("level.democareer.office.mail.2") == "beachshade", "job 2 is the newest mail")
    check(hq.reg("level.democareer.office.c.beachshade.read") is False, "job 2 starts unread")

    hq.e.screen = 2
    hq.reg  # focus the terminal
    hq.e.reg["level.democareer.office.request"] = "launch:beachshade"
    hq.tick()
    check(hq.e.started is None, "an unread contract cannot launch")
    hq.e.reg["level.democareer.office.request"] = "read:beachshade"
    hq.tick()
    check("mail.beachshade=1" in hq.reg(RECORD), "reading marks job 2 read in the career record")
    hq.e.reg["level.democareer.office.request"] = "launch:leeboatslot"
    hq.tick()
    check(hq.e.started is None, "a locked contract cannot launch")
    hq.e.reg["level.democareer.office.request"] = "launch:beachshade"
    hq.tick()
    started = hq.e.started
    check(started is not None and started[1] == "demolitioncareerbeachshade" and started[2] == "MOD/beach.xml",
          "launch starts the Muratori Beach scene")

    # Terminal screen draws the inbox with the briefing.
    term = Engine(dict(hq.e.reg.items()), [], None, screen=True)
    term.load("terminal.lua")
    term.e.uiScreen = 2
    term.e.screen = 2
    texts = term.draw()
    check("Last shade of summer" in " ".join(texts), "the terminal lists job 2")
    check(any("Lower Sunshade to 0.8 m" in t for t in texts), "the briefing lists the height condition")
    # Clicks reach career.lua through the registry, and only while focused.
    term.e.reg["level.democareer.office.request"] = ""
    term.e.click = "Accept contract"
    term.draw()
    check(term.reg("level.democareer.office.request") == "launch:beachshade",
          "Accept on the focused terminal requests the launch (%s)" % term.reg("level.democareer.office.request"))
    term.e.reg["level.democareer.office.request"] = ""
    term.e.screen = 0
    term.draw()
    check(term.reg("level.democareer.office.request") == "", "an unfocused terminal sends no request")

    registry = dict(hq.e.reg.items())
    beach = job(registry, "beachshade", "beach-shade.xml")
    zone = beach.handle("dc_beach_shade_zone")
    lanes = sorted(beach.handles("dc_beach_lane"), key=lambda h: int(beach.e.entities[h].tags["dc_beach_lane"]))
    rails = beach.handles("dc_beach_rail")
    beach.e.occupied[zone] = 6.8
    beach.e.occupied[lanes[2]] = 6.0
    start(beach)
    check(beach.lua.globals().shared.jobError is None, "job 2 loads without errors (%s)" % beach.lua.globals().shared.jobError)
    beach.tick()
    check(beach.e.tools["0:sledge"] is True and beach.e.tools["0:blowtorch"] is False, "job 2 uses the starter kit")
    texts = beach.draw()
    check(any("2.6 m high" in t for t in texts), "HUD shows the sunshade height")
    check(any("1 of 4 sections blocked" in t for t in texts), "HUD shows the blocked walkway")

    handoff = beach.handle("dc_handoff")
    beach.e.aim[0] = handoff
    beach.press(0, "interact")
    beach.tick()
    check(beach.lua.globals().shared.result is None, "submitting with required work open is refused")

    beach.e.occupied[zone] = 4.6
    beach.e.occupied[lanes[2]] = None
    beach.e.occupied[lanes[3]] = 5.5  # the canopy fell into the walkway
    beach.press(0, "interact")
    beach.tick()
    check(beach.lua.globals().shared.result is None, "rubble left in the walkway blocks the handoff")

    beach.e.occupied[lanes[3]] = None
    beach.e.voxels[rails[0]] = int(beach.e.entities[rails[0]].voxels * 0.9)
    beach.press(0, "interact")
    beach.tick()
    result = beach.lua.globals().shared.result
    check(result is not None and result.points == 3 and result.gained == 3, "required-only finish pays 3")
    check("best.beachshade=3" in beach.reg(RECORD), "best saved for job 2")

    beach.tick(300)
    check(beach.e.started[1] == "demolitioncareerhq", "the crew returns to headquarters")

    replay = job(dict(beach.e.reg.items()), "beachshade", "beach-shade.xml")
    replay.e.occupied[replay.handle("dc_beach_shade_zone")] = 6.8
    start(replay)
    replay.e.occupied[replay.handle("dc_beach_shade_zone")] = 4.5
    replay.e.aim[0] = replay.handle("dc_handoff")
    replay.press(0, "interact")
    replay.tick()
    result = replay.lua.globals().shared.result
    check(result.points == 4 and result.best == 4 and result.gained == 1, "a full-bonus replay raises the best by 1")

    back = office(dict(replay.e.reg.items()))
    check(back.reg("level.democareer.office.score") == 6, "career score is 2 + 4 = 6")
    check(back.reg("level.democareer.office.rank") == "loc@RANK_NAME_AMATEUR", "6 points reach the blowtorch rank")
    check(back.reg("level.democareer.office.mail.count") == 3, "job 3 mail arrives")
    back.e.screen = 2
    back.e.reg["level.democareer.office.request"] = "read:leeboatslot"
    back.tick()
    back.e.reg["level.democareer.office.request"] = "launch:leeboatslot"
    back.tick()
    check(back.e.started is not None and back.e.started[1] == "demolitioncareerleeboatslot",
          "job 3 launches from the HQ")

    # A catalog stub (job 7) can be read once unlocked but not launched.
    unlocked = ";".join("best.%s=1" % i for i in ("beachshade", "cullbus", "leeboatslot", "mallaisle",
                                                   "marinaclearance", "villaglass"))
    stub = office({RECORD: "1;" + unlocked})
    stub.e.screen = 2
    stub.e.reg["level.democareer.office.request"] = "read:marinaboatdoor"
    stub.tick()
    stub.e.reg["level.democareer.office.request"] = "launch:marinaboatdoor"
    stub.tick()
    check("mail.marinaboatdoor=1" in stub.reg(RECORD) and stub.e.started is None,
          "an unbuilt contract can be read but not launched")


def test_marina_regression():
    print("Marina regression")
    marina = job({}, "marinaclearance", "marina-yard.xml")
    for tag in ("dc_shed_zone", "dc_kiosk_zone", "dc_rack_zone"):
        marina.e.occupied[marina.handle(tag)] = 9.0
    start(marina)
    check(marina.lua.globals().shared.jobError is None, "Marina loads (%s)" % marina.lua.globals().shared.jobError)
    marina.e.occupied[marina.handle("dc_shed_zone")] = 7.0
    marina.e.occupied[marina.handle("dc_kiosk_zone")] = None
    marina.e.aim[0] = marina.handle("dc_handoff")
    marina.press(0, "interact")
    marina.tick()
    result = marina.lua.globals().shared.result
    check(result is not None and result.points == 2, "two required targets pay 2")

    # The runner's abort request leaves a solo job like the pause menu does.
    aborted = job({}, "marinaclearance", "marina-yard.xml")
    for tag in ("dc_shed_zone", "dc_kiosk_zone", "dc_rack_zone"):
        aborted.e.occupied[aborted.handle(tag)] = 9.0
    start(aborted)
    aborted.e.reg["level.democareer.job.request"] = "abort"
    aborted.tick()
    check(aborted.e.started is not None and aborted.e.started[1] == "demolitioncareerhq",
          "an abort request returns a solo job to the HQ")
    check(aborted.reg("level.democareer.job.request") == "", "the request is consumed")


def test_coop_inbox():
    print("Co-op dispatch")
    registry = {RECORD: "1;best.beachshade=3;best.marinaclearance=3;mail.beachshade=1;mail.marinaclearance=1"}
    hq = office(registry, multiplayer=True, players=(1, 2))
    hq.e.playerPos[1] = hq.lua.table_from([0, 0, 1])
    hq.e.playerPos[2] = hq.lua.table_from([0.5, 0, 1])
    hq.tick()
    hq.e.aim[2] = 1
    hq.press(2, "interact")
    hq.tick()
    viewers = hq.lua.globals().shared.inboxViewers
    check(viewers[2] == "leeboatslot", "a guest opens the newest mail")
    check("mail.leeboatslot" not in hq.reg(RECORD), "a guest view does not mark mail read")
    hq.press(2, "interact")
    hq.tick()
    check(hq.e.started is None, "a guest cannot launch")
    hq.e.aim[1] = 1
    hq.press(1, "interact")
    hq.tick()
    check("mail.leeboatslot=1" in hq.reg(RECORD), "the host view marks the newest mail read")
    hq.press(1, "menu_down")
    hq.tick()
    check(viewers[1] == "beachshade", "the host steps to an older email")
    hq.press(1, "interact")
    hq.tick()
    check(hq.e.started is not None and hq.e.started[1] == "demolitioncareerbeachshade", "the host launches the selection")
    check(hq.e.started[3] == "careercoop", "co-op launch keeps the careercoop layer")
    hq.e.localPlayer = 2
    texts = hq.draw()
    check(any("The host launches" in t for t in texts), "the guest sees the browse hint")


def test_kit_and_stock():
    print("Rank kit and crew stock")
    registry = {RECORD: "1;best.marinaclearance=3;best.beachshade=4"}
    engine = Engine(registry, ["beach-shade.xml"], "testkit", True, (1, 2))
    engine.load("career.lua", before_main=
        'Contracts.catalog.testkit = { sceneId = "t", file = "MOD/t.xml", title = "T", sender = "S", subject = "Kit", message = "",'
        ' earnedTools = true, supplies = { { tag = "dc_abort", name = "Cabinet", items = { blowtorch = 10, shotgun = 6 } } },'
        ' awards = { { name = "Rails", required = true, points = 1, conditions = {'
        ' { kind = "seal", name = "Rail seals", seals = "dc_beach_rail", count = 2, keep = 2 } } } } }')
    start(engine)
    engine.tick()
    check(engine.e.tools["1:blowtorch"] is True, "score 7 enables the blowtorch")
    check(engine.e.tools["1:shotgun"] is False, "the shotgun stays locked below 10 points")
    total = (engine.e.ammo["1:blowtorch"] or 0) + (engine.e.ammo["2:blowtorch"] or 0)
    check(total == 20, "without a locker, one 20-fuel crew stock is issued once (got %s)" % total)
    engine.e.health[1] = 0
    engine.tick(int(3.5 * 60))
    total = (engine.e.ammo["1:blowtorch"] or 0) + (engine.e.ammo["2:blowtorch"] or 0)
    check(total == 20, "death returns and reissues carried fuel without minting more (got %s)" % total)
    engine.e.ammo["2:blowtorch"] = 5
    engine.tick()
    engine.e.aim[2] = engine.handle("dc_abort")
    engine.press(2, "interact")
    engine.tick()
    check(engine.e.ammo["2:blowtorch"] == 15, "the cabinet tops up 10 fuel")
    supplies = list(engine.lua.globals().shared.supplies.values())
    check(supplies == [], "the cabinet shows empty after the transfer (%s)" % supplies)


def test_seal_loss():
    print("Seals")
    engine = Engine({RECORD: "1;best.marinaclearance=2"}, ["beach-shade.xml"], "beachshade")
    engine.load("career.lua")
    engine.e.occupied[engine.handle("dc_beach_shade_zone")] = 6.8
    start(engine)
    rail = engine.handles("dc_beach_rail")[1]
    engine.e.entities[rail].pos = engine.lua.table_from([71.5, 3.0, 43.2])
    engine.lua.globals().server.tick(5.1)
    awards = engine.lua.globals().shared.awards
    check(awards[2].conditions[1].text == "1 / 2 intact", "a displaced rail seal counts as lost")


def test_debug_lines():
    print("Debug lines")
    hq = office({})
    lines = [str(hq.reg("level.dcdebug.n%d" % i)) for i in range(1, int(hq.reg("level.dcdebug.count") or 0) + 1)]
    check(any(l.startswith("career: loaded, scene hq") for l in lines), "career.lua reports it loaded")
    check(any(l.startswith("career: hq init, computer") for l in lines), "server.init reports the HQ entities")
    # A callback error is recorded with its exact message and still raised.
    wrapped = hq.lua.eval('(function() local t = { boom = function() error("kaboom", 0) end }'
                         ' DebugLog.wrap("t", t) return t end)()')
    raised = False
    try:
        wrapped.boom()
    except Exception as error:
        raised = "kaboom" in str(error)
    count = int(hq.reg("level.dcdebug.count"))
    check(raised, "a wrapped callback error is raised again")
    check(str(hq.reg("level.dcdebug.n%d" % count)) == "t.boom: ERROR kaboom", "the error text is recorded once")


def test_scene_specs():
    print("Scene specs (tools/scenes)")
    import career_scene
    specs = career_scene.load_specs()
    for name, scene in sorted(specs.items()):
        if not os.path.isfile(os.path.join(career_scene.ROOT, "maps", scene["namespace"], "main.xml")):
            print("  skip  %s: maps/%s not imported" % (name, scene["namespace"]))
            continue
        try:
            career_scene.build(scene, write=False)
            check(True, "%s applies to maps/%s" % (name, scene["namespace"]))
        except career_scene.SpecError as error:
            check(False, "%s: %s" % (name, error))


def test_job_layers():
    print("Job layers")
    import xml.etree.ElementTree as ET
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in sorted(os.listdir(root)):
        if not name.endswith(".xml"):
            continue
        tree = ET.parse(os.path.join(root, name)).getroot()
        if tree.tag != "prefab":
            continue
        check(len(list(tree)) == 1, "%s has one root element (A17: an instance loads only the first)" % name)
        lost = [e.get("tags") for c in tree.iter("compound") for e in c.iter() if e is not c and e.get("tags")]
        check(not lost, "%s tags nothing inside a <compound> (A61: those tags are not findable) %s" % (name, lost or ""))


def run_discovered(filters):
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests")
    for path in sorted(glob.glob(os.path.join(folder, "test_*.py"))):
        name = os.path.splitext(os.path.basename(path))[0]
        if filters and not any(f in name for f in filters):
            continue
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        print("[%s]" % name)
        module.run()


if __name__ == "__main__":
    test_syntax()
    test_catalog()
    test_solo_loop()
    test_marina_regression()
    test_coop_inbox()
    test_kit_and_stock()
    test_seal_loss()
    test_debug_lines()
    test_scene_specs()
    test_job_layers()
    run_discovered(sys.argv[1:])
    print("\n%d failure(s)" % len(failures))
    sys.exit(1 if failures else 0)
