"""Job 7 · marinaboatdoor · A boat needs daylight (scripts/missions/marinaboatdoor.lua,
marinaboatdoor-site.xml).

The job targets the stock Boathouse at West Point Marina: its red frontage, its
jointed hanging frame, the props on its walkways and repair bay, and the stock
small motorboat on its slipway, which tools/scenes/marinaboatdoor.py inlines and
tags (A120). The boat's body and hull are stand-ins (tools/stock_tags.py). The
deliver kind's unverified engine calls are stubbed with DELIVER_STUBS (A50 to A52).

Run: python3 tools/test_career.py marinaboatdoor
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import (Engine, RECORD, briefing_lines, check, occupy_footprint,  # noqa: E402
                     set_footprint_share, start)
from stock_layout import check_layer, check_scene, entities, inside, overlaps, tagged  # noqa: E402
from test_kind_deliver import DELIVER_STUBS  # noqa: E402

LAYER = "marinaboatdoor-site.xml"
# Jobs 1 to 6 finished on required work only: 2 + 3 + 4 + 4 + 5 + 5 = 23 points.
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;best.mallaisle=5;"
          "best.cullbus=5;mail.marinaclearance=1;mail.beachshade=1;mail.leeboatslot=1;mail.villaglass=1;"
          "mail.mallaisle=1;mail.cullbus=1")

# Survey of the stock site (marinaboatdoor-site.xml header; A121 to A123).
WATER = 1.9
WALKWAY = 3.8
SLIPWAY_X = (44.0, 50.6)
WALLS = ([42.2, 3.8, 35.2], [52.2, 6.8, 48.3])
WALL_THICKNESS = 0.3
FRONTAGE_HOLE = ([43.8, 3.8, 35.2], [50.6, 5.2, 35.8])
TRIM_Y = 6.7
FRAME = ([45.3, 7.4, 35.5], [49.0, 7.8, 48.1])
CROSSPIECES = [([45.6, 7.4, 39.6], [48.7, 7.8, 39.9]), ([45.6, 7.4, 43.8], [48.7, 7.8, 44.1])]
ROCKS_WEST = ([35.3, -0.6, 34.22], [43.0, 4.2, 44.19])
BOAT = ([46.0, 0.85, 37.07], [48.3, 4.14, 42.5])
BAY_PROPS = [([49.86, 3.8, 45.08], [51.67, 4.8, 47.46]),   # engine block
             ([49.45, 3.62, 46.49], [50.7, 4.67, 47.71]),  # propeller
             ([42.71, 3.8, 46.63], [43.62, 5.6, 48.03])]   # folding ladder
WALKWAY_PROPS = [([42.7, 3.8, 35.9], [43.4, 5.7, 38.0]), ([42.23, 3.8, 40.2], [43.78, 5.1, 41.75]),
                 ([50.53, 3.8, 39.55], [52.08, 5.1, 41.1])]
# The boat model in its body's frame (the prefab's vox at 0.15 -0.6 -0.3, turned
# 90 degrees; motorboat_small_blue_light.vox is 5.2 x 1.6 x 2.3 m).
HULL_LOCAL = ([-1.05, -0.6, -2.9], [1.25, 1.0, 2.3])


def ramp(z):
    """Slipway top (heightmap) at z, metres."""
    return 0.39 + 0.2945 * (z - 35.0)


def roof_underside(x):
    """Lowest roof height over x: it rises 0.6 m per metre from the side walls."""
    return 6.8 + 0.6 * min(x - WALLS[0][0], WALLS[1][0] - x)


def cells(found, tag):
    return sorted(tagged(found, tag), key=lambda e: int(e["tags"][tag]))


def test_layout():
    print("marinaboatdoor: job layer layout")
    found = entities(LAYER)
    door = cells(found, "dc_mbd_door")
    channel = cells(found, "dc_mbd_channel")
    zone = tagged(found, "dc_mbd_frame_zone")[0]
    berth = tagged(found, "dc_mbd_berth")[0]
    bay = tagged(found, "dc_mbd_bay")
    check(len(door) == 1 and len(channel) == 4 and len(bay) == 3, "one door cell, four channel cells, three bay zones")
    door = door[0]

    # The water door: 3 m wide through the frontage, from below the waterline to the trim.
    check(abs(door["upper"][0] - door["lower"][0] - 3.0) < 1e-6, "the door gauge is 3 m wide")
    check(door["lower"][2] < WALLS[0][2] and door["upper"][2] > WALLS[0][2] + WALL_THICKNESS,
          "the door gauge goes through the frontage")
    check(inside(door["lower"], door["upper"], FRONTAGE_HOLE[0], FRONTAGE_HOLE[1], axes=(0,)),
          "the door lies within the stock hole's width")
    check(WATER - door["lower"][1] >= 0.5 and door["lower"][1] > ramp(door["upper"][2]) + 0.3,
          "the door surveys 0.7 m of draft and stays above the slipway")
    check(FRONTAGE_HOLE[1][1] < door["upper"][1] < TRIM_Y, "the door reaches above the stock hole, below the trim")

    # The frame: the whole frame band over the slip, under the roof, between the gables.
    check(all(inside(c[0], c[1], zone["lower"], zone["upper"]) for c in CROSSPIECES), "the frame zone holds both crosspieces")
    check(zone["lower"][0] <= FRAME[0][0] and FRAME[1][0] <= zone["upper"][0], "the frame zone holds both rails")
    check(zone["upper"][1] < roof_underside(zone["lower"][0]) - 0.2 and zone["upper"][1] < roof_underside(zone["upper"][0]) - 0.2,
          "the frame zone stays 0.2 m under the roof")
    check(zone["lower"][2] >= WALLS[0][2] + 0.5 and zone["upper"][2] <= WALLS[1][2] - 0.5,
          "the frame zone keeps clear of both gables")
    check(zone["lower"][1] > max(c["upper"][1] for c in channel + [door]) - 0.1 or not any(
          overlaps(zone["lower"], zone["upper"], c["lower"], c["upper"]) for c in channel + [door]),
          "the frame zone does not overlap the gauges")

    # The channel: down the slipway centre, above the ramp, out to open water.
    check(all(SLIPWAY_X[0] < c["lower"][0] and c["upper"][0] < SLIPWAY_X[1] for c in channel),
          "the channel runs over the slipway")
    check(all(c["upper"][0] - c["lower"][0] >= BOAT[1][0] - BOAT[0][0] + 0.2 for c in channel),
          "the channel is wider than the boat")
    check(all(c["lower"][1] > ramp(c["upper"][2]) + 0.1 for c in channel), "every channel cell starts above the slipway")
    check(all(abs(c["upper"][1] - WATER - 2.5) < 1e-6 for c in channel), "every channel cell reaches 2.5 m above the water")
    check(all(WATER - c["lower"][1] >= 0.6 - 1e-6 for c in channel[1:]), "the cells past the cradle survey 0.6 m of draft or more")
    check(abs(channel[0]["lower"][2] - channel[1]["upper"][2]) < 1e-6 and abs(channel[1]["lower"][2] - door["upper"][2]) < 1e-6
          and abs(door["lower"][2] - channel[2]["upper"][2]) < 1e-6 and abs(channel[2]["lower"][2] - channel[3]["upper"][2]) < 1e-6,
          "cradle, channel, door and open water join without gaps")
    check(overlaps(channel[0]["lower"], channel[0]["upper"], BOAT[0], BOAT[1]), "the first cell is the boat's cradle")
    check(channel[0]["upper"][2] <= 40.5 + 1e-6, "the cradle cell ends short of the waterline")

    # The berth: open water west of the slipway, clear of the channel and the rocks.
    length = HULL_LOCAL[1][2] - HULL_LOCAL[0][2]
    beam = HULL_LOCAL[1][0] - HULL_LOCAL[0][0]
    check(min(berth["upper"][0] - berth["lower"][0], berth["upper"][2] - berth["lower"][2]) >= length + 1.5 and beam > 0,
          "the berth takes the boat either way round with room to manoeuvre")
    check(berth["upper"][0] < SLIPWAY_X[0] and not any(overlaps(berth["lower"], berth["upper"], c["lower"], c["upper"], axes=(0, 2))
                                                        for c in channel + [door]),
          "the berth is off the slipway, beyond the channel")
    check(berth["upper"][2] <= ROCKS_WEST[0][2], "the berth is south of the rocks along the Boathouse")
    check(berth["lower"][1] < WATER - 1.0 and berth["upper"][1] > WATER + 2.0, "the berth spans the floating boat's height")

    # The bay and walkways: inside the walls, under the frame, holding the props.
    for zone_box in bay:
        check(inside(zone_box["lower"], zone_box["upper"],
                     [WALLS[0][0] + WALL_THICKNESS, WALKWAY, WALLS[0][2] + WALL_THICKNESS],
                     [WALLS[1][0] - WALL_THICKNESS, FRAME[0][1], WALLS[1][2] - WALL_THICKNESS]),
              "a bay zone at %s lies inside the walls and under the frame" % zone_box["pos"])
        check(not any(overlaps(zone_box["lower"], zone_box["upper"], c["lower"], c["upper"]) for c in channel + [door]),
              "a bay zone at %s keeps off the gauges" % zone_box["pos"])
    for prop in BAY_PROPS + WALKWAY_PROPS:
        check(any(overlaps(prop[0], prop[1], z["lower"], z["upper"]) for z in bay), "a bay zone reaches the prop at %s" % prop[0])
    ground = tagged(found, "dc_mbd_bay_ground")[0]["pos"]
    check(abs(ground[1] - WALKWAY) < 1e-6, "the bay ground marker is at walkway level")

    scrap = tagged(found, "dc_mbd_scrap_zone")[0]
    check(scrap["upper"][0] <= WALLS[0][0] - 0.15 + 1e-6, "west scrap leaves 15 cm to the wall")
    check(abs(tagged(found, "dc_mbd_scrap_ground")[0]["pos"][1] - WALKWAY) < 1e-6, "scrap uses apron level")
    # A320. The last 2 cm of scrap3's rotated bounding box project beyond the north edge.
    for prop in [([38.83, 3.8, 46.43], [40.37, 5.2, 47.97]), ([40.38, 3.8, 46.48], [42.02, 5.2, 48.12])]:
        check(overlaps(*prop, scrap["lower"], scrap["upper"]), "west scrap covers stock prop at %s" % prop[0])
    check_layer("marinaboatdoor", LAYER,
                [("dc_mbd_frame_zone", "dc_mbd_frame_ground", 0.1, CROSSPIECES[0]),
                 ("dc_mbd_scrap_zone", "dc_mbd_scrap_ground", 0.5, None)],
                {"dc_abort unbreakable", "dc_mbd_fuel unbreakable"})
    cabinet = tagged(found, "dc_mbd_fuel")[0]["pos"]
    check(cabinet[2] > WALLS[1][2] and abs(cabinet[1] - WALKWAY) < 1e-6, "the fuel cabinet stands on the landward apron")
    for spawn in tagged(found, "dc_spawn"):
        check(spawn["pos"][2] > WALLS[1][2] + 1.0, "a co-op spawn at %s is on the apron" % spawn["pos"])


def test_scene():
    print("marinaboatdoor: scene spec")
    check_scene("marinaboatdoor", "marinaboatdoor.xml", LAYER, "marinaboatdoor", {},
                kept=['tags="boat dc_mbd_boat"', 'tags="dc_mbd_hull"', 'file="BUILT-IN/voxscript/walls.lua"',
                      '<voxbox pos="1.6 0.0 12.5" rot="0.0 0.0 0.0" size="68 14 6" brush="BUILT-IN/brush/hole.vox"/>'])
    import career_scene
    spec = career_scene.load_specs()["marinaboatdoor.xml"]
    appended = [line for e in spec["edits"] if "append" in e for line in e["append"]]
    check(any('pos="47.2 3.8 51.4" rot="0 0 0"' in line for line in appended), "the arrival is on the apron, facing the door")
    if os.path.isfile(os.path.join(career_scene.ROOT, "maps", "westpointmarina", "main.xml")):
        lines = career_scene.build(spec, write=False)
        check(sum("motorboat_small_blue_light.xml" in line and "<instance" in line for line in lines) == 4,
              "only the Boathouse boat is inlined; the four other small motorboats stay instances")
        check(sum("dc_mbd_boat" in line for line in lines) == 1 and sum("<vehicle" in line for line in lines) == 1,
              "the inlined boat is one vehicle with one tagged body")
        check(not any("ammospawn" in line for line in lines), "no multiplayer ammo spawn is left on the slipway")


def test_points():
    print("marinaboatdoor: boat extremities")
    engine = job_engine()
    for award, condition in ((2, 2), (4, 1)):
        points = engine.lua.execute("local p = Contracts.catalog.marinaboatdoor.awards[%d].conditions[%d].points"
                                    " local out = {} for i, v in ipairs(p) do out[i] = v[1] .. ' ' .. v[2] .. ' ' .. v[3] end"
                                    " return table.concat(out, ';')" % (award, condition))
        points = [[float(v) for v in p.split()] for p in points.split(";")]
        check(all(HULL_LOCAL[0][i] <= p[i] <= HULL_LOCAL[1][i] for p in points for i in range(3)),
              "award %d: every extremity lies on the hull" % award)
        span = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
        check(span[2] >= 4.5 and span[0] >= 1.5 and span[1] >= 1.0, "award %d: the extremities span the boat (%s)" % (award, span))


def job_engine(registry=None):
    engine = Engine({RECORD: CAREER} if registry is None else registry, [LAYER], "marinaboatdoor", extra_lua=DELIVER_STUBS)
    engine.load("career.lua")
    boat = engine.handle("dc_mbd_boat", "body")
    engine.e.shapeBody[engine.handle("dc_mbd_hull")] = boat
    # Starting geometry: the frontage wall above the hole, the frame, the props.
    engine.e.occupied[engine.handle("dc_mbd_door")] = 6.8
    engine.e.occupied[engine.handle("dc_mbd_frame_zone")] = 7.8
    engine.e.occupied[engine.handle("dc_mbd_scrap_zone")] = 5.2
    occupy_footprint(engine, "dc_mbd_bay")
    return engine


def site(registry=None):
    engine = job_engine(registry)
    start(engine)
    return engine


def channel(engine):
    return sorted(engine.handles("dc_mbd_channel"), key=lambda h: int(engine.e.entities[h].tags["dc_mbd_channel"]))


def boat(engine):
    return engine.handle("dc_mbd_boat", "body")


def finish_required(engine, bay=0.9):
    engine.e.occupied[engine.handle("dc_mbd_door")] = None
    engine.e.occupied[engine.handle("dc_mbd_frame_zone")] = None
    for cell in channel(engine):
        engine.e.occupied[cell] = None
    engine.e.occupied[engine.handle("dc_mbd_scrap_zone")] = None
    set_footprint_share(engine, "dc_mbd_bay", bay)


def berth(engine):
    """Floats the boat into the berth and lets it settle."""
    engine.e.entities[boat(engine)].pos = engine.lua.table_from([39.5, WATER - 0.1, 30.8])
    engine.tick(130)


def submit(engine):
    return engine.finish()


def shared(engine):
    return engine.lua.globals().shared


def test_briefing():
    print("marinaboatdoor: briefing, kit and HUD")
    engine = site()
    check(shared(engine).jobError is None, "job 7 loads without errors (%s)" % shared(engine).jobError)
    briefing = briefing_lines(engine, "marinaboatdoor")
    for line in ("Open Water door 3.0 × 4.7 m", "Open Launch channel 2.6 × 2.5 m", "Park Boat in the berth",
                 "Lower West scrap to 0.5 m"):
        check(line in briefing, "the briefing lists %r (%s)" % (line, briefing))
    engine.tick()
    tools = engine.e.tools
    check(all(tools["0:" + t] is True for t in ("sledge", "spraycan", "extinguisher", "blowtorch", "shotgun", "plank", "pipebomb")),
          "23 points bring the sledge, spray can, extinguisher, torch, shotgun, planks and pipe bombs")
    check(list(shared(engine).supplies.values()) == ["Fuel cabinet: 15 fuel"], "the cabinet offers 15 fuel")
    engine.tick(300)
    texts = engine.draw()
    check("Required +2  Water door" in texts and "Required +2  Launch the boat" in texts,
          "the HUD heads the two-row required bundles")
    check("Water door  •  1 of 1 sections blocked" in texts, "the HUD shows the frontage still blocking the door")
    check("Hanging frame  •  0.9 m high / 0.1 m limit" in texts, "the HUD shows the frame still up")
    check(any(t.startswith("Boat  •  ") and "from the berth" in t for t in texts), "the HUD shows the boat's distance to the berth")
    check("Required +2  Repair" in texts and "Bay and walkways  •  0% clear / 85%" in texts,
          "the HUD shows the repair bundle and shared footprint")
    check("West scrap  •  1.4 m high / 0.5 m limit" in texts, "the HUD shows the outside pile separately")
    check(any(t.startswith("Owner's pride (bonus)  •  ") and t.endswith("m from the berth") for t in texts),
          "the HUD shows the one-row bonus")


def test_required():
    print("marinaboatdoor: each required condition blocks the handoff")
    engine = site()
    check(submit(engine) is None, "nothing done: the handoff is refused")
    finish_required(engine)
    check(submit(engine) is None, "the boat still on the slipway blocks the handoff")
    berth(engine)

    engine.e.occupied[engine.handle("dc_mbd_door")] = 5.6  # a strip of frontage left over the door
    check(submit(engine) is None, "frontage left in the door gauge blocks the handoff")
    finish_required(engine)
    engine.e.occupied[engine.handle("dc_mbd_frame_zone")] = 7.4  # a rail still hanging
    check(submit(engine) is None, "a rail left in the frame blocks the handoff")
    finish_required(engine)
    engine.e.occupied[channel(engine)[2]] = WATER + 0.3  # a floating plank outside the door
    check(submit(engine) is None, "a floating plank in the channel blocks the handoff")
    finish_required(engine, bay=0.84)
    check(submit(engine) is None, "84% of the bay blocks the handoff")
    finish_required(engine)
    scrap = engine.handle("dc_mbd_scrap_zone")
    engine.e.occupied[scrap] = 5.2
    check(submit(engine) is None, "outside scrap alone blocks handoff")
    engine.e.occupied[scrap] = WALKWAY + 0.5
    engine.tick(300)
    check("West scrap  •  Clear / 0.5 m limit" in engine.draw(), "half a metre passes")
    engine.e.occupied[scrap] = WALKWAY + 0.6
    check(submit(engine) is None, "a fresh pile blocks handoff immediately")
    engine.e.occupied[scrap] = WALKWAY + 0.5
    engine.e.velocity[boat(engine)] = engine.lua.table_from([0.4, 0, 0])
    check(submit(engine) is None, "a drifting boat is not parked")
    engine.e.velocity[boat(engine)] = None
    engine.tick(130)
    result = submit(engine)
    check(result is not None and result.points == 8 and result.gained == 8, "required work with an intact hull pays 8")
    check("best.marinaboatdoor=8" in engine.reg(RECORD), "the best is saved for job 7")


def test_boat():
    print("marinaboatdoor: the boat")
    tilted = site()
    finish_required(tilted)
    berth(tilted)
    angle = math.radians(40)
    tilted.e.entities[boat(tilted)].rot = tilted.lua.table_from([math.sin(angle / 2), 0, 0, math.cos(angle / 2)])
    tilted.tick(130)
    check(submit(tilted) is None, "a boat heeled over 40 degrees is not upright")

    scraped = site()
    finish_required(scraped)
    scraped.e.voxels[scraped.handle("dc_mbd_hull")] = int(2866 * 0.9)  # a beam dropped on it
    berth(scraped)
    result = submit(scraped)
    check(result is not None and result.points == 6, "a damaged hull still pays the required 6, without the bonus")

    sunk = site()
    finish_required(sunk)
    sunk.e.entities[boat(sunk)].deleted = True
    sunk.tick(130)
    check(submit(sunk) is None, "a lost boat blocks the handoff")

    outside = site()
    finish_required(outside)
    outside.e.entities[boat(outside)].pos = outside.lua.table_from([39.5, WATER - 0.1, 28.5])  # bow past the berth
    outside.tick(130)
    check(submit(outside) is None, "a boat with its stern outside the berth is not parked")


def run():
    test_layout()
    test_scene()
    test_points()
    test_briefing()
    test_required()
    test_boat()
