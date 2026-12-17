"""Job 5 · mallaisle · Aisle six is moving (scripts/missions/mallaisle.lua, mallaisle-site.xml).

The job targets the stock room's pallet rack and the clutter in front of it
(map geometry, left in place). The deliver kind's unverified engine calls are
stubbed with test_kind_deliver.DELIVER_STUBS (A50 to A52).
"""

import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import MOD, Engine, RECORD, check, start, briefing_lines  # noqa: E402
from test_kind_deliver import DELIVER_STUBS  # noqa: E402
from stock_layout import check_layer, check_scene  # noqa: E402

LAYER = "mallaisle-site.xml"
FLOOR = 6.2
# Jobs 1 to 4 finished on required work only: 2 + 3 + 4 + 4 = 13 points (shotgun rank).
CAREER = "1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4"
PILLAR = (-18.1, -17.5, 46.0, 46.6)  # map pillar in the stock room (x0, x1, z0, z1)
DOOR_CLEARANCE_X = -13.3  # recycling-room door swing, wall at x -12.4 for z below 46.4
WALKWAY_FLOOR = 9.8  # the mall walkway overhead, from z 46.3 north

def stock(x0, x1, y0, y1, z0, z1):
    return {"low": [x0, y0, z0], "high": [x1, y1, z1]}

# Stock room contents (maptools.py box evertidesmall -23.5 -12 38 53 --layer-frame).
RACK = stock(-22.9, -17.5, FLOOR, 9.5, 46.7, 47.8)            # static storage-shelf voxbox
TRUCK_WEST = stock(-22.21, -20.19, FLOOR, 7.8, 44.98, 45.72)   # pallet truck in front of the rack
TANK_WEST = stock(-22.86, -20.83, 6.3, 8.3, 44.42, 46.08)      # liquid tank on a pallet
TRUCK_EAST = stock(-16.32, -14.27, FLOOR, 7.8, 41.51, 42.39)   # pallet truck by the door
TANK_EAST = stock(-14.18, -12.52, FLOOR, 8.0, 38.53, 40.56)    # liquid tank, south-east corner
PALLETS = stock(-14.36, -12.39, FLOOR, 7.0, 40.71, 43.48)      # pallet stack
BACK_RACK = stock(-21.9, -14.8, FLOOR, 9.5, 51.8, 52.9)        # kept
DOORWAY_X = (-18.3, -14.8)

def layer_boxes():
    """Every trigger and voxbox of the layer as world AABBs, with its group path."""
    boxes = []

    def walk(element, offset, path):
        position = [float(v) for v in element.get("pos", "0 0 0").split()]
        world = [offset[i] + position[i] for i in range(3)]
        name = element.get("name") or ""
        if element.tag == "trigger":
            size = [float(v) for v in element.get("size").split()]
            low = [world[0] - size[0] / 2, world[1], world[2] - size[2] / 2]
            high = [world[0] + size[0] / 2, world[1] + size[1], world[2] + size[2] / 2]
            boxes.append({"kind": "trigger", "tags": element.get("tags", ""), "low": low, "high": high, "path": path})
        elif element.tag == "voxbox":
            size = [int(v) / 10 for v in element.get("size").split()]
            boxes.append({"kind": "voxbox", "tags": element.get("tags", ""), "low": world,
                          "high": [world[i] + size[i] for i in range(3)], "path": path,
                          "prop": element.get("prop") == "true", "local": position})
        elif element.tag in ("location", "body"):
            boxes.append({"kind": element.tag, "tags": element.get("tags", ""), "low": world, "high": world, "path": path})
        for child in element:
            walk(child, world, path + [name])

    walk(ET.parse(os.path.join(MOD, LAYER)).getroot(), [0, 0, 0], [])
    return boxes


def overlaps(a, b, eps=1e-6):
    return all(a["low"][i] < b["high"][i] - eps and b["low"][i] < a["high"][i] - eps for i in range(3))


def overlaps_xz(a, b, eps=1e-6):
    return all(a["low"][i] < b["high"][i] - eps and b["low"][i] < a["high"][i] - eps for i in (0, 2))


def tagged(boxes, tag):
    return [b for b in boxes if tag in b["tags"].split() or any(t.startswith(tag + "=") for t in b["tags"].split())]


def test_layout():
    print("Mallaisle layout")
    boxes = layer_boxes()
    lane = sorted(tagged(boxes, "dc_mall_lane"), key=lambda b: int(b["tags"].split("=")[1]))
    check(len(lane) == 8, "eight lane cells")
    check(all(abs(b["low"][1] - (FLOOR + 0.1)) < 1e-6 and abs(b["high"][1] - (FLOOR + 2.0)) < 1e-6 for b in lane),
          "lane cells run from 0.1 m above the floor to 2 m headroom")
    joined = True
    for a, b in zip(lane, lane[1:]):
        touching = False
        for axis, other in ((0, 2), (2, 0)):
            if abs(a["high"][axis] - b["low"][axis]) < 1e-6 or abs(b["high"][axis] - a["low"][axis]) < 1e-6:
                shared = min(a["high"][other], b["high"][other]) - max(a["low"][other], b["low"][other])
                touching = touching or shared >= 2 - 1e-6
        joined = joined and touching
    check(joined, "consecutive lane cells share a full 2 m face (a continuous route, corners included)")
    check(not any(overlaps(a, b) for i, a in enumerate(lane) for b in lane[i + 1:]), "lane cells do not overlap")
    turns = sum(1 for a, b, c in zip(lane, lane[1:], lane[2:])
                if (abs(a["low"][0] - c["low"][0]) > 1e-6) and (abs(a["low"][2] - c["low"][2]) > 1e-6))
    check(turns >= 2, "the route turns (%d direction changes)" % turns)
    pillar = {"low": [PILLAR[0], FLOOR, PILLAR[2]], "high": [PILLAR[1], FLOOR + 3.7, PILLAR[3]]}
    check(not any(overlaps(b, pillar) for b in lane), "the route clears the stock room pillar")
    check(all(b["high"][0] <= DOOR_CLEARANCE_X for b in lane if b["low"][2] < 46.4),
          "the route keeps clear of the recycling-room door swing")

    check(lane[0]["low"][2] < 38.5 and DOORWAY_X[0] <= lane[0]["low"][0] and lane[0]["high"][0] <= DOORWAY_X[1],
          "the route starts inside the doorway")
    for name, clutter, index in (("the east pallet truck", TRUCK_EAST, 1), ("the west pallet truck", TRUCK_WEST, 4),
                                 ("the west tank", TANK_WEST, 5), ("the pallet rack", RACK, 6)):
        check(overlaps(lane[index], clutter), "cell %d starts blocked by %s" % (index + 1, name))
    check(not any(overlaps(c, b) for c in lane for b in (TANK_EAST, PALLETS, BACK_RACK)),
          "the route leaves the corner tank, the pallet stack and the back rack alone")

    zone, ground = tagged(boxes, "dc_mall_rack_zone"), tagged(boxes, "dc_mall_rack_floor")
    check(len(zone) == 1 and len(ground) == 1, "the rack has one zone and one ground marker")
    zone = zone[0]
    check(all(zone["low"][i] <= RACK["low"][i] + (0.05 if i == 1 else 0) and RACK["high"][i] <= zone["high"][i] for i in range(3)),
          "the rack zone holds the whole rack")
    check(zone["high"][1] < WALKWAY_FLOOR and not overlaps(zone, pillar), "the rack zone stays under the walkway and off the pillar")
    check(not any(overlaps(zone, b) for b in (TRUCK_WEST, BACK_RACK)), "the rack zone holds nothing but the rack line")

    pocket = tagged(boxes, "dc_mall_receiving_zone")[0]
    check(all(overlaps(pocket, b) for b in (TANK_EAST, PALLETS, TRUCK_EAST)),
          "the receiving pocket catches the second tank, stack and truck")
    check(pocket["high"][0] < -12.5 and pocket["low"][2] > 38.3 and not any(overlaps(pocket, b) for b in lane),
          "the pocket misses both walls and the cart route")
    bay = tagged(boxes, "dc_mall_bay")[0]
    tape = [b for b in boxes if b["kind"] == "voxbox" and "End bay" in b["path"]]
    check(len(tape) == 4 and not any(overlaps(t, bay) or overlaps(t, c) for t in tape for c in lane),
          "the bay outline tape lies outside the bay and the lane")
    check(not any(overlaps_xz(bay, c) for c in lane) and min(abs(bay["low"][2] - c["high"][2]) for c in lane) < 0.5,
          "the end bay starts just past the end of the route")

    cart = [b for b in boxes if b["kind"] == "voxbox" and "Stock cart" in b["path"]]
    zones = tagged(boxes, "dc_mall_rack_zone") + [pocket]
    cart_box = {"low": [min(p["low"][i] for p in cart) for i in range(3)], "high": [max(p["high"][i] for p in cart) for i in range(3)]}
    check(not any(overlaps(cart_box, b) for b in (TRUCK_EAST, TANK_EAST, PALLETS)),
          "the cart starts clear of the stock clutter by the door")
    fixed = tagged(boxes, "dc_abort") + tagged(boxes, "dc_mall_shells") + tagged(boxes, "dc_spawn")
    check(not any(overlaps_xz(p, z) or overlaps_xz(p, c) for p in cart for z in zones + [bay] for c in lane),
          "the cart starts outside the receiving pocket, the rack zone, the lane and the bay")
    posts = [b for b in boxes if b["kind"] == "voxbox" and any(n in b["path"] for n in ("Abandon contract post", "Shell cabinet"))]
    check(not any(overlaps_xz(p, z) for p in posts + fixed for z in zones + lane + [bay]),
          "posts, cabinet and spawns stand outside the work areas")
    check_layer("mallaisle", LAYER, [("dc_mall_rack_zone", "dc_mall_rack_floor", 0.6, (RACK["low"], RACK["high"])),
                                    ("dc_mall_receiving_zone", "dc_mall_receiving_floor", 0.45, None)],
                {"dc_abort unbreakable", "dc_mall_shells unbreakable", "dc_mall_cart", "End bay"})
    return boxes


def test_scene():
    print("Mallaisle scene spec")
    check_scene("mallaisle", "mallaisle.xml", LAYER, "mallaisle", {},
                kept=['<group name="pile_pallets" pos="13.0 0.8 3.3" rot="0.0 -92.0 0.0">',
                      'forklift_small_yellow_electric.xml', 'liquidcontainer_white_large.vox'])


def job_engine(registry=None):
    engine = Engine({RECORD: CAREER} if registry is None else registry, [LAYER], "mallaisle", extra_lua=DELIVER_STUBS)
    engine.load("career.lua")
    cart = engine.handle("dc_mall_cart", "body")
    engine.e.shapeBody[engine.handle("dc_mall_cart_core")] = cart
    engine.e.occupied[engine.handle("dc_mall_rack_zone")] = 9.5  # the standing rack
    engine.e.occupied[engine.handle("dc_mall_receiving_zone")] = TANK_EAST["high"][1]
    return engine, cart


def lane_cells(engine):
    return sorted(engine.handles("dc_mall_lane"), key=lambda h: int(engine.e.entities[h].tags["dc_mall_lane"]))


def set_rack(engine, top):
    engine.e.occupied[engine.handle("dc_mall_rack_zone")] = top


def submit(engine):
    return engine.finish()


def park(engine, cart):
    engine.e.entities[cart].pos = engine.lua.table_from([-20.8, FLOOR, 50.6])
    engine.tick(130)


def test_cart_points(boxes):
    print("Mallaisle cart extremities")
    engine, _ = job_engine()
    points = engine.lua.execute("local p = Contracts.catalog.mallaisle.awards[2].conditions[1].points"
                                " local out = {} for i, v in ipairs(p) do out[i] = v[1] .. ' ' .. v[2] .. ' ' .. v[3] end"
                                " return table.concat(out, ';')")
    points = [[float(v) for v in p.split()] for p in points.split(";")]
    cart = [b for b in boxes if b["kind"] == "voxbox" and "Stock cart" in b["path"]]
    low = [min(b["local"][i] for b in cart) for i in range(3)]
    high = [max(b["local"][i] + b["high"][i] - b["low"][i] for b in cart) for i in range(3)]
    check(len(points) >= 2 and all(low[i] - 1e-6 <= p[i] <= high[i] + 1e-6 for p in points for i in range(3)),
          "every extremity lies on the cart body (%s to %s)" % (low, high))
    check(min(p[0] for p in points) <= low[0] + 0.01 and max(p[0] for p in points) >= high[0] - 0.06
          and min(p[2] for p in points) <= low[2] + 0.01 and max(p[2] for p in points) >= high[2] - 0.01
          and max(p[1] for p in points) >= high[1] - 0.01, "the extremities span the cart's length, width and height")
    bay = tagged(boxes, "dc_mall_bay")[0]
    check(bay["high"][0] - bay["low"][0] >= (high[0] - low[0]) + 1.0 and bay["high"][2] - bay["low"][2] >= (high[2] - low[2]) + 1.0
          and bay["high"][1] - FLOOR > high[1] + 0.2, "the bay leaves room to manoeuvre the cart")


def test_contract():
    """The required bundle, the bonus delivery and the kit."""
    print("Mallaisle contract")
    engine, cart = job_engine()
    cells = lane_cells(engine)
    for index in (1, 4, 5, 6):  # the east truck, the west truck, the tank, the rack
        engine.e.occupied[cells[index]] = FLOOR + 1.9
    start(engine)
    g = engine.lua.globals()
    check(g.shared.jobError is None, "job 5 loads without errors (%s)" % g.shared.jobError)
    engine.tick()
    check(engine.e.tools["0:shotgun"] is True and engine.e.tools["0:blowtorch"] is True
          and engine.e.tools["0:plank"] is False, "a 13-point career brings sledge, torch and shotgun, no planks")
    check(list(g.shared.supplies.values()) == ["Shell cabinet: 6 shells"],
          "the shell cabinet offers 6 shells (%s)" % list(g.shared.supplies.values()))
    briefing = briefing_lines(engine, "mallaisle")
    check("Lower Receiving pocket to 0.45 m" in briefing, "briefing gives the exact receiving limit")
    check("Open Cart route 2.0 × 2.0 m" in briefing and "Park Stock cart in the end bay" in briefing,
          "briefing lines (%s)" % briefing)

    engine.tick(300)
    texts = engine.draw()
    check("Pallet rack  •  3.3 m high / 0.6 m limit" in texts, "HUD shows the rack height")
    check("Receiving pocket  •  1.8 m high / 0.45 m limit" in texts, "HUD shows the pocket height")
    check("Cart route  •  4 of 8 sections blocked" in texts, "HUD shows the blocked route")
    check(any("from the end bay" in t for t in texts), "HUD shows the cart's distance to the bay")
    check(submit(engine) is None, "nothing done: the handoff is refused")

    for index in (1, 4, 5, 6):
        engine.e.occupied[cells[index]] = None
    pocket = engine.handle("dc_mall_receiving_zone")
    set_rack(engine, None)
    check(submit(engine) is None, "the second tank alone blocks handoff")
    engine.e.occupied[pocket] = FLOOR + 0.45
    engine.tick(90)
    check(g.shared.awards[1]["pass"], "a pile at the receiving limit passes")
    engine.e.occupied[pocket] = FLOOR + 0.46
    engine.tick(90)
    check("Receiving pocket  •  0.46 m high / 0.45 m limit" in engine.draw(), "HUD distinguishes a centimetre over")
    check(submit(engine) is None, "a new obstruction above 0.45 m blocks handoff again")
    engine.e.occupied[pocket] = FLOOR + 0.45
    set_rack(engine, FLOOR + 0.9)  # the rack's bottom level still standing
    check(submit(engine) is None, "a rack 0.9 m high blocks the handoff")
    set_rack(engine, FLOOR + 0.5)
    engine.e.occupied[cells[2]] = FLOOR + 0.6  # a fallen crate left at the first corner
    check(submit(engine) is None, "rubble in the route blocks the handoff")
    engine.e.occupied[cells[2]] = None
    result = submit(engine)
    check(result is not None and result.points == 5 and result.gained == 5, "a required-only finish pays 5")
    check("best.mallaisle=5" in engine.reg(RECORD), "best saved for job 5")

    bonus, cart = job_engine()
    start(bonus)
    set_rack(bonus, None)
    bonus.e.occupied[bonus.handle("dc_mall_receiving_zone")] = None
    park(bonus, cart)
    result = submit(bonus)
    check(result is not None and result.points == 7, "the parked, intact cart adds the 2-point bonus")

    damaged, cart = job_engine()
    start(damaged)
    set_rack(damaged, None)
    damaged.e.occupied[damaged.handle("dc_mall_receiving_zone")] = None
    damaged.e.voxels[damaged.handle("dc_mall_cart_core")] = 50  # of 60 deck voxels
    park(damaged, cart)
    result = submit(damaged)
    check(result is not None and result.points == 5, "a damaged cart in the bay earns no bonus; the job still pays")


def run():
    boxes = test_layout()
    test_scene()
    test_cart_points(boxes)
    test_contract()
