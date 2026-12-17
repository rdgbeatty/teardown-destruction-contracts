"""Job 18 · Three shifts. Synthetic clearance heights and A230–231 cargo attachments."""
import os
import xml.etree.ElementTree as ET

import career_scene
from harness import MOD, RECORD, briefing_lines, check, job, start
from stock_layout import check_layer, check_scene, entities, overlaps, tagged
from test_kind_deliver import DELIVER_STUBS

LAYER = "rockthreeshifts-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7;"
          "best.islatents=7;best.quilezbypass=8;best.beachbar=8;best.leeoffice=8;best.villapitlane=9;"
          "best.cullhalfhouse=9;best.islaslipway=10;best.frustmarket=10")
# Each stock box must enter its own clearance. Upper container #3580 also
# intersects the high stripe before play, above the base containers at 6.8.
ZONES = {
    "low": (2.6, ([-41.8, 7.1, 6.7], [-35.7, 9.1, 10.5])),
    "high": (2.6, ([-34.7, 8.8, 6.7], [-28.6, 10.8, 10.5])),
    "bank": (0.35, ([-42.43, 5.4, 7.37], [-40.97, 6.4, 8.64])),
    "east": (0.35, ([-27.3, 5.6, 7.7], [-26.1, 6.6, 9.1])),
    "dispatch": (0.35, ([-49.13, 5.4, 17.18], [-47.67, 5.6, 19.22])),
}
PADS = {"fish": [-49.5, 4.2, 14.9], "medium": [-46, 4.2, 14.9]}


def test_layout():
    checks = [("dc_shift_" + key, "dc_shift_" + key + "_floor", limit, None) for key, (limit, _) in ZONES.items()]
    check_layer("rockthreeshifts", LAYER, checks,
                {"Blue square", "Yellow square", "dc_shift_supply unbreakable", "dc_abort unbreakable"})
    found = entities(LAYER)
    squares = [tagged(found, "dc_shift_" + name)[0] for name in ("blue", "yellow")]
    check(squares[0]["upper"][0] < squares[1]["lower"][0] and
          all(abs(s["upper"][axis] - s["lower"][axis] - 3) < 1e-6 for s in squares for axis in (0, 2)),
          "two separate 3 × 3 m squares")
    for key, (limit, box) in ZONES.items():
        zone = tagged(found, "dc_shift_" + key)[0]
        check(overlaps(zone["lower"], zone["upper"], *box) and box[1][1] > limit + 4.2,
              key + " catches stock above the stripe")
        check(all(not overlaps(zone["lower"], zone["upper"], s["lower"], s["upper"], axes=(0, 2)) for s in squares),
              key + " misses both squares")
    check_scene("rockthreeshifts", "rockthreeshifts.xml", LAYER, "rockthreeshifts", {},
                kept=['object="wooden_wall_stand"', 'industrial/container_red.xml'])
    if os.path.isfile(os.path.join(MOD, "maps", "hollowrockisland", "main.xml")):
        spec = career_scene.load_specs()["rockthreeshifts.xml"]
        root = ET.fromstring("\n".join(career_scene.build(spec, write=False)))
        for name, pos, rot in (("fish", "4.9 1.2 -3.7", "0.0 93.0 0.0"), ("medium", "1.7 1.5 8.1", "0.0 0.0 0.0")):
            bodies = root.findall('.//body[@tags="dc_shift_%s"]' % name)
            cores = root.findall('.//vox[@tags="dc_shift_%s_core"]' % name)
            check(len(bodies) == len(cores) == 1 and cores[0] in bodies[0] and bodies[0].get("dynamic") == "true"
                  and bodies[0].get("pos") == pos and bodies[0].get("rot") == rot
                  and cores[0].get("prop") == "false" and not {"pos", "rot"}.intersection(cores[0].attrib),
                  name + " top crate has one body and one matching core with pose applied once")


def setup():
    e = job({RECORD: CAREER}, "rockthreeshifts", LAYER, extra_lua=DELIVER_STUBS)
    for name in PADS:
        e.e.shapeBody[e.handle("dc_shift_" + name + "_core")] = e.handle("dc_shift_" + name, "body")
    for key, (_, box) in ZONES.items():
        e.e.occupied[e.handle("dc_shift_" + key)] = box[1][1]
    start(e)
    e.tick()
    return e


def clear(e):
    for key, (limit, _) in ZONES.items():
        e.e.occupied[e.handle("dc_shift_" + key)] = 4.2 + limit


def move(e, name, position):
    e.e.entities[e.handle("dc_shift_" + name, "body")].pos = e.lua.table_from(position)


def test_required():
    e = setup()
    g = e.lua.globals()
    check(g.shared.jobError is None, "job loads (%s)" % g.shared.jobError)
    check(e.e.ammo["0:wire"] == 6 and e.e.ammo["0:blowtorch"] == 20, "111-point stock kit")
    check(any("20 fuel" in row and "6 wires" in row for row in g.shared.supplies.values()), "shared dock refill")
    lines = briefing_lines(e, "rockthreeshifts")
    check(lines.count("Lower ") == 5 and "Park Fish crate in the blue square" in lines
          and "Park Medium crate in the yellow square" in lines, "all seven briefing rows")
    texts = e.draw()
    check(all(label in texts for label in ("Low awning", "High awning", "Pallet bank", "East stack", "Dispatch",
                                           "Fish crate", "Medium crate", "the blue square", "the yellow square")),
          "world markers identify both top crates, their own pads and each work area")
    check(e.finish() is None, "the loaded dock cannot pass")
    clear(e)
    e.tick(90)
    check(g.shared.awards[1]["pass"], "each stripe accepts equality")
    for key, (limit, _) in ZONES.items():
        handle = e.handle("dc_shift_" + key)
        e.e.occupied[handle] = 4.2 + limit + 0.01
        check(e.finish() is None, key + " independently blocks handoff when reoccupied")
        e.e.occupied[handle] = 4.2 + limit
    result = e.finish()
    check(result and result.points == 10, "neither crate is required")


def test_delivery():
    e = setup()
    clear(e)
    def bonus_passes():
        return e.lua.globals().shared.awards[2]["pass"]

    move(e, "fish", PADS["medium"])
    move(e, "medium", PADS["fish"])
    e.tick(150)
    check(not bonus_passes(), "swapped crates earn nothing")
    move(e, "fish", PADS["fish"])
    e.tick(150)
    check(not bonus_passes(), "one delivery alone earns nothing")
    move(e, "medium", PADS["medium"])
    e.tick(60)
    check(not bonus_passes(), "second crate must settle")
    e.tick(130)
    check(bonus_passes(), "both marked crates earn the bonus together")
    move(e, "fish", [-48.79, 4.2, 14.9])  # right edge at -47.99, 1 cm beyond the square
    result = e.finish()
    check(result and result.points == 10, "the first crate rolling out voids the bonus on submission")
    for name, count in (("fish", 896), ("medium", 782), (None, None)):
        e = setup()
        clear(e)
        for crate, pos in PADS.items():
            move(e, crate, pos)
        if name:
            e.e.voxels[e.handle("dc_shift_" + name + "_core")] = count
        e.tick(130)
        result = e.finish()
        check(result and result.points == (10 if name else 14), "bonus with damaged crate %s" % name)


def run():
    test_layout()
    test_required()
    test_delivery()
