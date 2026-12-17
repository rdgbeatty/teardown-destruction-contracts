"""Warehouse dispatch and live handoff. Occupancy, fire and cargo physics are stand-ins."""
import os
import xml.etree.ElementTree as ET

import career_scene
import run_ingame
from harness import Engine, MOD, RECORD, check, footprint_columns, occupy_footprint, set_footprint_share, start
from stock_layout import check_layer, check_scene
from test_kind_deliver import DELIVER_STUBS
from test_leeoffice import FIRE_STUB

JOB = "quilezsignoff"
LAYER = JOB + "-site.xml"
HEIGHTS = {"office": .6, "high": 3, "side": .4}
ROWS = {"dc_night_low": (.85, 805), "dc_night_in": (.9, 819)}


def site():
    career = run_ingame.fixture_record([JOB])
    engine = Engine({RECORD: career}, [LAYER], JOB, extra_lua=DELIVER_STUBS + "\n" + FIRE_STUB)
    engine.load("career.lua")
    # A250. The loose prop becomes a dynamic body whose only shape is the core.
    engine.e.shapeBody[engine.handle("dc_night_core")] = engine.handle("dc_night_box", "body")
    for area, limit in HEIGHTS.items():
        engine.e.occupied[engine.handle("dc_night_" + area)] = 9.8 + limit + .5
    for tag in ROWS:
        occupy_footprint(engine, tag)
    start(engine)
    check(engine.lua.globals().shared.jobError is None, "warehouse loads at the 132-point minimum")
    check(engine.finish() is None, "occupied warehouse refuses handoff")
    for area, limit in HEIGHTS.items():
        engine.e.occupied[engine.handle("dc_night_" + area)] = 9.8 + limit
    for tag, (share, _) in ROWS.items():
        set_footprint_share(engine, tag, share)
    return engine


def park(engine):
    body = engine.handle("dc_night_box", "body")
    engine.e.entities[body].pos = engine.lua.table_from([-41.8, 9.8, -22.3])
    engine.tick(130)
    return body


def run():
    check_scene(JOB, JOB + ".xml", LAYER, JOB, {})
    check_layer(JOB, LAYER, [("dc_night_" + name, "dc_night_" + name + "_floor", limit, None)
                             for name, limit in HEIGHTS.items()],
                {"The night shift", "dc_night_supply unbreakable", "dc_abort unbreakable"})
    if os.path.isfile(os.path.join(MOD, "maps", "quilezsecurity", "main.xml")):
        lines = career_scene.build(career_scene.load_specs()[JOB + ".xml"], write=False)
        root = ET.fromstring("\n".join(lines))
        box = root.findall('.//body[@tags="dc_night_box"]')
        pallet = root.find('.//group[@name="Minicontainer on pallet"][@rot="0.0 82.0 0.0"]/body[@tags="dc_night_box"]')
        check(len(box) == 1 and box[0] is pallet and pallet.find('vox[@tags="dc_night_core"]').get("object") == "Container",
              "only the receiving pallet's container becomes cargo")
    engine = site()
    for name, limit in HEIGHTS.items():
        h = engine.handle("dc_night_" + name)
        engine.e.occupied[h] = 9.8 + limit + .01
        check(engine.finish() is None, name + " independently blocks handoff")
        engine.e.occupied[h] = 9.8 + limit
    for tag, (share, count) in ROWS.items():
        check(len(footprint_columns(engine, tag)) == count, tag + " has a separate baseline")
        set_footprint_share(engine, tag, share - .01)
        check(engine.finish() is None, tag + " rejects a late spill")
        set_footprint_share(engine, tag, share)
    engine.e.fire = engine.lua.table_from([-50, 11, -35])
    check(engine.finish() is None, "late office fire blocks completion")
    engine.e.fire = None
    body = park(engine)
    engine.e.velocity[body] = engine.lua.table_from([1, 0, 0])
    result = engine.finish()
    check(result is not None and result.points == 12, "moving consignment loses only the premium")
    engine = site()
    park(engine)
    engine.e.voxels[engine.handle("dc_night_core")] = 852  # 95% of 897 requires 853
    result = engine.finish()
    check(result is not None and result.points == 12, "damaged container still allows handoff")
    engine = site()
    park(engine)
    result = engine.finish()
    check(result is not None and result.points == 18 and "best.quilezsignoff=18" in engine.reg(RECORD),
          "intact consignment pays the final six and saves the full score")
