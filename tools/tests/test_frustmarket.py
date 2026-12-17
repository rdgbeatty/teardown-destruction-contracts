"""Job 17 · frustmarket (Market morning, Frustrum industrial yard): offline tests.

Run: python3 tools/test_career.py frustmarket

Mocked: occupancy of the tower, spur, fence and flat-pack volumes, fires, and the
stand-in for the house9 window the scene spec tags. The installed model has 3,855 voxels. Nothing here models
the tower's fall, the fence footing, the dumpster move or the window glass
(A220 to A228, docs/assumptions/job-frustmarket.md).

Fire stub as test_islatents.py (A110 pattern): fires are points and
QueryAabbFireCount counts the points inside the queried box, so the fire box's
bounds are tested, not only the count.
"""

import math
import os
import re

import footprint_grid
import harness
import stock_tags
from harness import (Engine, RECORD, briefing_lines, check, footprint_columns, occupy_footprint,
                     set_footprint_share, start)
from stock_layout import check_layer, check_scene, entities, inside, overlaps, tagged

LAYER = "frustmarket-site.xml"
SEAL = "dc_market_window"
# Job 17 opens after islaslipway on the required route: 91 + 10 = 101 points.
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7;"
          "best.islatents=7;best.quilezbypass=8;best.beachbar=8;best.leeoffice=8;best.villapitlane=9;"
          "best.cullhalfhouse=9;best.islaslipway=10")

WINDOW = next(shape for shape in stock_tags.STOCK[LAYER] if SEAL in shape["tags"])

# Tag, ground Y, live limit, starting top.
HEIGHTS = [("dc_market_tower", 5.6, 0.55, 16.8), ("dc_market_spur", 5.5, 0.5, 8.4),
           ("dc_market_fence", 5.5, 0.45, 7.9)]
FLAT, FLOOR, SHARE, COLUMNS = "dc_market_flat", 5.5, 0.85, 40 * 24

# World boxes from docs/maps/frustrum.md#frustmarket (maptools bounds).
TOWER_POLES = ([-63.7, 5.6, -28.9], [-59.8, 16.8, -21.0])     # #436..#439
TOWER_PLANKS = ([-62.4, 8.01, -28.9], [-60.5, 14.49, -20.3])  # #449, #451, #453
SPUR_WEST = ([-68.5, 5.5, -25.0], [-64.4, 8.4, -24.3])        # #731 + west of #730
WALL_ENDS = ([-64.4, 5.5, -25.0], [-61.3, 8.4, -24.3])        # #730 east end, #732
FENCE_IN_TOWER = ([-61.7, 5.5, -24.3], [-61.3, 7.9, -20.1])   # #733 under the tower
FENCE_NORTH = ([-61.7, 5.5, -20.1], [-61.3, 7.9, 11.7])       # #733 north of the tower
FLAT_CORE = ([-83.14, 5.44, 0.0], [-76.24, 6.55, 3.6])        # planks #479, #481
DUMPSTER = ([-63.12, 5.4, -1.12], [-61.59, 7.19, 0.69])       # #491 before the move
DUMPSTER_MOVED = ([-64.62, 5.4, -1.12], [-63.09, 7.19, 0.69])
TANKS = ([-86.69, 5.8, -1.62], [-85.71, 6.69, 0.36])          # #554, #555
HOUSE9_WEST = -59.5                                           # house9 foundation edge

FIRE_STUBS = """
-- Fires are points; the count is per queried box (A110 pattern, test_islatents.py).
engine.fireAt = {}
function QueryAabbFireCount(lower, upper)
	local n = 0
	for _, p in ipairs(engine.fireAt) do
		if p[1] >= lower[1] and p[1] <= upper[1] and p[2] >= lower[2] and p[2] <= upper[2]
				and p[3] >= lower[3] and p[3] <= upper[3] then n = n + 1 end
	end
	return n
end
"""


def shared(engine):
    return engine.lua.globals().shared


def sample(engine):
    engine.lua.globals().server.tick(5.1)
    return shared(engine).awards


def site(registry=None, multiplayer=False, players=(0,)):
    """Dispatch state: the tower, spur and fence stand to their stock tops, every
    flat-pack column is occupied, nothing burns."""
    engine = Engine({RECORD: CAREER} if registry is None else registry, [LAYER], "frustmarket",
                    multiplayer, players, extra_lua=FIRE_STUBS)
    engine.load("career.lua")
    for tag, _, _, top in HEIGHTS:
        engine.e.occupied[engine.handle(tag)] = top
    occupy_footprint(engine, FLAT, top=6.5)
    start(engine)
    return engine


def finish_required(engine):
    """Every height exactly at its limit, 85% of the flat pack clear, no fire."""
    for tag, ground, limit, _ in HEIGHTS:
        engine.e.occupied[engine.handle(tag)] = ground + limit
    set_footprint_share(engine, FLAT, SHARE, top=6.5)
    engine.e.fireAt = engine.lua.table()


def set_fire(engine, *points):
    engine.e.fireAt = engine.lua.table_from([engine.lua.table_from(p) for p in points])


def test_layout():
    print("frustmarket: job layer and scene")
    check(any(SEAL in s["tags"] for s in stock_tags.STOCK.get(LAYER, [])), "a window stand-in is registered")
    check_layer("frustmarket", LAYER, [
        ("dc_market_tower", "dc_market_tower_floor", 0.55, TOWER_POLES),
        ("dc_market_spur", "dc_market_spur_floor", 0.5, SPUR_WEST),
        ("dc_market_fence", "dc_market_fence_floor", 0.45, FENCE_NORTH),
    ], {"Flat pack corners", "dc_market_supply unbreakable", "dc_abort unbreakable"})
    found = entities(LAYER)

    def one(tag):
        return tagged(found, tag)[0]

    tower, spur, fence, flat, fire = (one("dc_market_" + t) for t in ("tower", "spur", "fence", "flat", "fire"))
    for tag, ground, _, _ in HEIGHTS:
        check(abs(one(tag + "_floor")["pos"][1] - ground) < 1e-6, "%s is measured from y %.1f" % (tag, ground))
    check(inside(TOWER_PLANKS[0], TOWER_PLANKS[1], tower["lower"], tower["upper"]) and tower["upper"][1] >= 17.1 - 1e-6,
          "the tower volume holds the planks and reaches the 17.1 m cap")
    for box, name in ((WALL_ENDS, "the brick ends #730/#732"), (FENCE_IN_TOWER, "the fence end under the tower")):
        check(inside(box[0], box[1], [tower["lower"][0], -999, tower["lower"][2]], tower["upper"]),
              "the tower volume holds %s" % name)
    check(abs(spur["upper"][0] - tower["lower"][0]) < 1e-6 and abs(fence["lower"][2] - tower["upper"][2]) < 1e-6,
          "the spur and the fence start where the tower volume ends")
    check(tower["upper"][0] < WINDOW["box"][0][0] and tower["upper"][0] < HOUSE9_WEST,
          "the tower volume stops short of house9 and its window")
    check(not overlaps(DUMPSTER_MOVED[0], DUMPSTER_MOVED[1], fence["lower"], fence["upper"], (0, 2))
          and overlaps(DUMPSTER[0], DUMPSTER[1], fence["lower"], fence["upper"], (0, 2)),
          "the stock dumpster sits in the fence strip and the moved one does not")

    check(abs(one("dc_market_flat_floor")["pos"][1] - FLOOR) < 1e-6 and abs(flat["upper"][1] - 7.0) < 1e-6
          and 0 < flat["lower"][1] - FLOOR <= 0.1 + 1e-6, "the flat pack runs from just above y 5.5 to the 7 m cap")
    check(inside(FLAT_CORE[0], FLAT_CORE[1], flat["lower"], [flat["upper"][0], 99, flat["upper"][2]], (0, 2)),
          "the flat pack holds the two long planks")
    check(all(abs(fire[k][i] - flat[k][i]) < 1e-6 for k in ("lower", "upper") for i in (0, 2))
          and fire["lower"][1] < FLOOR and len(tagged(found, "dc_market_fire")) == 1,
          "one fire box on the flat pack's rectangle, down to the yard surface")
    check(not overlaps(TANKS[0], TANKS[1], fire["lower"], fire["upper"]) and
          not overlaps(TANKS[0], TANKS[1], flat["lower"], flat["upper"]), "gas tanks #554-555 are beyond the paint")

    new, old = footprint_grid.render("frustmarket", LAYER)
    columns = tagged(found, "dc_market_flat_column")
    check(new == old and len(columns) == COLUMNS, "%d generated flat-pack columns are up to date (%d)"
          % (COLUMNS, len(columns)))
    check(all(abs(c["lower"][1] - (FLOOR + 0.3)) < 1e-6 for c in columns), "flat-pack columns start 0.3 m above y 5.5")

    volumes = [e for e in found if e["kind"] == "trigger"]
    cabinet = one("dc_market_supply")["pos"]
    check(not any(inside(cabinet, cabinet, v["lower"], v["upper"], (0, 2)) for v in volumes),
          "the yard cabinet stands outside the volumes")
    for entity in tagged(found, "dc_spawn") + [one("dc_market_supply"), one("dc_abort")]:
        x, _, z = entity["pos"]
        check(x < fence["lower"][0] - 2.4 and z > tower["upper"][2] + 11.3,
              "%s at %s is beyond the fence's and the tower's fall lines" % (list(entity["tags"])[0], entity["pos"]))

    check_scene("frustmarket", "frustmarket.xml", LAYER, "frustmarket", {SEAL: 1},
                kept=['object="pole"', 'object="plank-26"', 'brush="BUILT-IN/brush/fence/wood_plank.vox"'])
    import career_scene
    spec = career_scene.load_specs()["frustmarket.xml"]
    replaced = [e for e in spec["edits"] if "replace" in e]
    check(len(replaced) == 1 and "dumpster_plastic_green" in replaced[0]["replace"],
          "the only replace edit moves the green dumpster")
    if os.path.isfile(os.path.join(harness.MOD, "maps", spec["namespace"], "main.xml")):
        lines = career_scene.build(spec, write=False)
        window = [line for line in lines if re.search(r'\btags="%s"' % SEAL, line)]
        check(len(window) == 1 and 'object="4"' in window[0] and "brick_clear_set" in window[0],
              "the built scene tags one house9 window")
        check(any('pos="30.9514 0.00005 0.44115" rot="9.9 84.2 -1.0"' in line for line in lines)
              and not any('pos="32.4514 0.00005 0.44115"' in line for line in lines),
              "the built scene moves dumpster #491 1.5 m west, same turn")
        check(not any(re.search(r'file="(sandbox|main|alarmlight)\.lua"', line) for line in lines),
              "the built scene drops main.lua, sandbox.lua and the alarm lights")
        check(sum('name="scafolding"' in line for line in lines) == 3, "the built scene keeps every scaffold group")


def test_briefing_and_load():
    print("frustmarket: briefing, load, kit")
    engine = site()
    check(shared(engine).jobError is None, "job 17 loads at 101 points (%s)" % shared(engine).jobError)
    lines = briefing_lines(engine, "frustmarket")
    for text in ("Lower Scaffold tower to 0.55 m", "Lower Brick spur to 0.5 m", "Lower Boundary fence to 0.45 m",
                 "Clear 85% of Flat pack above 0.25 m", "Put out all fires: Flat pack",
                 "Keep the Neighbour's window intact"):
        check(text in lines, "the briefing says %r" % text)
    contract = engine.lua.eval("_T.contracts.frustmarket")
    check(sum(a.points for a in contract.awards.values() if a.required) == 10 and
          sum(a.points for a in contract.awards.values() if not a.required) == 4, "awards keep the 10 + 4 budget")
    check(len(footprint_columns(engine, FLAT)) == COLUMNS, "the flat-pack grid is loaded")
    engine.tick()
    tools = engine.e.tools
    check(all(tools["0:" + t] is True for t in ("blowtorch", "wire", "rocket", "booster", "turbo", "explosive"))
          and tools["0:rifle"] is not True, "101 points give the earned kit through explosives, not the rifle")
    check(engine.e.ammo["0:blowtorch"] == 20 and engine.e.ammo["0:wire"] == 6, "stock 20 fuel and 6 wires")
    supplies = list(shared(engine).supplies.values())
    check(any(s.startswith("Yard cabinet:") and "20 fuel" in s and "6 wires" in s for s in supplies),
          "the HUD lists the yard cabinet (%s)" % supplies)
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[5]["pass"], "dispatch: work outstanding, no fire")
    check(awards[2]["pass"], "dispatch: the window is intact")
    check(engine.finish() is None, "the standing tower blocks handoff")


def test_required_blocks_handoff():
    print("frustmarket: each required row blocks on its own")
    engine = site()
    for tag, ground, limit, _ in HEIGHTS:
        finish_required(engine)
        engine.e.occupied[engine.handle(tag)] = ground + limit + 0.01
        check(engine.finish() is None, "%s 1 cm over its limit blocks handoff" % tag)
    finish_required(engine)
    needed = math.ceil(SHARE * COLUMNS)
    set_footprint_share(engine, FLAT, (needed - 1) / COLUMNS, top=6.5)
    check(engine.finish() is None, "one flat-pack column short of 85%% (%d of %d) blocks handoff" % (needed - 1, COLUMNS))

    # Fresh obstruction after a pass: the felled tower lands across the fence line.
    finish_required(engine)
    check(sample(engine)[1]["pass"], "the required bundle passes at the exact limits")
    fence = engine.handle("dc_market_fence")
    engine.e.occupied[fence] = 6.6
    check(not sample(engine)[1]["pass"] and engine.finish() is None, "a tower pile on the fence line blocks again")
    engine.e.occupied[fence] = None
    columns = footprint_columns(engine, FLAT)
    engine.e.occupied[columns[0]] = 6.2
    check(not sample(engine)[1]["pass"] and engine.finish() is None, "a pole dropped back on the flat pack blocks again")
    check(shared(engine).requiredLost is False, "a re-blocked area is not a permanent loss")


def test_fire():
    print("frustmarket: fire box")
    engine = site()
    finish_required(engine)
    set_fire(engine, [-86.2, 6.2, -0.6])
    check(sample(engine)[1]["pass"], "a fire at the gas tanks beyond the paint does not count")
    set_fire(engine, [-79.0, 5.3, 2.0])
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[5].text == "1 burning", "a fire on the yard under the pack shows")
    check(engine.finish() is None, "a fire in the flat pack blocks handoff")
    set_fire(engine, [-75.0, 6.9, 4.4])
    check(not sample(engine)[1]["pass"], "a fire in the north-east corner counts")
    engine.e.fireAt = engine.lua.table()
    check(sample(engine)[1]["pass"], "extinguished: the bundle passes")
    set_fire(engine, [-84.0, 5.8, -1.0])
    check(not sample(engine)[1]["pass"] and engine.finish() is None, "a fire spreading back blocks handoff again")


def test_bonus():
    print("frustmarket: neighbour bonus")
    engine = site()
    window = engine.handle(SEAL)
    voxels = engine.e.entities[window].voxels
    finish_required(engine)
    result = engine.finish()
    check(result is not None and result.points == 14 and result.gained == 14, "a full first finish pays 14")
    check("best.frustmarket=14" in engine.reg(RECORD), "the best is saved for job 17")

    engine = site()
    finish_required(engine)
    engine.e.voxels[window] = int(voxels * 0.96)
    check(sample(engine)[2]["pass"], "a window with one cracked pane (96% of its voxels) still counts")
    start_pos = list(engine.e.entities[window].pos.values())
    engine.e.entities[window].pos = engine.lua.table_from([start_pos[0] + 0.3, start_pos[1], start_pos[2]])
    engine.e.voxels[window] = voxels
    awards = sample(engine)
    check(not awards[2]["pass"] and awards[1]["pass"] and shared(engine).requiredLost is False,
          "an intact window knocked 0.3 m loses only the bonus")
    engine.e.entities[window].pos = engine.lua.table_from(start_pos)
    engine.e.voxels[window] = int(voxels * 0.5)
    awards = sample(engine)
    check(not awards[2]["pass"] and awards[1]["pass"] and shared(engine).requiredLost is False,
          "a smashed window loses only the bonus")
    result = engine.finish()
    check(result is not None and result.points == 10 and result.gained == 10, "a required-only finish pays 10")
    check("best.frustmarket=10" in engine.reg(RECORD), "the required best is saved")

    replay = site(dict(engine.e.reg.items()))
    finish_required(replay)
    result = replay.finish()
    check(result is not None and result.points == 14 and result.gained == 4, "a full replay pays only the 4 gained")


def test_coop_stock():
    print("frustmarket: co-op cabinet")
    engine = site(multiplayer=True, players=(1, 2))
    engine.tick()
    check(shared(engine).jobError is None, "job 17 loads in co-op")

    def stock(tool):
        return (engine.e.ammo["1:" + tool] or 0) + (engine.e.ammo["2:" + tool] or 0)

    fuel, wires = stock("blowtorch"), stock("wire")
    check(fuel == 20 and wires == 6, "the crew shares one stock of 20 fuel and 6 wires (%s, %s)" % (fuel, wires))
    engine.e.aim[2] = engine.handle("dc_market_supply")
    engine.press(2, "interact")
    engine.tick()
    check(stock("blowtorch") - fuel == 20 and stock("wire") - wires == 6,
          "the cabinet adds 20 fuel and 6 wires once for the crew")


def run():
    test_layout()
    test_briefing_and_load()
    test_required_blocks_handoff()
    test_fire()
    test_bonus()
    test_coop_stock()
