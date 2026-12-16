"""Career economy balance report (docs/ECONOMY.md, balance checks).

Runs the real scripts (scripts/economy.lua through the offline harness) with
each contract's actual points, the payout table and the installed gRanks and
gTools, and walks the four routes of the design through jobs 1 to 20:

    required      every job at exactly its required points, no finds
    required+finds  the same, collecting every find on each map's first visit
    bonuses       every job perfect, no finds
    everything    every job perfect and every find

For each route it prints cash before each job with no purchases, then the
same route spending greedily before each job (cheapest available supported
step first), with the steps bought. Finds are counted three ways: the
design's proposal ($500 per map plus the painting), those placed offline
(tools/scenes/_finds.py) and those verified in game (none yet).

Usage: python3 tools/economy_report.py [--finds proposed|placed]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes"))
from harness import RECORD, office  # noqa: E402
from _finds import FINDS  # noqa: E402

# The official map of each contract, in career order (docs/MISSION_CATALOG.md).
MAP_OF = {
    "marinaclearance": "westpointmarina", "beachshade": "muratoribeach", "leeboatslot": "leechemicals",
    "villaglass": "villagordon", "mallaisle": "evertidesmall", "cullbus": "cullington",
    "marinaboatdoor": "westpointmarina", "rockfishline": "hollowrockisland", "fruststage": "frustrum",
    "islatents": "islaestocastica", "quilezbypass": "quilezsecurity", "beachbar": "muratoribeach",
    "leeoffice": "leechemicals", "villapitlane": "villagordon", "cullhalfhouse": "cullington",
    "islaslipway": "islaestocastica", "frustmarket": "frustrum", "rockthreeshifts": "hollowrockisland",
    "mallreopen": "evertidesmall", "quilezsignoff": "quilezsecurity",
}
ROUTES = [("required", False, False), ("required+finds", False, True),
          ("bonuses", True, False), ("everything", True, True)]
CHECKPOINTS = ("marinaboatdoor", "beachbar", "frustmarket", "quilezsignoff")


def find_values(mode):
    """Cash per map for finds: the design's proposal or the placed manifest."""
    if mode == "placed":
        return {name: sum(f["value"] for f in finds) for name, finds in FINDS.items()}
    values = {name: 500 for name in set(MAP_OF.values())}
    values["westpointmarina"] += 35  # the stock painting
    return values


class Model:
    """The economy module of a loaded career, driven with plain records."""

    def __init__(self):
        self.engine = office({RECORD: ""})
        self.lua = self.engine.lua
        self.order = list(self.lua.eval("Contracts.order").values())
        points = self.lua.eval("function(id) return Contracts.points(Contracts.catalog[id]) end")
        self.points = {i: tuple(points(i)) for i in self.order}
        self.settle = self.lua.eval("Economy.settle")
        self.offers = self.lua.eval("Economy.offers")
        self.purchase = self.lua.eval("Economy.purchase")

    def walk(self, bonuses, finds, spend, find_cash):
        record = self.lua.table_from({})
        visited, rows = set(), []
        earned = spent = 0
        for id in self.order:
            required, bonus = self.points[id]
            bought = []
            if spend:
                while True:
                    offers = self.offers(record)
                    available = [offers[i] for i in range(1, len(offers) + 1) if offers[i].state == "available"]
                    if not available:
                        break
                    cheapest = min(available, key=lambda o: (o.price, o.row))
                    offer = self.purchase(record, cheapest.row, record.shoprev or 0)
                    spent += offer.price
                    bought.append("%s %s" % (offer.tool, offer.property))
            before = record.cash or 0
            if finds and MAP_OF[id] not in visited:
                gain = find_cash.get(MAP_OF[id], 0)
                record.cash = (record.cash or 0) + gain
                earned += gain
            visited.add(MAP_OF[id])
            record["best." + id] = required + (bonus if bonuses else 0)
            receipt = self.settle(record, id)
            earned += receipt.total
            rows.append({"id": id, "before": before, "bought": bought, "fee": receipt.fee + receipt.bonus,
                         "rank": receipt.rank, "after": record.cash or 0})
        return rows, earned, spent, record.cash or 0


def supported_budget(model):
    """Total price of every supported step (capacity) and of every row."""
    rows = model.lua.eval("(function() local t = {} for _, rank in ipairs(gRanks) do local tool = rank.tool and gTools[rank.tool]"
                          " if tool then for _, u in ipairs(tool.upgrades) do t[#t + 1] = { u.id, u.default, u.max, u.step, u.price } end end end return t end)()")
    total = capacity = 0
    for i in range(1, len(rows) + 1):
        prop, default, maximum, step, price = list(rows[i].values())
        steps = -(-(maximum - default) // step)
        total += steps * price
        if prop == "ammo":
            capacity += steps * price
    return total, capacity


def report(mode="proposed", out=print):
    model = Model()
    find_cash = find_values(mode)
    required = sum(p[0] for p in model.points.values())
    perfect = sum(p[0] + p[1] for p in model.points.values())
    total, capacity = supported_budget(model)
    out("Points: %d required, %d perfect. Shop: $%d for every row, $%d for the supported capacity rows." % (
        required, perfect, total, capacity))
    out("Finds (%s): $%d over %d maps. Placed offline: $%d. Verified in game: $0." % (
        mode, sum(find_cash.values()), len(find_cash), sum(find_values("placed").values())))
    results = {}
    for name, bonuses, finds in ROUTES:
        rows, earned, spent, balance = model.walk(bonuses, finds, False, find_cash)
        srows, searned, sspent, sbalance = model.walk(bonuses, finds, True, find_cash)
        assert earned - spent == balance and searned - sspent == sbalance, "cash is not conserved on " + name
        results[name] = (earned, sbalance, sspent, sum(len(r["bought"]) for r in srows))
        checkpoints = "  ".join("before %s $%d" % (r["id"], r["before"]) for r in rows if r["id"] in CHECKPOINTS)
        out("")
        out("%s: earned $%d (no purchases). %s" % (name, earned, checkpoints))
        bought = [(r["id"], r["bought"]) for r in srows if r["bought"]]
        out("  spending early: %d steps for $%d, $%d left. First buys: %s" % (
            results[name][3], sspent, sbalance,
            "; ".join("before %s: %s" % (i, ", ".join(b)) for i, b in bought[:3]) or "none"))
    return results


if __name__ == "__main__":
    mode = "placed" if "--finds" in sys.argv and sys.argv[sys.argv.index("--finds") + 1] == "placed" else "proposed"
    report(mode)
