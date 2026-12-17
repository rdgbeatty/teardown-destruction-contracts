"""Job 16 · Keep her dry. Occupancy and the loose hull are harness stand-ins."""
from unittest.mock import patch

import stock_tags
from harness import (Engine, RECORD, briefing_lines, check, footprint_columns, occupy_footprint,
                     set_footprint_share, start)
from stock_layout import check_layer, check_scene, entities, overlaps, tagged

LAYER = "islaslipway-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7;"
          "best.islatents=7;best.quilezbypass=8;best.beachbar=8;best.leeoffice=8;best.villapitlane=9;"
          "best.cullhalfhouse=9")
HULL = "dc_slip_hull"
LOUNGE = "dc_slip_lounge"
# Tag, live limit, starting top, highest passing world Y.
HEIGHTS = [("dc_slip_roof", 2.2, 15.1, 12.7), ("dc_slip_shed", 0.65, 13.7, 11.15),
           ("dc_slip_parts", 0.45, 12.1, 10.65)]


def site(multiplayer=False):
    engine = Engine({RECORD: CAREER}, [LAYER], "islaslipway", multiplayer, (1, 2) if multiplayer else (0,))
    engine.load("career.lua")
    for tag, _, top, _ in HEIGHTS:
        engine.e.occupied[engine.handle(tag)] = top
    occupy_footprint(engine, LOUNGE, top=11.7)
    start(engine)
    engine.tick()
    check(engine.lua.globals().shared.jobError is None, "the workshop loads at 91 points")
    return engine


def sample(engine):
    engine.lua.globals().server.tick(5.1)
    return engine.lua.globals().shared.awards


def clear(engine):
    for tag, _, _, passing in HEIGHTS:
        engine.e.occupied[engine.handle(tag)] = passing
    set_footprint_share(engine, LOUNGE, 0.9, top=11.7)


def test_layout():
    check_scene("islaslipway", "islaslipway.xml", LAYER, "islaslipway", {HULL: 1},
                kept=['object="br_corrugated_01"', 'object="lantern"', 'object="engine_part1"',
                      'object="engine_part4"', 'object="couch with blanket"', 'object="armchair"'])
    # The hull is intentionally inside the roof gauge. Check its clearance separately.
    hull = stock_tags.STOCK[LAYER][0]["box"]
    with patch.dict(stock_tags.STOCK, {LAYER: []}):
        check_layer("islaslipway", LAYER, [(tag, tag + "_floor", limit, None) for tag, limit, _, _ in HEIGHTS],
                    {"dc_abort unbreakable", "dc_slip_supply unbreakable"})
    found = entities(LAYER)
    light = ([-20.5, 10.2, -69.8], [-18.9, 18.3, -69.1])
    for tag, obstacles in [
            ("dc_slip_roof", [([-28.1, 12.84, -74.75], [-27.8, 13.54, -74.45]),
                              ([-29.54, 13.57, -77.7], [-26.26, 14.4, -71.8])]),
            ("dc_slip_shed", [([-19.9, 13.3, -78.4], [-16.4, 13.4, -69.9]),
                              ([-18.67, 10.2, -78.54], [-15.06, 11.7, -73.56])]),
            (LOUNGE, [([-28.96, 10.47, -79.83], [-25.7, 11.83, -77.62]),
                      ([-28.65, 10.5, -81.6], [-27.47, 11.7, -80.45])]),
            ("dc_slip_parts", [([-21.45, 9.91, -71.15], [-18.99, 11.47, -68.64]),
                               ([-19.76, 10.2, -69.21], [-17.98, 12.1, -67.67])])]:
        zone = tagged(found, tag)[0]
        bounds = zone["lower"], zone["upper"]
        check(all(overlaps(*bounds, *box) for box in obstacles), tag + " reaches both stock landmarks")
        check(not overlaps(*bounds, *light), tag + " excludes the tall light")
        check(overlaps(*bounds, *hull) == (tag == "dc_slip_roof"), tag + " respects the hull pocket")
    stripe = tagged(found, "dc_slip_roof_floor")[0]["pos"][1] + 2.2
    check(abs(stripe - hull[1][1] - 0.3) < 1e-6, "the roof stripe leaves 30 cm above the starting hull")
    for tag in ("dc_spawn", "dc_abort", "dc_slip_supply"):
        for entity in tagged(found, tag):
            x, y, z = entity["pos"]
            check(-24.9 < x < -23 and -77.4 < z < -74 and 10.5 <= y <= 10.6, tag + " lies on deck #1110")


def test_work():
    engine = site()
    lines = briefing_lines(engine, "islaslipway")
    for label in ("Lower Boat roof to 2.2 m", "Lower Engine shed to 0.65 m", "Clear 90% of Lounge above 0.3 m",
                  "Lower Parts yard to 0.45 m", "Keep the Blue hull intact"):
        check(label in lines, "briefing shows " + label)
    cols = footprint_columns(engine, LOUNGE)
    check(len(cols) == 128, "the lounge has 8 by 16 columns")
    awards = sample(engine)
    check(all(not c["pass"] for c in awards[1].conditions.values()) and awards[2]["pass"],
          "all work outstanding and hull intact at dispatch")
    clear(engine)
    check(sample(engine)[1]["pass"], "three exact height limits and 116 cleared columns pass")
    engine.e.occupied[cols[115]] = 11.7
    check(engine.finish() is None, "115 cleared columns block handoff")
    for tag, _, _, passing in HEIGHTS:
        clear(engine)
        engine.e.occupied[engine.handle(tag)] = passing + 0.01
        check(engine.finish() is None, tag + " one centimetre over blocks handoff")
    clear(engine)
    engine.e.occupied[engine.handle("dc_slip_roof")] = 12.4
    check(sample(engine)[1]["pass"], "the undisturbed hull fits under the stripe")
    engine.e.occupied[engine.handle("dc_slip_parts")] = 11.47
    check(engine.finish() is None, "returning a part to the yard blocks handoff again")
    clear(engine)
    result = engine.finish()
    check(result and result.points == 14 and "best.islaslipway=14" in engine.reg(RECORD), "dry berth pays 10 + 4")


def test_hull_and_kit():
    for moved in (True, False):
        engine = site()
        clear(engine)
        hull = engine.handle(HULL)
        if moved:
            engine.e.entities[hull].pos = engine.lua.table_from([-27.65, 12.4, -74.93])
        else:
            engine.e.voxels[hull] = 2722  # below 95% of 2866
        result = engine.finish()
        check(result and result.points == 10, "moving or breaking the hull loses only the bonus")
    crew = site(multiplayer=True)
    crew.e.aim[2] = crew.handle("dc_slip_supply")
    crew.press(2, "interact")
    crew.tick()
    for tool, total in (("wire", 12), ("blowtorch", 40)):
        check(sum(crew.e.ammo[f"{player}:{tool}"] for player in (1, 2)) == total, "shared refill for " + tool)


def run():
    test_layout()
    test_work()
    test_hull_and_kit()
