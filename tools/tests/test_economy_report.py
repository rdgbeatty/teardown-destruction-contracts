"""The balance report (tools/economy_report.py) as a regression: route totals,
cash conservation (earned - spent = balance, asserted inside the report) and
the 144 / 204 point budget.

Run: python3 tools/test_career.py economy_report
"""

import os
import sys

from harness import check

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import economy_report  # noqa: E402


def run():
    print("economy report: four routes")
    lines = []
    results = economy_report.report("proposed", out=lines.append)
    check(lines[0].startswith("Points: 144 required, 204 perfect."), "the point budget stays 144 / 204")
    totals = {name: r[0] for name, r in results.items()}
    check(totals == {"required": 8000, "required+finds": 13035, "bonuses": 22500, "everything": 27535},
          "route totals match docs/ECONOMY.md (%s)" % totals)
    check(results["required"][3] > 0 and results["required"][1] >= 0, "the minimum route can buy upgrades")
    placed = economy_report.report("placed", out=lambda line: None)
    check(placed["required+finds"][0] == 8000 + 1035, "the placed finds add $1,035")
