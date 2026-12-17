"""Core tests: co-op inbox, kit and crew stock, seals, debug lines."""

from harness import Engine, RECORD, check, office, start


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
        ' { kind = "seal", name = "Roof posts", seals = "dc_beach_post", count = 2, keep = 2 } } } } }')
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
    engine.e.occupied[engine.handle("dc_veranda_zone")] = 6.4
    start(engine)
    rail = engine.handles("dc_beach_post")[1]
    engine.e.entities[rail].pos = engine.lua.table_from([63.2, 0.2, 51.4])
    engine.lua.globals().server.tick(5.1)
    awards = engine.lua.globals().shared.awards
    check(awards[2].conditions[1].text == "1 / 2 intact", "a displaced roof post counts as lost")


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
