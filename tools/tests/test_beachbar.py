"""Last orders. Mock occupancy and the A170 sign attachment, never release physics."""
import math
import os
import xml.etree.ElementTree as ET

import career_scene
import footprint_grid
from harness import MOD, RECORD, briefing_lines, check, footprint_columns, job, start
from stock_layout import check_layer, check_scene, entities, overlaps, tagged
from test_kind_deliver import DELIVER_STUBS

LAYER = "beachbar-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;"
          "best.fruststage=7;best.islatents=7;best.quilezbypass=8")


def test_layout():
    check_layer("beachbar", LAYER, [("dc_bar_roof", "dc_bar_roof_floor", 3, None)],
                {"Sign pad", "dc_abort unbreakable", "dc_bar_supply unbreakable"})
    new, old = footprint_grid.render("beachbar", LAYER)
    found = entities(LAYER)
    columns = tagged(found, "dc_bar_counter_column")
    check(new == old and len(columns) == 499, "499 generated columns match the notched counter")
    check(all(c["upper"][0] <= -52.5 or c["upper"][2] <= 45.2001 for c in columns),
          "no counter column cuts into the high bank")
    roof = tagged(found, "dc_bar_roof")[0]
    check(roof["upper"][2] < 46.7 and roof["upper"][1] > 10.5, "crown spans roof height but misses palms 86 and 87")
    apron = sorted(tagged(found, "dc_bar_apron"), key=lambda e: e["lower"][2])
    check(len(apron) == 3 and all(abs(c["lower"][2] - (37.6 + i * 1.2)) < 1e-6
          and abs(c["upper"][2] - (38.8 + i * 1.2)) < 1e-6 and abs(c["upper"][1] - 7.8) < 1e-6
          and abs(c["upper"][0] - c["lower"][0] - 5.5) < 1e-6 for i, c in enumerate(apron)),
          "the 5.5 m apron has no gaps from Z 37.6 to 41.2")
    pad = tagged(found, "dc_bar_pad")[0]
    check(all(not overlaps(c["lower"], c["upper"], pad["lower"], pad["upper"], axes=(0, 2))
              for c in apron + columns + [roof]), "the sign pad is clear of every demolition area")
    check_scene("beachbar", "beachbar.xml", LAYER, "beachbar", {},
                kept=['object="tikitbar"', 'object="scurvy_tom_tiny"', 'object="scurvy_tom"'])
    path = os.path.join(MOD, "maps", "muratoribeach", "main.xml")
    if os.path.isfile(path):
        original = ET.parse(path).find('.//vox[@object="scurvy_tom_small"]')
        generated = ET.fromstring("\n".join(career_scene.build(career_scene.load_specs()["beachbar.xml"], write=False)))
        bodies = generated.findall('.//body[@tags="dc_bar_sign"]')
        cores = generated.findall('.//vox[@tags="dc_bar_core"]')
        check(len(bodies) == len(cores) == 1 and cores[0] in bodies[0] and bodies[0].get("dynamic") == "true"
              and cores[0].get("object") == original.get("object") and cores[0].get("prop") == "false",
              "the small sign alone has one dynamic body and one core")
        check(all(bodies[0].get(a) == original.get(a) and cores[0].get(a) is None for a in ("pos", "rot"))
              and len(cores[0]) == 2 and [j.attrib for j in cores[0]] == [j.attrib for j in original],
              "the sign keeps its local transform and both stock joints")


def setup():
    e = job({RECORD: CAREER}, "beachbar", LAYER, extra_lua=DELIVER_STUBS)
    body = e.handle("dc_bar_sign", "body")
    e.e.shapeBody[e.handle("dc_bar_core")] = body  # A170
    e.e.occupied[e.handle("dc_bar_roof")] = 10.5
    # Synthetic occupied subset, never an estimate of the in-engine baseline.
    baseline = footprint_columns(e, "dc_bar_counter")[::2]
    for h in baseline:
        e.e.occupied[h] = 6
    e.e.occupied[e.handles("dc_bar_apron")[0]] = 6
    start(e)
    e.tick()
    return e, baseline, body


def test_contract():
    e, baseline, body = setup()
    g = e.lua.globals()
    check(g.shared.jobError is None, "beachbar loads (%s)" % g.shared.jobError)
    lines = briefing_lines(e, "beachbar")
    check(lines == "Lower Roof crown to 3.0 m|Clear 90% of Bar and fittings above 0.45 m|"
          "Open Customer apron 5.5 × 3.0 m|Park Hanging sign in the yellow pad", "briefing: " + lines)
    check(e.e.ammo["0:bomb"] == 6 and e.e.ammo["0:blowtorch"] == 20, "stock tools at 57 points")
    check(any("15 fuel" in row and "3 bombs" in row for row in g.shared.supplies.values()), "shared refills")
    check(e.finish() is None, "the intact bar blocks handoff")
    roof = e.handle("dc_bar_roof")
    e.e.occupied[roof] = 7.8
    check(e.finish() is None, "a roof-only shortcut fails")
    apron = e.handles("dc_bar_apron")
    e.e.occupied[apron[0]] = None
    needed = math.ceil(len(baseline) * .9)
    for h in baseline[:needed - 1]:
        e.e.occupied[h] = None
    check(e.finish() is None, "one bar column short of 90% fails")
    e.e.occupied[baseline[needed - 1]] = None
    e.tick(100)
    check(g.shared.awards[1]["pass"], "90% and the exact roof limit pass")
    for h, top in [(roof, 7.81), (baseline[0], 6)] + [(h, 6) for h in apron]:
        previous = e.e.occupied[h]
        e.e.occupied[h] = top
        check(e.finish() is None, "fresh obstruction in trigger %s blocks submission" % h)
        e.e.occupied[h] = previous
    e.e.entities[body].pos = e.lua.table_from([-46, 4.8, 39.9])
    e.tick(60)
    check(not g.shared.awards[2]["pass"], "one second in the pad is too short")
    e.tick(130)
    check(g.shared.awards[2]["pass"], "the recovered sign settles")
    e.e.entities[body].pos = e.lua.table_from([-45.29, 4.8, 39.9])
    result = e.finish()
    check(result and result.points == 8, "a sign corner 1 cm outside costs only the bonus")
    for voxels, expected in ((328, 8), (329, 11)):
        e, baseline, body = setup()
        for h in baseline + e.handles("dc_bar_apron") + [e.handle("dc_bar_roof")]:
            e.e.occupied[h] = None
        e.e.entities[body].pos = e.lua.table_from([-46, 4.8, 39.9])
        e.e.voxels[e.handle("dc_bar_core")] = voxels
        e.tick(130)
        result = e.finish()
        check(result and result.points == expected, "%d of 346 sign voxels pays %d" % (voxels, expected))


def run():
    test_layout()
    test_contract()
