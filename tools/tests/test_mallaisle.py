"""Job 5 · mallaisle · Aisle six is moving (scripts/missions/mallaisle.lua, mallaisle-site.xml).

The shelf runs use the footprint kind, built in parallel for job 4. While
scripts/conditions/footprint.lua is still a stub, FAKE_FOOTPRINT installs a
clearly labelled local fake driven by engine.footprint[<zone tag>] (the cleared
share a test sets). Every assertion that depends on footprint behaviour is in
test_contract() so it can be adapted at integration. The deliver kind's
unverified engine calls are stubbed with test_kind_deliver.DELIVER_STUBS
(A50 to A52).
"""

import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import occupy_footprint, set_footprint_share, MOD, Engine, RECORD, check, start  # noqa: E402
from test_kind_deliver import DELIVER_STUBS  # noqa: E402

LAYER = "mallaisle-site.xml"
FLOOR = 6.2
# Jobs 1 to 4 finished on required work only: 2 + 3 + 4 + 4 = 13 points (shotgun rank).
CAREER = "1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4"
PILLAR = (-18.1, -17.5, 46.0, 46.6)  # map pillar in the stock room (x0, x1, z0, z1)
DOOR_CLEARANCE_X = -13.3  # recycling-room door swing, wall at x -12.4 for z below 46.4

# LOCAL FAKE of the footprint kind, only while the real one is missing (job 4).
FAKE_FOOTPRINT = r"""
if not ObjectiveKinds.footprint then
	ObjectiveKinds.footprint = {
		load = function(condition)
			if #FindTriggers(condition.zone, true) == 0 or FindLocation(condition.ground, true) == 0 then
				return nil, "Missing the footprint zone for " .. condition.name .. "."
			end
			return { zone = condition.zone }
		end,
		evaluate = function(condition, target)
			local share = (engine.footprint or {})[target.zone] or 0
			return share >= condition.share, string.format("%d%% cleared", math.floor(share * 100 + 0.5)), {}
		end,
		summary = function(condition) return "Clear " .. condition.name end,
	}
end
"""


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
    check(len(lane) == 7, "seven lane cells")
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
    check(joined, "consecutive lane cells share a full 2 m face (a continuous dogleg, corners included)")
    check(not any(overlaps(a, b) for i, a in enumerate(lane) for b in lane[i + 1:]), "lane cells do not overlap")
    turns = sum(1 for a, b, c in zip(lane, lane[1:], lane[2:])
                if (abs(a["low"][0] - c["low"][0]) > 1e-6) and (abs(a["low"][2] - c["low"][2]) > 1e-6))
    check(turns >= 2, "the route turns (%d direction changes)" % turns)
    pillar = {"low": [PILLAR[0], FLOOR, PILLAR[2]], "high": [PILLAR[1], FLOOR + 3.7, PILLAR[3]]}
    check(not any(overlaps(b, pillar) for b in lane), "the dogleg clears the stock room pillar")
    check(all(b["high"][0] <= DOOR_CLEARANCE_X for b in lane if b["low"][2] < 46.4),
          "the dogleg keeps clear of the recycling-room door swing")

    for run, zone_tag, ground_tag in (("Shelf run A", "dc_mall_run_a", "dc_mall_floor_a"),
                                      ("Shelf run B", "dc_mall_run_b", "dc_mall_floor_b")):
        zone = tagged(boxes, zone_tag)
        ground = tagged(boxes, ground_tag)
        shelving = [b for b in boxes if b["kind"] == "voxbox" and run in b["path"]]
        check(len(zone) == 1 and len(ground) == 1 and len(shelving) > 40, "%s has a zone, a ground marker and shelving" % run)
        zone, ground = zone[0], ground[0]
        inside = all(zone["low"][i] <= s["low"][i] and s["high"][i] <= zone["high"][i] for s in shelving for i in range(3))
        check(inside, "%s: all shelving and stock is inside the footprint zone" % run)
        check(abs(ground["low"][1] - FLOOR) < 1e-6 and abs(zone["low"][1] - FLOOR) < 1e-6
              and zone["low"][0] < ground["low"][0] < zone["high"][0] and zone["low"][2] < ground["low"][2] < zone["high"][2],
              "%s: ground marker on the floor inside the zone" % run)
        check(zone["high"][1] - FLOOR > max(s["high"][1] for s in shelving) - FLOOR + 0.1,
              "%s: the survey ceiling is above the shelving" % run)
        check(any(overlaps_xz(c, zone) for c in lane), "%s: the dogleg passes through it" % run)
        check(sum(1 for s in shelving if s["prop"]) == 16, "%s: 16 loose cartons" % run)

    bay = tagged(boxes, "dc_mall_bay")[0]
    tape = [b for b in boxes if b["kind"] == "voxbox" and "End bay" in b["path"]]
    check(len(tape) == 4 and not any(overlaps(t, bay) or overlaps(t, c) for t in tape for c in lane),
          "the bay outline tape lies outside the bay and the lane")
    check(not any(overlaps_xz(bay, c) for c in lane) and min(abs(bay["low"][2] - c["high"][2]) for c in lane) < 0.5,
          "the end bay starts just past the end of the dogleg")

    cart = [b for b in boxes if b["kind"] == "voxbox" and "Stock cart" in b["path"]]
    zones = tagged(boxes, "dc_mall_run_a") + tagged(boxes, "dc_mall_run_b")
    fixed = (tagged(boxes, "dc_handoff") + tagged(boxes, "dc_abort") + tagged(boxes, "dc_mall_shells")
             + tagged(boxes, "dc_spawn") + tagged(boxes, "dc_handoff_marker"))
    check(not any(overlaps_xz(p, z) or overlaps_xz(p, c) for p in cart for z in zones + [bay] for c in lane),
          "the cart starts outside the shelf zones, the lane and the bay")
    posts = [b for b in boxes if b["kind"] == "voxbox" and any(n in b["path"] for n in ("Contract handoff", "Abandon contract post", "Shell cabinet"))]
    check(not any(overlaps_xz(p, z) for p in posts + fixed for z in zones + lane + [bay]),
          "posts, cabinet and spawns stand outside the work areas")
    return boxes


def job_engine(registry=None):
    engine = Engine({RECORD: CAREER} if registry is None else registry, [LAYER], "mallaisle", extra_lua=DELIVER_STUBS)
    engine.e.footprint = engine.lua.table()
    engine.load("career.lua", before_main=FAKE_FOOTPRINT)
    cart = engine.handle("dc_mall_cart", "body")
    engine.e.shapeBody[engine.handle("dc_mall_cart_core")] = cart
    if not engine.lua.eval("ObjectiveKinds.footprint.fake"):
        for zone in ("dc_mall_run_a", "dc_mall_run_b"):
            occupy_footprint(engine, zone)  # the real kind's load baseline
    return engine, cart


def lane_cells(engine):
    return sorted(engine.handles("dc_mall_lane"), key=lambda h: int(engine.e.entities[h].tags["dc_mall_lane"]))


def set_footprint(engine, a, b):
    engine.e.footprint["dc_mall_run_a"] = a
    engine.e.footprint["dc_mall_run_b"] = b
    set_footprint_share(engine, "dc_mall_run_a", a)  # the real kind (job 4)
    set_footprint_share(engine, "dc_mall_run_b", b)


def submit(engine):
    engine.e.aim[0] = engine.handle("dc_handoff")
    engine.press(0, "interact")
    engine.tick()
    return engine.lua.globals().shared.result


def park(engine, cart):
    engine.e.entities[cart].pos = engine.lua.table_from([-14.3, FLOOR, 50.3])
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
    """Everything that depends on the footprint kind (fake or real) is here."""
    print("Mallaisle contract")
    engine, cart = job_engine()
    cells = lane_cells(engine)
    engine.e.occupied[cells[0]] = FLOOR + 2.0
    engine.e.occupied[cells[6]] = FLOOR + 2.0
    start(engine)
    g = engine.lua.globals()
    check(g.shared.jobError is None, "job 5 loads without errors (%s)" % g.shared.jobError)
    engine.tick()
    check(engine.e.tools["0:shotgun"] is True and engine.e.tools["0:blowtorch"] is True
          and engine.e.tools["0:plank"] is False, "a 13-point career brings sledge, torch and shotgun, no planks")
    check(list(g.shared.supplies.values()) == ["Shell cabinet: 6 shells"],
          "the shell cabinet offers 6 shells (%s)" % list(g.shared.supplies.values()))
    briefing = engine.lua.execute("local out = {} for _, a in ipairs(Contracts.catalog.mallaisle.awards) do"
                                  " for _, c in ipairs(a.conditions) do out[#out + 1] = Objectives.summary(c) end end"
                                  " return table.concat(out, '|')")
    check("Open Cart dogleg 2.0 × 2.0 m" in briefing and "Park Stock cart in the end bay" in briefing,
          "briefing lines (%s)" % briefing)

    engine.tick(300)
    texts = engine.draw()
    check(any("2 of 7 sections blocked" in t for t in texts), "HUD shows the blocked dogleg")
    check(any("from the end bay" in t for t in texts), "HUD shows the cart's distance to the bay")
    check(submit(engine) is None, "nothing done: the handoff is refused")

    engine.e.occupied[cells[0]] = None
    engine.e.occupied[cells[6]] = None
    set_footprint(engine, 0.79, 0.9)
    check(submit(engine) is None, "run A at 79% blocks the handoff")
    set_footprint(engine, 0.9, 0.79)
    check(submit(engine) is None, "run B at 79% blocks the handoff")
    set_footprint(engine, 0.85, 0.85)
    engine.e.occupied[cells[2]] = FLOOR + 0.6  # loose shelving left at the first corner
    check(submit(engine) is None, "rubble in the dogleg blocks the handoff")
    engine.e.occupied[cells[2]] = None
    result = submit(engine)
    check(result is not None and result.points == 5 and result.gained == 5, "a required-only finish pays 5")
    check("best.mallaisle=5" in engine.reg(RECORD), "best saved for job 5")

    bonus, cart = job_engine()
    start(bonus)
    set_footprint(bonus, 1, 1)
    park(bonus, cart)
    result = submit(bonus)
    check(result is not None and result.points == 7, "the parked, intact cart adds the 2-point bonus")

    damaged, cart = job_engine()
    start(damaged)
    set_footprint(damaged, 1, 1)
    damaged.e.voxels[damaged.handle("dc_mall_cart_core")] = 50  # of 60 deck voxels
    park(damaged, cart)
    result = submit(damaged)
    check(result is not None and result.points == 5, "a damaged cart in the bay earns no bonus; the job still pays")


def run():
    boxes = test_layout()
    test_cart_points(boxes)
    test_contract()
