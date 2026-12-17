"""Core tests: the solo office -> job -> office loop (a worked job test) and Marina."""

from harness import Engine, RECORD, check, job, occupy_footprint, office, set_footprint_share, start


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
    check(any("Lower Sun deck to 0.8 m" in t for t in texts), "the briefing lists the height condition")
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
    rails = beach.handles("dc_beach_post")
    beach.e.occupied[zone] = 6.8
    beach.e.occupied[beach.handle("dc_veranda_zone")] = 6.4
    beach.e.occupied[lanes[2]] = 6.0
    start(beach)
    check(beach.lua.globals().shared.jobError is None, "job 2 loads without errors (%s)" % beach.lua.globals().shared.jobError)
    beach.tick()
    check(beach.e.tools["0:sledge"] is True and beach.e.tools["0:blowtorch"] is False, "job 2 uses the starter kit")
    texts = beach.draw()
    check(any("2.6 m high" in t for t in texts), "HUD shows the sunshade height")
    check(any("1 of 4 sections blocked" in t for t in texts), "HUD shows the blocked walkway")

    beach.finish()
    check(beach.lua.globals().shared.result is None, "submitting with required work open is refused")

    beach.e.occupied[zone] = 4.6
    beach.e.occupied[beach.handle("dc_veranda_zone")] = None
    beach.e.occupied[lanes[2]] = None
    beach.e.occupied[lanes[3]] = 5.5  # the shade fell into the walkway
    beach.finish()
    check(beach.lua.globals().shared.result is None, "rubble left in the walkway blocks the handoff")

    beach.e.occupied[lanes[3]] = None
    beach.e.voxels[rails[0]] = int(beach.e.entities[rails[0]].voxels * 0.9)
    beach.finish()
    result = beach.lua.globals().shared.result
    check(result is not None and result.points == 3 and result.gained == 3, "required-only finish pays 3")
    check("best.beachshade=3" in beach.reg(RECORD), "best saved for job 2")

    beach.tick(300)
    check(beach.e.started[1] == "demolitioncareerhq", "the crew returns to headquarters")

    replay = job(dict(beach.e.reg.items()), "beachshade", "beach-shade.xml")
    replay.e.occupied[replay.handle("dc_beach_shade_zone")] = 6.8
    replay.e.occupied[replay.handle("dc_veranda_zone")] = 6.4
    start(replay)
    replay.e.occupied[replay.handle("dc_beach_shade_zone")] = 4.5
    replay.e.occupied[replay.handle("dc_veranda_zone")] = None
    replay.finish()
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

    # Job 7 launches once job 6 is done; job 8 follows it.
    unlocked = ";".join("best.%s=1" % i for i in ("beachshade", "cullbus", "leeboatslot", "mallaisle",
                                                   "marinaclearance", "villaglass"))
    built = office({RECORD: "1;" + unlocked})
    built.e.screen = 2
    built.e.reg["level.democareer.office.request"] = "read:marinaboatdoor"
    built.tick()
    built.e.reg["level.democareer.office.request"] = "launch:marinaboatdoor"
    built.tick()
    check(built.e.started is not None and built.e.started[1] == "demolitioncareermarinaboatdoor"
          and built.e.started[2] == "MOD/marinaboatdoor.xml", "job 7 launches the Boathouse scene")
    fish = office({RECORD: "1;" + unlocked + ";best.marinaboatdoor=1"})
    fish.e.screen = 2
    fish.e.reg["level.democareer.office.request"] = "read:rockfishline"
    fish.tick()
    fish.e.reg["level.democareer.office.request"] = "launch:rockfishline"
    fish.tick()
    check("mail.rockfishline=1" in fish.reg(RECORD) and fish.e.started is not None
          and fish.e.started[2] == "MOD/rockfishline.xml", "job 8 launches the fish hall")
    # Each later email must launch its own scene after a minimum-score career.
    import run_ingame
    for contract in run_ingame.contract_order()[8:]:
        preview = office({RECORD: run_ingame.fixture_record([contract])})
        preview.e.screen = 2
        for action in ("read", "launch"):
            preview.e.reg["level.democareer.office.request"] = action + ":" + contract
            preview.tick()
        check("mail." + contract + "=1" in preview.reg(RECORD), contract + " opens after its predecessor")
        definition = preview.lua.eval("_T.contracts")[contract]
        if definition.file:
            check(preview.e.started is not None and preview.e.started[2] == definition.file,
                  contract + " launches its scene from HQ")
        else:
            check(preview.e.started is None, contract + " stays a preview until built")


def marina_site(registry=None):
    """Job 1 with its starting geometry: the stock picnic shed's ridge 5.3 m
    above its floor, market tables standing and the shed floor occupied."""
    marina = job({} if registry is None else registry, "marinaclearance", "marina-yard.xml")
    marina.e.occupied[marina.handle("dc_shed_zone")] = 16.3
    marina.e.occupied[marina.handle("dc_market_zone")] = 11.9
    occupy_footprint(marina, "dc_shed_floor")
    start(marina)
    return marina


def test_marina_regression():
    print("Marina regression")
    marina = marina_site()
    check(marina.lua.globals().shared.jobError is None, "Marina loads (%s)" % marina.lua.globals().shared.jobError)
    marina.tick()
    check(marina.e.tools["0:sledge"] is True and marina.e.tools["0:blowtorch"] is False, "job 1 uses the starter kit")
    marina.e.occupied[marina.handle("dc_shed_zone")] = 12.0
    marina.finish()
    check(marina.lua.globals().shared.result is None, "the shed standing 1 m above its floor blocks the handoff")
    marina.e.occupied[marina.handle("dc_shed_zone")] = 11.7
    marina.e.occupied[marina.handle("dc_market_zone")] = None
    set_footprint_share(marina, "dc_shed_floor", 0.85)
    marina.finish()
    result = marina.lua.globals().shared.result
    check(result is not None and result.points == 2, "the shed down to 0.7 m pays the 2 required points")

    clean = marina_site()
    clean.e.occupied[clean.handle("dc_shed_zone")] = 11.3
    clean.e.occupied[clean.handle("dc_market_zone")] = None
    set_footprint_share(clean, "dc_shed_floor", 0.9)
    clean.finish()
    result = clean.lua.globals().shared.result
    check(result is not None and result.points == 3, "a cleared shed floor adds the bonus point")

    # The runner's abort request leaves a solo job like the pause menu does.
    aborted = marina_site()
    aborted.e.reg["level.democareer.job.request"] = "abort"
    aborted.tick()
    check(aborted.e.started is not None and aborted.e.started[1] == "demolitioncareerhq",
          "an abort request returns a solo job to the HQ")
    check(aborted.reg("level.democareer.job.request") == "", "the request is consumed")
