"""Job 9 · fruststage (Load out the band, Frustrum club): offline tests.

Run: python3 tools/test_career.py fruststage

Mocked: occupancy of the rig, front-row and deck volumes, and the stand-ins for
the stock shapes the scene spec tags (the pool table seal, the amp cargo body and
its core). The stand-ins are added here rather than in tools/stock_tags.py so
this job touches only its own files; move them there when integrating (the shared
seal layout check then sees the pool table too). Voxel counts are synthetic.
Nothing here models the rig's collapse, the light bar's contact with slab #2450,
footing on the club floor or the amp's real extents (A140 to A147,
docs/assumptions/job-fruststage.md).

The deliver kind's unverified engine calls are stubbed with DELIVER_STUBS (A50
to A52), as in test_beachbar.py; GetShapeBody for the amp core is the A140 stub.
"""

import math
import os
import xml.etree.ElementTree as ET

import footprint_grid
import harness
from harness import (Engine, MOD, RECORD, briefing_lines, check, footprint_columns, occupy_footprint,
                     set_footprint_share, start)
from stock_layout import check_layer, check_scene, entities, inside, overlaps, tagged
from test_kind_deliver import DELIVER_STUBS

LAYER = "fruststage-site.xml"
# Job 9 opens after rockfishline on the required route: 35 points.
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6")

FLOOR = 5.8
RIG_LIMIT, FRONT_LIMIT, DECK_SHARE = 2.7, 0.35, 0.85
COLUMNS = 22 * 15

# World boxes from docs/maps/frustrum.md#fruststage (maptools bounds).
RIG_PROPS = ([-15.1, 6.4, 0.84], [-9.9, 10.3, 3.2])          # uprights, crossbar, three lights
LIGHT_BAR = ([-16.0, 10.0, 1.1], [-9.7, 10.4, 1.6])          # #2557, reaches the side wall's x
FRONT_ROW = ([-16.31, 5.8, -0.13], [-13.35, 6.9, 1.87])      # #2512..#2516
DECK = ([-15.3, 6.3, 2.6], [-9.7, 6.4, 6.4])                 # #2540
SIDE_WALL = ([-9.8, 6.3, 2.6], [-9.7, 10.4, 6.4])            # #2541, kept
BACKCLOTH = ([-15.3, 6.3, 6.3], [-9.8, 10.4, 6.4])           # backdrop compound, kept
POOL_TABLE = ([-15.5, 5.8, -3.2], [-11.0, 6.8, -1.2])        # #2472, seal
AMP = ([-15.11, 6.4, 5.32], [-14.15, 7.5, 6.0])              # #2555, cargo

# Stage group (-12.2 5.8 4.8) + amp (-2.48029 0.60001 0.85746), turned -5.4 degrees.
AMP_POS = [-14.68029, 6.40001, 5.65746]
AMP_ROT = [0, math.sin(math.radians(-2.7)), 0, math.cos(math.radians(-2.7))]
AMP_VOXELS, POOL_VOXELS = 398, 2961  # stock model counts from map_vox
STAND_INS = [
    {"kind": "body", "tags": {"dc_stage_amp": ""}, "pos": AMP_POS, "rot": AMP_ROT},
    {"kind": "voxbox", "tags": {"dc_stage_amp_core": ""}, "pos": AMP_POS, "voxels": AMP_VOXELS},
    {"kind": "voxbox", "tags": {"dc_stage_pool": ""}, "pos": [-13.3, FLOOR, -2.2], "voxels": POOL_VOXELS},
]
PAD_CENTRE = [-16.9, FLOOR, -2.2]


def shared(engine):
    return engine.lua.globals().shared


def sample(engine):
    engine.lua.globals().server.tick(5.1)
    return shared(engine).awards


def site(registry=None, multiplayer=False, players=(0,)):
    """Dispatch state: the rig stands to the slab, the front row to chair height,
    every deck column is occupied, the amp stands on the stage."""
    engine = Engine({RECORD: CAREER} if registry is None else registry, [LAYER], "fruststage",
                    multiplayer, players, extra_lua=DELIVER_STUBS)
    count = len(list(engine.e.entities.keys()))
    for offset, entity in enumerate(STAND_INS, start=1):
        engine.e.entities[count + offset] = engine.to_lua(entity)
    engine.load("career.lua")
    engine.e.shapeBody[engine.handle("dc_stage_amp_core")] = engine.handle("dc_stage_amp", "body")  # A140
    engine.e.occupied[engine.handle("dc_stage_rig")] = 10.3
    engine.e.occupied[engine.handle("dc_stage_front")] = 6.9
    occupy_footprint(engine, "dc_stage_deck")
    start(engine)
    return engine


def finish_required(engine):
    """Rig and front row exactly at their limits, 85% of the deck clear."""
    engine.e.occupied[engine.handle("dc_stage_rig")] = FLOOR + RIG_LIMIT
    engine.e.occupied[engine.handle("dc_stage_front")] = FLOOR + FRONT_LIMIT
    set_footprint_share(engine, "dc_stage_deck", DECK_SHARE)


def move_amp(engine, pos, upright=True):
    body = engine.handle("dc_stage_amp", "body")
    engine.e.entities[body].pos = engine.lua.table_from(pos)
    if upright:
        engine.e.entities[body].rot = engine.lua.table_from([0, 0, 0, 1])
    return body


def test_layout():
    print("fruststage: job layer and scene")
    check_layer("fruststage", LAYER, [
        ("dc_stage_rig", "dc_stage_rig_floor", RIG_LIMIT, RIG_PROPS),
        ("dc_stage_front", "dc_stage_front_floor", FRONT_LIMIT, FRONT_ROW),
    ], {"Rig gauge", "Amp square", "dc_stage_supply unbreakable", "dc_abort unbreakable"})
    found = entities(LAYER)

    def one(tag):
        return tagged(found, tag)[0]

    rig, front, deck, pad = (one("dc_stage_" + t) for t in ("rig", "front", "deck", "pad"))
    check(abs(rig["upper"][1] - 10.32) < 1e-6 and rig["upper"][1] < 10.4,
          "the rig gauge reaches the light bar but stops under slab #2450")
    check(inside([LIGHT_BAR[0][0], 10.0, LIGHT_BAR[0][2]], [-9.85, 10.32, LIGHT_BAR[1][2]], rig["lower"], rig["upper"]),
          "the rig volume holds the light bar west of the side wall")
    check(abs(one("dc_stage_rig_floor")["pos"][1] - FLOOR) < 1e-6, "the rig gauge is measured from the club floor")
    ground = one("dc_stage_deck_floor")["pos"]
    check(abs(ground[1] - FLOOR) < 1e-6 and inside(ground, ground, deck["lower"], deck["upper"], (0, 2)),
          "the deck ground marker is on the club floor inside the stage")
    check(abs(deck["upper"][1] - 8.45) < 1e-6 and 0 < deck["lower"][1] - FLOOR <= 0.1 + 1e-6,
          "the stage survey runs from just above the floor to the 8.45 m cap")
    check(inside(AMP[0], AMP[1], deck["lower"], deck["upper"], (0, 2)), "the amp starts inside the stage")

    new, old = footprint_grid.render("fruststage", LAYER)
    columns = tagged(found, "dc_stage_deck_column")
    check(new == old and len(columns) == COLUMNS, "%d generated deck columns are up to date (%d)" % (COLUMNS, len(columns)))
    check(all(abs(c["lower"][1] - (FLOOR + 0.3)) < 1e-6 for c in columns), "deck columns start 0.3 m above the floor")
    check(min(c["lower"][0] for c in columns) <= DECK[0][0] and max(c["upper"][0] for c in columns) >= -10.0
          and min(c["lower"][2] for c in columns) <= DECK[0][2] and max(c["upper"][2] for c in columns) >= 6.2,
          "the deck grid covers the planks from x -15.3 to the last frame and z 2.6 to 6.25")
    for box, name in ((SIDE_WALL, "side wall #2541"), (BACKCLOTH, "backcloth")):
        check(not any(overlaps(c["lower"], c["upper"], box[0], box[1]) for c in columns),
              "no deck column touches the kept %s" % name)
        check(not overlaps(box[0], box[1], rig["lower"], rig["upper"]), "the rig volume misses the kept %s" % name)

    volumes = [e for e in found if e["kind"] == "trigger" and "dc_stage_pad" not in e["tags"]]
    check(not any(overlaps(POOL_TABLE[0], POOL_TABLE[1], v["lower"], v["upper"]) for v in volumes + [pad]),
          "the pool table seal is outside every work volume and the square")
    check(not any(overlaps(pad["lower"], pad["upper"], v["lower"], v["upper"], axes=(0, 2)) for v in volumes),
          "the amp square is clear of the rig, the stage and the front row")
    check(abs(pad["upper"][0] - pad["lower"][0] - 2) < 1e-6 and abs(pad["upper"][2] - pad["lower"][2] - 2) < 1e-6
          and pad["lower"][1] < FLOOR < pad["upper"][1] - 1.1,
          "the square is 2 x 2 m from below the floor to above a standing amp")
    check(pad["upper"][0] < POOL_TABLE[0][0] and pad["lower"][2] >= POOL_TABLE[0][2] - 1e-6
          and pad["upper"][2] <= POOL_TABLE[1][2] + 1e-6, "the square sits beside the pool table, west of it")
    cabinet = one("dc_stage_supply")["pos"]
    check(not any(inside(cabinet, cabinet, v["lower"], v["upper"], (0, 2)) for v in volumes + [pad])
          and cabinet[0] < LIGHT_BAR[0][0] - 2, "the club cabinet stands outside the volumes and the rig's fall line")
    check(all(s["pos"][0] < LIGHT_BAR[0][0] - 2 for s in tagged(found, "dc_spawn")),
          "the arrival is more than 2 m west of the rig's fall line")

    check_scene("fruststage", "fruststage.xml", LAYER, "fruststage", {"dc_stage_pool": 1},
                kept=['object="pooltable"', 'object="light"', 'object="guitar"', 'object="mic"'])
    import career_scene
    spec = career_scene.load_specs()["fruststage.xml"]
    check(sum("cargo" in e for e in spec["edits"]) == 1, "the scene makes exactly one cargo body")
    path = os.path.join(MOD, "maps", "frustrum", "main.xml")
    if os.path.isfile(path):
        original = [v for v in ET.parse(path).iter("vox")
                    if v.get("object") == "amp" and v.get("file", "").endswith("stage_and_instruments.vox")]
        generated = ET.fromstring("\n".join(career_scene.build(spec, write=False)))
        bodies = generated.findall('.//body[@tags="dc_stage_amp"]')
        cores = generated.findall('.//vox[@tags="dc_stage_amp_core"]')
        check(len(original) == 1 and len(bodies) == len(cores) == 1 and cores[0] in list(bodies[0])
              and bodies[0].get("dynamic") == "true" and cores[0].get("prop") == "false",
              "the stage amp alone has one dynamic body and one core")
        check(len(original) == 1 and all(bodies[0].get(a) == original[0].get(a) and cores[0].get(a) is None
                                         for a in ("pos", "rot")) and len(cores[0]) == 0,
              "the amp body keeps the stock pose and the core sits at its local origin")
        others = [v for v in generated.iter("vox") if v.get("object") == "amp" and "guitar.vox" in v.get("file", "")]
        check(len(others) == 1 and others[0].get("prop") == "true" and not others[0].get("tags"),
              "the guitar.vox amp elsewhere on the map is left alone")
        lines = career_scene.build(spec, write=False)
        check(not any('file="main.lua"' in line or 'file="sandbox.lua"' in line or "alarmlight.lua" in line
                      for line in lines), "the built scene drops main.lua, sandbox.lua and the alarm lights")
        check(sum("tross.vox" in line for line in lines) >= 4, "the built scene keeps the light bar and goalpost")


def test_briefing_and_load():
    print("fruststage: briefing, load, kit")
    engine = site()
    check(shared(engine).jobError is None, "job 9 loads at 35 points (%s)" % shared(engine).jobError)
    lines = briefing_lines(engine, "fruststage")
    for text in ("Lower Lighting rig to 2.7 m", "Clear 85% of Stage deck above 0.25 m", "Lower Front row to 0.35 m",
                 "Park Band amp in the yellow square", "Keep the Pool table intact"):
        check(text in lines, "the briefing says %r" % text)
    contract = engine.lua.eval("_T.contracts.fruststage")
    check(sum(a.points for a in contract.awards.values() if a.required) == 7 and
          sum(a.points for a in contract.awards.values() if not a.required) == 3, "awards keep the 7 + 3 budget")
    check(len(footprint_columns(engine, "dc_stage_deck")) == COLUMNS, "the deck grid is loaded")
    engine.tick()
    tools = engine.e.tools
    check(all(tools["0:" + t] is True for t in ("sledge", "blowtorch", "shotgun", "plank", "pipebomb", "gun"))
          and tools["0:bomb"] is not True, "35 points give the earned kit through the gun, not bombs")
    check(engine.e.ammo["0:blowtorch"] == 20 and engine.e.ammo["0:shotgun"] == 12, "stock 20 fuel and 12 shells")
    supplies = list(shared(engine).supplies.values())
    check(any(s.startswith("Club cabinet:") and "10 fuel" in s and "6 shells" in s for s in supplies),
          "the HUD lists the club cabinet (%s)" % supplies)
    awards = sample(engine)
    check(not awards[1]["pass"], "dispatch: the rig, deck and front row are outstanding")
    check(not awards[2]["pass"] and awards[2].conditions[2]["pass"],
          "dispatch: the amp is on the stage, the pool table intact (%s)" % awards[2].conditions[1].text)
    check(engine.finish() is None, "the standing stage blocks handoff")


def test_required_blocks_handoff():
    print("fruststage: each required row blocks on its own")
    engine = site()
    rig, front = engine.handle("dc_stage_rig"), engine.handle("dc_stage_front")
    for handle, top, name in ((rig, FLOOR + RIG_LIMIT + 0.01, "a light hanging 1 cm above the 8.5 m line"),
                              (rig, 8.6, "a light dangling at 8.6 m"),
                              (front, FLOOR + FRONT_LIMIT + 0.01, "a chair 1 cm above the front-row limit")):
        finish_required(engine)
        engine.e.occupied[handle] = top
        check(engine.finish() is None, name + " blocks handoff")
    finish_required(engine)
    needed = math.ceil(DECK_SHARE * COLUMNS)
    set_footprint_share(engine, "dc_stage_deck", (needed - 1) / COLUMNS)
    check(engine.finish() is None, "one deck column short of 85%% (%d of %d) blocks handoff" % (needed - 1, COLUMNS))

    finish_required(engine)
    check(sample(engine)[1]["pass"], "the required bundle passes at the exact limits")
    columns = footprint_columns(engine, "dc_stage_deck")
    engine.e.occupied[columns[0]] = 7.0
    check(not sample(engine)[1]["pass"] and engine.finish() is None,
          "a board dropped back on a cleared deck column blocks again")
    engine.e.occupied[columns[0]] = None
    engine.e.occupied[front] = 6.6
    check(not sample(engine)[1]["pass"] and engine.finish() is None, "the goalpost landing on the front row blocks again")
    check(shared(engine).requiredLost is False, "a re-blocked area is not a permanent loss")


def measure(engine):
    """A fresh sample after one frame tick (sample() would add 5.1 s of dwell)."""
    engine.lua.globals().server.sampleElapsed = 5
    engine.tick()
    return shared(engine).awards


def test_bonus():
    print("fruststage: encore bonus")
    # The dwell is two seconds at rest inside the square.
    engine = site()
    finish_required(engine)
    move_amp(engine, PAD_CENTRE)
    engine.tick(60)
    awards = measure(engine)
    check(not awards[2].conditions[1]["pass"], "one second in the square is too short (%s)" % awards[2].conditions[1].text)
    engine.tick(70)
    awards = measure(engine)
    check(awards[2].conditions[1]["pass"] and awards[2]["pass"],
          "the amp settled in the square and the intact pool table pay the encore")
    result = engine.finish()
    check(result is not None and result.points == 10 and result.gained == 10, "a full first finish pays 10")
    check("best.fruststage=10" in engine.reg(RECORD), "the best is saved for job 9")

    # Lying on its side still parks: there is no tilt rule, only the marks.
    engine = site()
    finish_required(engine)
    # Turned 90 degrees about Z: local -x (0.4 m) becomes the bottom, so the body sits
    # 0.4 m above the floor; the local y marks now run along -x from -16.45 to -17.45.
    body = move_amp(engine, [-16.4, FLOOR + 0.4, PAD_CENTRE[2]], upright=False)
    engine.e.entities[body].rot = engine.lua.table_from([0, 0, math.sin(math.radians(45)), math.cos(math.radians(45))])
    engine.tick(130)
    check(measure(engine)[2].conditions[1]["pass"], "an amp on its side inside the square counts")

    # A corner 1 cm outside the square costs only the bonus.
    engine = site()
    finish_required(engine)
    move_amp(engine, [PAD_CENTRE[0] + 0.56, FLOOR, PAD_CENTRE[2]])  # +x mark at -15.89
    engine.tick(130)
    result = engine.finish()
    check(result is not None and result.points == 7, "an amp corner 1 cm past the square pays only the required 7")

    # The core must keep 95% of its voxels.
    for voxels, expected in ((378, 7), (379, 10)):  # 95% of 398
        engine = site()
        finish_required(engine)
        move_amp(engine, PAD_CENTRE)
        engine.e.voxels[engine.handle("dc_stage_amp_core")] = voxels
        engine.tick(130)
        result = engine.finish()
        check(result is not None and result.points == expected,
              "%d of %d amp voxels pays %d" % (voxels, AMP_VOXELS, expected))

    # A snapped or lost amp loses only the bonus.
    engine = site()
    finish_required(engine)
    engine.e.entities[engine.handle("dc_stage_amp", "body")].deleted = True
    awards = sample(engine)
    check(not awards[2]["pass"] and awards[2].conditions[1].text == "Lost" and shared(engine).requiredLost is False,
          "a destroyed amp shows Lost and the required work still counts")
    result = engine.finish()
    check(result is not None and result.points == 7, "a required-only finish pays 7")

    # The pool table: an intact table shoved 0.3 m, then a broken one.
    engine = site()
    finish_required(engine)
    move_amp(engine, PAD_CENTRE)
    engine.tick(130)
    pool = engine.handle("dc_stage_pool")
    engine.e.entities[pool].pos = engine.lua.table_from([-13.0, FLOOR, -2.2])
    awards = sample(engine)
    check(not awards[2]["pass"] and awards[1]["pass"] and shared(engine).requiredLost is False,
          "an intact pool table shoved 0.3 m loses only the bonus")
    engine.e.entities[pool].pos = engine.lua.table_from([-13.3, FLOOR, -2.2])
    engine.e.voxels[pool] = int(POOL_VOXELS * 0.5)
    awards = sample(engine)
    check(not awards[2]["pass"] and awards[1]["pass"] and shared(engine).requiredLost is False,
          "a smashed pool table loses only the bonus")
    result = engine.finish()
    check(result is not None and result.points == 7 and result.gained == 7, "the required-only finish pays 7")
    check("best.fruststage=7" in engine.reg(RECORD), "the required best is saved")

    replay = site(dict(engine.e.reg.items()))
    finish_required(replay)
    move_amp(replay, PAD_CENTRE)
    replay.tick(130)
    result = replay.finish()
    check(result is not None and result.points == 10 and result.gained == 3, "a full replay pays only the 3 gained")


def test_coop_stock():
    print("fruststage: co-op cabinet")
    engine = site(multiplayer=True, players=(1, 2))
    engine.tick()
    check(shared(engine).jobError is None, "job 9 loads in co-op")

    def stock(tool):
        return (engine.e.ammo["1:" + tool] or 0) + (engine.e.ammo["2:" + tool] or 0)

    fuel, shells = stock("blowtorch"), stock("shotgun")
    check(fuel == 20 and shells == 12, "the crew shares one stock of 20 fuel and 12 shells (%s, %s)" % (fuel, shells))
    engine.e.aim[2] = engine.handle("dc_stage_supply")
    engine.press(2, "interact")
    engine.tick()
    check(stock("blowtorch") - fuel == 10 and stock("shotgun") - shells == 6,
          "the cabinet adds 10 fuel and 6 shells once for the crew")


def run():
    test_layout()
    test_briefing_and_load()
    test_required_blocks_handoff()
    test_bonus()
    test_coop_stock()
