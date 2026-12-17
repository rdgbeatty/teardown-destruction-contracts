"""Career economy (docs/ECONOMY.md): payouts, settlement, HQ catch-up, the
equipment shop and effective capacity. Offline only: the engine's handling of
game.tool.<id>.ammo is unverified in game (docs/assumptions/economy.md).

Run: python3 tools/test_career.py economy
"""

import os
import re

import harness
from harness import Engine, RECORD, check, job, office, start
from core_tests.career_loop import marina_site
from harness import set_footprint_share
import test_leeboatslot as lee

OFFICE = "level.democareer.office."
JOBS_1_2 = "best.beachshade=3;best.marinaclearance=2;mail.beachshade=1;mail.marinaclearance=1"


def record(engine):
    """The career record as a dict of ints (empty for no record)."""
    raw = engine.reg(RECORD) if RECORD in list(engine.e.reg.keys()) else ""
    if not raw:
        return {}
    parts = raw.split(";")
    return {k: int(v) for k, v in (p.split("=") for p in parts[1:])}


def base_save_keys(engine):
    """Registry keys under savegame. other than the career record."""
    return sorted(k for k in engine.e.reg.keys() if str(k).startswith("savegame.") and k != RECORD)


def result(engine):
    return engine.lua.globals().shared.result


# ---------------------------------------------------------------------------
# Payout table and settlement
# ---------------------------------------------------------------------------

def test_payout_table():
    print("economy: payout table")
    hq = office({})
    lua = hq.lua
    order = list(lua.eval("Contracts.order").values())
    payouts = lua.eval("Economy.payouts")
    keys = list(payouts.keys())
    check(sorted(keys) == sorted(order) and len(keys) == 20, "one payout row per contract, no extras")
    source = harness.tdlua.read(os.path.join(harness.MOD, "scripts", "economy.lua"))
    table = source[source.index("local payouts = {"):source.index("\n}", source.index("local payouts = {"))]
    ids = re.findall(r"^\t([a-z0-9_]+) = \{", table, re.M)
    check(len(ids) == len(set(ids)) == 20, "no contract ID is listed twice in the payout table")
    tiers = [(2, 50, 25), (4, 100, 50), (5, 200, 100), (5, 300, 150), (4, 500, 250)]
    expected = []
    for count, fee, bonus in tiers:
        expected += [(fee, bonus)] * count
    actual = [(payouts[i].fee, payouts[i].bonus) for i in order]
    check(actual == expected, "amounts follow the career order's tiers")
    check(sum(f for f, _ in actual) == 5000 and sum(f + b for f, b in actual) == 7500,
          "fees total $5,000, $7,500 with every bonus")
    points = lua.eval("(function() local r, t = 0, 0 for _, id in ipairs(Contracts.order) do"
                      " local q, b = Contracts.points(Contracts.catalog[id]) r = r + q t = t + q + b end"
                      " return r, t end)()")
    check(tuple(points) == (144, 204), "required and perfect points stay 144 / 204 (%s)" % (points,))


def test_migration_example():
    print("economy: HQ catch-up on a legacy save")
    legacy = "1;best.beachshade=3;best.marinaclearance=3;cash=35;mail.marinaclearance=1;valuable.%s=1" % \
        "marina_painting1".encode().hex()
    hq = office({RECORD: legacy})
    saved = record(hq)
    check(saved["cash"] == 160, "perfect job 1, required job 2 and $35 become $160 (got %s)" % saved.get("cash"))
    check(saved["paid.marinaclearance"] == 2 and saved["paid.beachshade"] == 1, "both contracts are marked paid")
    check(saved["valuable.%s" % "marina_painting1".encode().hex()] == 1, "the painting flag is untouched")
    check(hq.reg(OFFICE + "catchup") == "Back pay credited  $125", "HQ shows the one-time catch-up")
    check(hq.reg(OFFICE + "cash") == 160, "HQ publishes the new balance")
    again = office(dict(hq.e.reg.items()))
    check(record(again)["cash"] == 160 and again.reg(RECORD) == hq.reg(RECORD), "reopening HQ changes nothing")
    check(again.reg(OFFICE + "catchup") == "", "the catch-up is not repeated")
    check(base_save_keys(again) == [], "no base campaign keys are written")

    # Cash on hand never stands in for payment: a rich save is still owed.
    rich = office({RECORD: "1;best.marinaclearance=2;cash=5000"})
    check(record(rich)["cash"] == 5050, "cash on hand does not count as a paid fee")

    # A new career owes nothing and writes nothing.
    fresh = office({})
    check(RECORD not in list(fresh.e.reg.keys()) or fresh.reg(RECORD) in ("", None), "a new career writes no record")


def test_handoff_settlement():
    print("economy: handoff settlement")
    marina = marina_site()
    marina.e.occupied[marina.handle("dc_shed_zone")] = 11.7
    marina.e.occupied[marina.handle("dc_market_zone")] = None
    set_footprint_share(marina, "dc_shed_floor", 0.85)
    marina.finish()
    r = result(marina)
    check(r is not None and r.fee == 50 and r.bonusCash == 0 and r.cash == 50, "a required finish pays the $50 fee")
    check(record(marina)["paid.marinaclearance"] == 1, "job 1 is marked fee paid")
    texts = marina.draw()
    check("Fee $50" in texts and any(t.startswith("Balance $50") for t in texts), "the result card shows fee and balance")

    # Repeated submission: the job is already complete; nothing changes.
    before = marina.reg(RECORD)
    marina.finish()
    check(marina.reg(RECORD) == before, "a second submission leaves cash and claims unchanged")

    # Worse replay: equal or lower points earn nothing.
    worse = marina_site(dict(marina.e.reg.items()))
    worse.e.occupied[worse.handle("dc_shed_zone")] = 11.7
    worse.e.occupied[worse.handle("dc_market_zone")] = None
    set_footprint_share(worse, "dc_shed_floor", 0.85)
    worse.finish()
    check(result(worse).fee == 0 and result(worse).cash == 50, "an equal replay pays nothing")
    check("No new contract cash" in worse.draw(), "the card says so")

    # Improved replay: just the missing bonus.
    better = marina_site(dict(worse.e.reg.items()))
    better.e.occupied[better.handle("dc_shed_zone")] = 11.3
    better.e.occupied[better.handle("dc_market_zone")] = None
    set_footprint_share(better, "dc_shed_floor", 0.9)
    better.finish()
    check(result(better).fee == 0 and result(better).bonusCash == 25 and result(better).cash == 75,
          "a perfect replay pays only the $25 bonus")
    again = marina_site(dict(better.e.reg.items()))
    again.e.occupied[again.handle("dc_shed_zone")] = 11.3
    again.e.occupied[again.handle("dc_market_zone")] = None
    set_footprint_share(again, "dc_shed_floor", 0.9)
    again.finish()
    check(result(again).bonusCash == 0 and result(again).cash == 75, "repeating the perfect run pays $0")

    # Failed handoff: required work open writes nothing.
    failed = marina_site(dict(again.e.reg.items()))
    before = failed.reg(RECORD)
    failed.finish()
    check(result(failed) is None and failed.reg(RECORD) == before, "a refused handoff writes nothing")

    # Abort after a valuable pickup: the find is banked, no contract cash.
    site = Engine({RECORD: "1;best.marinaclearance=2;paid.marinaclearance=1;cash=50"}, ["marina-yard.xml"],
                  "beachshade")
    site.load("career.lua")
    index = max(int(k) for k in site.e.entities.keys()) + 1
    site.e.entities[index] = site.lua.table_from({"kind": "body", "pos": site.lua.table_from([0, 0, 0]),
                                                  "tags": site.lua.table_from({"valuable": "test_find", "value": "35"})})
    start(site)
    site.e.aim[0] = index
    site.press(0, "interact")
    site.tick()
    check(record(site)["cash"] == 85, "a find pays at once")
    site.e.reg["level.democareer.job.request"] = "abort"
    site.tick()
    check(record(site)["cash"] == 85 and "paid.beachshade" not in record(site), "abort keeps the find and pays no fee")
    hq = office(dict(site.e.reg.items()))
    check(record(hq)["cash"] == 85, "HQ catch-up owes nothing for an aborted job")
    check(base_save_keys(hq) == [], "no base campaign keys are written")


def test_rank_cash():
    print("economy: rank cash")
    # 159 points banked: jobs 1-19 paid and the 130/140 ranks already credited.
    order = ["marinaclearance", "beachshade", "leeboatslot", "villaglass", "mallaisle", "cullbus",
             "marinaboatdoor", "rockfishline", "fruststage", "islatents", "quilezbypass", "beachbar",
             "leeoffice", "villapitlane", "cullhalfhouse", "islaslipway", "frustmarket", "rockthreeshifts",
             "mallreopen", "quilezsignoff"]
    hq = office({RECORD: "1;best.marinaclearance=121;cash=0"})
    saved = record(hq)
    check(saved["cash"] == 50 + 25 + 0, "a single job's best is paid by tier only (got %s)" % saved["cash"])
    # 121 points: no cash rank yet (130 is the first).
    check("rankcash.130" not in saved, "121 points earn no rank cash")

    multi = office({RECORD: "1;best.marinaclearance=165;paid.marinaclearance=2;cash=0"})
    saved = record(multi)
    check(saved["cash"] == 6000 and saved["rankcash.130"] == saved["rankcash.140"] == saved["rankcash.160"] == 1,
          "crossing 130, 140 and 160 at once credits $6,000 (got %s)" % saved["cash"])
    again = office(dict(multi.e.reg.items()))
    check(record(again)["cash"] == 6000, "rank cash is credited once")

    # At handoff the rank award is on the receipt.
    registry = {RECORD: "1;best.marinaclearance=2;best.beachshade=127;paid.marinaclearance=1;paid.beachshade=2;cash=0"}
    marina = marina_site(registry)
    marina.e.occupied[marina.handle("dc_shed_zone")] = 11.3
    marina.e.occupied[marina.handle("dc_market_zone")] = None
    set_footprint_share(marina, "dc_shed_floor", 0.9)
    marina.finish()
    r = result(marina)
    check(r.bonusCash == 25 and r.rankCash == 1000 and r.cash == 1025, "the 130 rank pays $1,000 with the bonus")
    check(any("Rank award $1000" in t for t in marina.draw()), "the card shows the rank award")


def test_bad_records():
    print("economy: malformed, future and impossible records")
    cases = {
        "malformed": "1;cash=abc",
        "future version": "2;cash=5;best.marinaclearance=3",
        "unknown payment": "1;best.marinaclearance=3;paid.nosuchjob=1",
        "payment tier 3": "1;best.marinaclearance=3;paid.marinaclearance=3",
        "impossible steps": "1;best.marinaclearance=3;upgrade.blowtorch.ammo=9",
        "unknown upgrade": "1;best.marinaclearance=3;upgrade.blowtorch.range=1",
    }
    for name, raw in cases.items():
        hq = office({RECORD: raw})
        hq.e.screen = 2
        hq.e.reg[OFFICE + "request"] = "buy:1_0"
        hq.tick()
        hq.e.reg[OFFICE + "request"] = "read:marinaclearance"
        hq.tick()
        check(hq.reg(RECORD) == raw and hq.reg(OFFICE + "error") != "",
              "%s: HQ shows an error and writes nothing" % name)
        site = marina_site({RECORD: raw})
        site.e.occupied[site.handle("dc_shed_zone")] = 11.3
        site.e.occupied[site.handle("dc_market_zone")] = None
        set_footprint_share(site, "dc_shed_floor", 0.9)
        site.finish()
        check(site.reg(RECORD) == raw and result(site) is None, "%s: a handoff writes nothing" % name)
    # Unknown well-formed fields survive a settlement write.
    hq = office({RECORD: "1;best.marinaclearance=2;future.thing=7"})
    check(record(hq).get("future.thing") == 7 and record(hq)["cash"] == 50, "unknown fields are preserved")


# ---------------------------------------------------------------------------
# Shop
# ---------------------------------------------------------------------------

def shop_hq(raw, **kwargs):
    hq = office({RECORD: raw}, **kwargs)
    hq.e.screen = 2
    return hq


def request(hq, text):
    hq.e.reg[OFFICE + "request"] = text
    hq.tick()


PAID_1_2 = JOBS_1_2 + ";paid.beachshade=1;paid.marinaclearance=1"


def test_shop_rules():
    print("economy: shop offers and purchase rules")
    hq = shop_hq("1;%s;cash=100" % PAID_1_2)
    check(hq.reg(OFFICE + "shop.1.tool") == "loc@TOOL_NAME_BLOWTORCH" and hq.reg(OFFICE + "shop.1.state") == "available",
          "row 1 is the blowtorch fuel, available at 5 points")
    check(hq.reg(OFFICE + "shop.1.value") == 20 and hq.reg(OFFICE + "shop.1.next") == 30
          and hq.reg(OFFICE + "shop.1.price") == 100, "fuel 20 -> 30 for $100")
    check(hq.reg(OFFICE + "shop.2.state") == "locked", "the shotgun rows are locked below 10 points")
    count = hq.reg(OFFICE + "shop.count")
    check(count == 29, "every installed upgrade row is listed (%s)" % count)

    request(hq, "buy:1_0")
    saved = record(hq)
    check(saved["cash"] == 0 and saved["upgrade.blowtorch.ammo"] == 1 and saved["shoprev"] == 1,
          "a $100 purchase with exactly $100 leaves $0, one step, revision 1")
    check(hq.reg(OFFICE + "shop.status") == "Bought for $100. Cash left $0.", "success is acknowledged")
    check(hq.reg(OFFICE + "shop.1.value") == 30 and hq.reg(OFFICE + "cash") == 0, "the shop republishes")
    before = hq.reg(RECORD)
    request(hq, "buy:1_0")
    check(hq.reg(RECORD) == before and "Prices changed" in hq.reg(OFFICE + "shop.status"),
          "repeating the same request is stale and debits nothing")
    request(hq, "buy:1_1")
    check(hq.reg(RECORD) == before and hq.reg(OFFICE + "shop.status") == "Not enough cash for this upgrade.",
          "insufficient cash is refused")

    rich = shop_hq("1;%s;cash=1000;upgrade.blowtorch.ammo=4;shoprev=4" % PAID_1_2)
    request(rich, "buy:1_4")
    check(record(rich)["cash"] == 1000 and "maximum" in rich.reg(OFFICE + "shop.status"), "a maxed upgrade is refused")
    check(rich.reg(OFFICE + "shop.1.state") == "maxed", "the row shows maxed")
    for bad in ("buy:999_4", "buy:0_4", "buy:abc", "buy:1_99999999", "buy:1"):
        request(rich, bad)
        check(record(rich)["cash"] == 1000, "%s is refused" % bad)
    request(rich, "buy:2_4")
    check(record(rich)["cash"] == 1000 and "rank" in rich.reg(OFFICE + "shop.status"), "a locked tool is refused")

    shotgun = shop_hq("1;best.marinaclearance=10;paid.marinaclearance=2;cash=1000")
    check(shotgun.reg(OFFICE + "shop.3.state") == "unavailable", "unverified properties (shotgun range) are read-only")
    request(shotgun, "buy:3_0")
    check(record(shotgun)["cash"] == 1000, "an unavailable upgrade is refused")
    request(shotgun, "buy:2_0")
    check(record(shotgun)["cash"] == 800 and record(shotgun)["upgrade.shotgun.ammo"] == 1, "shotgun shells sell for $200")

    launching = shop_hq("1;%s;cash=100" % PAID_1_2)
    request(launching, "read:leeboatslot")
    request(launching, "launch:leeboatslot")
    before = launching.reg(RECORD)
    request(launching, "buy:1_0")
    check(launching.reg(RECORD) == before, "no purchase while the launch transition is pending")

    unfocused = shop_hq("1;%s;cash=100" % PAID_1_2)
    unfocused.e.screen = 0
    request(unfocused, "buy:1_0")
    check(record(unfocused)["cash"] == 100, "the terminal request needs the terminal focused")
    check(base_save_keys(unfocused) == [], "no base campaign keys are written")


def test_capacity_in_job():
    print("economy: bought capacity in the field")
    raw = "1;%s;mail.leeboatslot=1;cash=0;upgrade.blowtorch.ammo=1;shoprev=1" % PAID_1_2
    engine = lee.site({RECORD: raw})
    engine.tick()
    check(engine.e.ammo["0:blowtorch"] == 30, "job 3 starts with 30 fuel after one step (%s)" % engine.e.ammo["0:blowtorch"])
    check(engine.reg("game.tool.blowtorch.ammo.max") == 30 and engine.reg("game.tool.blowtorch.ammo") == 30,
          "the runtime capacity is 30")
    check(engine.reg(RECORD) == raw, "loading a job writes nothing")

    coop = lee.site({RECORD: raw}, multiplayer=True, players=(1, 2))
    coop.tick()
    total = (coop.e.ammo["1:blowtorch"] or 0) + (coop.e.ammo["2:blowtorch"] or 0)
    check(total == 30, "two players share one 30-fuel starting allocation (got %s)" % total)
    coop.e.health[1] = 0
    coop.tick(int(3.5 * 60))
    total = (coop.e.ammo["1:blowtorch"] or 0) + (coop.e.ammo["2:blowtorch"] or 0)
    check(total == 30, "death does not refill the stock (got %s)" % total)
    coop.e.players = coop.lua.table_from([1, 2, 3])
    coop.tick(5)
    total = sum((coop.e.ammo["%d:blowtorch" % p] or 0) for p in (1, 2, 3))
    check(total == 30, "a late joiner gets no extra stock (got %s)" % total)
    check(coop.reg(RECORD) == raw and base_save_keys(coop) == [], "no record or base-save writes in the field")

    # Jobs 1 and 2 keep the starter kit, whatever was bought.
    replay = marina_site({RECORD: raw})
    replay.tick()
    check(replay.e.tools["0:blowtorch"] is False, "job 1 replays keep the starter kit")


# ---------------------------------------------------------------------------
# The three HQ views
# ---------------------------------------------------------------------------

def terminal(registry):
    term = Engine(dict(registry), [], None, screen=True)
    term.load("terminal.lua")
    term.e.uiScreen = 2
    term.e.screen = 2
    term.draw()
    return term


def click(engine, label):
    engine.e.click = label
    texts = engine.draw()
    engine.e.click = None
    return texts


def test_terminal_shop():
    print("economy: solo terminal Equipment tab")
    hq = shop_hq("1;%s;cash=100" % PAID_1_2)
    term = terminal(hq.e.reg.items())
    texts = click(term, "Equipment")
    texts = term.draw()
    check("Equipment" in texts and "[loc@TOOL_NAME_BLOWTORCH]" in texts, "the Equipment tab lists the blowtorch")
    check("[loc@TOOL_NAME_SHOTGUN]" in texts, "the next tool is previewed")
    check(not any("ROCKET" in t for t in texts), "later locked tools stay hidden")
    click(term, "loc@TOOL_NAME_BLOWTORCH")
    texts = term.draw()
    check("Owned  20   →   Next  30" in texts and "Price  $100" in texts and "Cash after purchase  $0" in texts,
          "the quote shows owned, next, price and cash after")
    check(term.reg(OFFICE + "request") == "", "selecting sends nothing")
    click(term, "Buy upgrade")
    texts = term.draw()
    check("[Confirm purchase]" in texts and "[Cancel]" in texts, "buying asks for confirmation")
    check(term.reg(OFFICE + "request") == "", "the first press sends nothing")
    click(term, "Cancel")
    check("[Buy upgrade]" in term.draw() and term.reg(OFFICE + "request") == "", "cancel returns to the quote")
    click(term, "Buy upgrade")
    click(term, "Confirm purchase")
    check(term.reg(OFFICE + "request") == "buy:1_0", "confirm requests row 1 at revision 0")
    check("Purchasing..." in term.draw(), "the view waits for the answer")
    term.e.reg[OFFICE + "request"] = ""
    click(term, "Confirm purchase")
    click(term, "Buy upgrade")
    check(term.reg(OFFICE + "request") == "", "repeat input is ignored while pending")
    for _ in range(181):
        term.draw()
    check("[Buy upgrade]" in term.draw(), "an unanswered request stops waiting after 180 frames")

    # The server applies it; the screen sees the fresh balance.
    hq.e.reg[OFFICE + "request"] = "buy:1_0"
    hq.tick()
    for key in list(hq.e.reg.keys()):
        term.e.reg[key] = hq.e.reg[key]
    texts = term.draw()
    check("Cash  $0" in texts and "Owned  30   →   Next  40" in texts, "the screen shows the new balance and value")
    check("Bought for $100. Cash left $0." in texts, "and the acknowledgement")
    check(record(hq).get("mail.leeboatslot") is None and hq.e.started is None,
          "a purchase neither marks mail read nor launches")

    # Stale screen: a quote taken at revision 0 after another purchase landed.
    stale = shop_hq("1;%s;cash=300" % PAID_1_2)
    term = terminal(stale.e.reg.items())
    click(term, "Equipment")
    click(term, "loc@TOOL_NAME_BLOWTORCH")
    click(term, "Buy upgrade")
    click(term, "Confirm purchase")
    first = term.reg(OFFICE + "request")
    stale.e.reg[OFFICE + "request"] = first
    stale.tick()
    stale.e.reg[OFFICE + "request"] = first  # a second rapid confirmation of the same quote
    stale.tick()
    check(record(stale)["cash"] == 200 and record(stale)["upgrade.blowtorch.ammo"] == 1,
          "two confirmations of one quote debit once")

    # Focus loss drops the quote and returns to the mail.
    term = terminal(shop_hq("1;%s;cash=100" % PAID_1_2).e.reg.items())
    click(term, "Equipment")
    click(term, "loc@TOOL_NAME_BLOWTORCH")
    click(term, "Buy upgrade")
    term.e.screen = 0
    term.draw()
    term.e.screen = 2
    texts = term.draw()
    check("Dispatch" in texts and "[Confirm purchase]" not in texts, "leaving the computer drops the quote")
    term.e.screen = 0
    click(term, "Confirm purchase")
    check(term.reg(OFFICE + "request") == "", "an unfocused screen sends nothing")
    # Paging back to dispatch still works.
    term.e.screen = 2
    term.draw()
    click(term, "Equipment")
    click(term, "Mail")
    check("Dispatch" in term.draw(), "the Mail tab returns to dispatch")


def test_pause_shop():
    print("economy: solo pause-menu Equipment tab")
    hq = shop_hq("1;%s;cash=100" % PAID_1_2)
    hq.e.screen = 0
    hq.e.click = "Open contract inbox"
    hq.lua.globals().client.tick(0)
    hq.e.click = None
    click(hq, "Equipment")
    click(hq, "loc@TOOL_NAME_BLOWTORCH")
    click(hq, "Buy upgrade")
    hq.e.serverCalls = hq.lua.table()
    click(hq, "Confirm purchase")
    calls = [list(c.values()) for c in hq.e.serverCalls.values()]
    check(calls == [["server.officeAction", "buy", "1_0"]], "confirm calls the server once (%s)" % calls)
    hq.lua.globals().server.officeAction("buy", "1_0")
    hq.lua.globals().server.officeAction("buy", "1_0")
    check(record(hq)["cash"] == 0 and record(hq)["upgrade.blowtorch.ammo"] == 1, "the pause inbox buys one step")
    hq.e.screen = 2
    hq.lua.globals().server.officeAction("buy", "1_1")
    check(record(hq)["shoprev"] == 1, "the pause action keeps its focus guard")


def test_coop_shop():
    print("economy: co-op Equipment tab")
    hq = office({RECORD: "1;%s;cash=250" % PAID_1_2}, multiplayer=True, players=(1, 2))
    hq.e.playerPos[1] = hq.lua.table_from([0, 0, 1])
    hq.e.playerPos[2] = hq.lua.table_from([0.5, 0, 1])
    hq.e.aim[1] = 1
    hq.e.aim[2] = 1
    for p in (1, 2):
        hq.press(p, "interact")
    hq.tick()
    for p in (1, 2):
        hq.press(p, "menu_right")
    hq.tick()
    shops = hq.lua.globals().shared.shopViewers
    check(shops[1].row == 1 and shops[2].row == 1, "right opens the Equipment tab on the first row")
    hq.press(2, "interact")
    hq.tick()
    hq.press(2, "interact")
    hq.tick()
    check(record(hq)["cash"] == 250, "a guest cannot spend")
    hq.e.localPlayer = 2
    check(any("The host buys" in t for t in hq.draw()), "the guest sees the host-only hint")
    hq.press(1, "interact")
    hq.tick()
    check(shops[1].quote == 0 and record(hq)["cash"] == 250, "the host's first press quotes")
    hq.e.localPlayer = 1
    check(any("confirm" in t for t in hq.draw()), "the host sees the confirm hint")
    hq.press(1, "interact")
    hq.tick()
    check(record(hq)["cash"] == 150 and record(hq)["upgrade.blowtorch.ammo"] == 1, "the second press buys one step")
    hq.press(1, "interact")
    hq.tick()
    check(record(hq)["cash"] == 150, "a rapid third press only quotes again")
    hq.press(1, "menu_down")
    hq.tick()
    check(shops[1].quote is None, "moving the selection drops the quote")
    hq.press(1, "menu_left")
    hq.tick()
    check(shops[1] is None and hq.lua.globals().shared.inboxViewers[1] is not None, "left returns to the mail")
    check(hq.e.started is None, "nothing launched")
    hq.e.playerPos[2] = hq.lua.table_from([10, 0, 10])
    hq.tick()
    check(shops[2] is None, "walking away closes the guest's view")


def test_end_to_end():
    print("economy: new career -> jobs 1 and 2 -> purchase -> job 3")
    hq = office({})
    hq.e.screen = 2
    request(hq, "read:marinaclearance")
    request(hq, "launch:marinaclearance")
    marina = marina_site(dict(hq.e.reg.items()))
    marina.e.occupied[marina.handle("dc_shed_zone")] = 11.7
    marina.e.occupied[marina.handle("dc_market_zone")] = None
    set_footprint_share(marina, "dc_shed_floor", 0.85)
    marina.finish()
    check(result(marina).points == 2 and result(marina).cash == 50, "job 1 required: 2 points, $50")
    hq = office(dict(marina.e.reg.items()))
    hq.e.screen = 2
    request(hq, "read:beachshade")
    beach = job(dict(hq.e.reg.items()), "beachshade", "beach-shade.xml")
    zone = beach.handle("dc_beach_shade_zone")
    rails = beach.handles("dc_beach_post")
    beach.e.occupied[zone] = 6.8
    beach.e.occupied[beach.handle("dc_veranda_zone")] = 6.4
    start(beach)
    beach.e.occupied[zone] = 4.6
    beach.e.occupied[beach.handle("dc_veranda_zone")] = None
    beach.e.voxels[rails[0]] = int(beach.e.entities[rails[0]].voxels * 0.9)
    beach.finish()
    check(result(beach).points == 3 and result(beach).cash == 100, "job 2 required: 5 points, $100")
    hq = office(dict(beach.e.reg.items()))
    check(hq.reg(OFFICE + "score") == 5 and hq.reg(OFFICE + "cash") == 100 and hq.reg(OFFICE + "catchup") == "",
          "HQ: 5 points, $100, nothing to catch up")
    hq.e.screen = 2
    request(hq, "buy:1_0")
    request(hq, "read:leeboatslot")
    request(hq, "launch:leeboatslot")
    check(hq.e.started[1] == "demolitioncareerleeboatslot" and record(hq)["cash"] == 0, "bought fuel, job 3 launched")
    lee3 = lee.site(dict(hq.e.reg.items()))
    lee3.tick()
    check(lee3.e.ammo["0:blowtorch"] == 30, "job 3 starts with 30 fuel")
    lee.finish_required(lee3)
    lee3.finish()
    check(result(lee3).fee == 100 and result(lee3).bonusCash == 50 and result(lee3).cash == 150,
          "a perfect job 3 pays $100 and the $50 bonus")


def run():
    test_payout_table()
    test_migration_example()
    test_handoff_settlement()
    test_rank_cash()
    test_bad_records()
    test_shop_rules()
    test_capacity_in_job()
    test_terminal_shop()
    test_pause_shop()
    test_coop_shop()
    test_end_to_end()
