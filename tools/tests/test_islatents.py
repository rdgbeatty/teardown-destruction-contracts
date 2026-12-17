"""Job 10 · islatents (Under one roof, Isla Estocastica): offline tests.

Run: python3 tools/test_career.py islatents

Mocked: occupancy of the fly, drum and lab volumes, the refiner stand-in's pose
and voxels (tools/stock_tags.py), and fires. Nothing here models collapse,
burning, the refiner's stock `explosive` tag or footing on the island.

Fire stub (A152, as A110 in test_kind_fire_circuit.py): fires are points and
QueryAabbFireCount counts the points inside the queried box, so the fire box's
bounds are tested, not only the count.
"""

import os
import re

import harness
import stock_tags
from harness import Engine, RECORD, briefing_lines, check, occupy_footprint, set_footprint_share, start
from stock_layout import check_layer, inside, overlaps

LAYER = "islatents-site.xml"
REFINER = "dc_tents_refiner"
# Job 10 opens after fruststage on the required route: 35 + 7 = 42 points.
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7")

DECK = 3.8
FLY_LIMIT, DRUM_LIMIT = 2.55, 0.45
RIDGE = 8.4  # end posts #1990 and siblings; the roof ridge is 8.2
# World boxes from docs/maps/islaestocastica.md#islatents.
ROOF_HALVES = ([-110.0, 5.8, 22.7], [-96.6, 8.2, 31.7])         # #1985 + #2030
UPRIGHT_DRUMS = ([-103.3, 3.8, 23.22], [-97.54, 5.4, 25.21])     # #1959 #1960 #1961 #1964
LAB_TABLES = ([-105.2, 3.8, 26.2], [-98.0, 4.7, 28.2])           # #1953..#1958
LAB_CONTAINER = ([-99.61, 3.8, 28.76], [-97.48, 5.6, 30.56])     # #1973
REFINER_BOX = ([-109.6, 3.8, 25.15], [-106.4, 5.8, 29.25])       # #1983
PROPANE = [-103.85, 3.0, 20.37]  # stock explosive gas tank south of the tent, outside the paint

FIRE_STUBS = """
-- A152 stand-in: fires are points; the count is per queried box.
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
    """Dispatch state: the fly stands to the end posts, the drums stand 1.6 m,
    every lab column is occupied."""
    engine = Engine({RECORD: CAREER} if registry is None else registry, [LAYER], "islatents",
                    multiplayer, players, extra_lua=FIRE_STUBS)
    engine.load("career.lua")
    engine.e.occupied[engine.handle("dc_tents_fly")] = RIDGE
    engine.e.occupied[engine.handle("dc_tents_drums")] = 5.4
    occupy_footprint(engine, "dc_tents_lab")
    start(engine)
    return engine


def finish_required(engine):
    """Fly and drums exactly at their limits, 90% of the lab clear, no fire."""
    engine.e.occupied[engine.handle("dc_tents_fly")] = DECK + FLY_LIMIT
    engine.e.occupied[engine.handle("dc_tents_drums")] = DECK + DRUM_LIMIT
    set_footprint_share(engine, "dc_tents_lab", 0.9)
    engine.e.fireAt = engine.lua.table()


def set_fire(engine, *points):
    engine.e.fireAt = engine.lua.table_from([engine.lua.table_from(p) for p in points])


def test_layout():
    print("islatents: job layer and scene")
    stand_in = [s for s in stock_tags.STOCK.get(LAYER, []) if REFINER in s["tags"]]
    check(len(stand_in) == 1, "tools/stock_tags.py lists the refiner stand-in for %s" % LAYER)

    # The refiner deliberately stands under the fly and inside the fire box,
    # so the shared seal-outside-volumes check runs without it; its own checks follow.
    saved = stock_tags.STOCK.get(LAYER)
    stock_tags.STOCK[LAYER] = [s for s in saved or [] if REFINER not in s["tags"]]
    try:
        check_layer("islatents", LAYER, [
            ("dc_tents_fly", "dc_tents_fly_ground", FLY_LIMIT, ROOF_HALVES),
            ("dc_tents_drums", "dc_tents_drums_ground", DRUM_LIMIT, UPRIGHT_DRUMS),
        ], ["dc_abort unbreakable", "dc_tents_supply unbreakable"])
    finally:
        if saved is None:
            stock_tags.STOCK.pop(LAYER, None)
        else:
            stock_tags.STOCK[LAYER] = saved

    found = harness.parse_layer(os.path.join(harness.MOD, LAYER))

    def one(tag):
        return [e for e in found if tag in e["tags"]][0]

    fly, lab, drums, fire = (one("dc_tents_" + t) for t in ("fly", "lab", "drums", "fire"))
    lab_ground = one("dc_tents_lab_ground")["pos"]
    check(abs(lab["upper"][1] - 6.35) < 1e-6 and 0 < lab["lower"][1] - DECK <= 0.1 + 1e-6,
          "the lab survey runs from just above the deck to the 6.35 m cap")
    check(abs(lab_ground[1] - DECK) < 1e-6 and inside(lab_ground, lab_ground, lab["lower"], lab["upper"], (0, 2)),
          "the lab ground marker sits on the deck inside the lab")
    for box, name in ((LAB_TABLES, "tables"), (LAB_CONTAINER, "white container #1973")):
        check(inside(box[0], box[1], lab["lower"], [lab["upper"][0], 99, lab["upper"][2]], (0, 2)),
              "the lab holds the %s" % name)
    check(inside(lab["lower"], lab["upper"], fly["lower"], fly["upper"], (0, 2)) and
          inside(drums["lower"], drums["upper"], fly["lower"], fly["upper"], (0, 2)),
          "the lab and drum strip lie under the fly")
    check(not overlaps(lab["lower"], lab["upper"], drums["lower"], drums["upper"]),
          "the lab and drum strip do not overlap")
    check(all(abs(fire[k][i] - fly[k][i]) < 1e-6 for k in ("lower", "upper") for i in (0, 2))
          and abs(fire["upper"][1] - fly["upper"][1]) < 1e-6 and fire["lower"][1] < DECK - 0.4,
          "one fire box on the fly's prism, reaching down through the deck planks")
    check(len([e for e in found if "dc_tents_fire" in e["tags"]]) == 1, "exactly one fire box")

    # The refiner: inside the fly and fire boxes, below the fly limit, outside lab and drums.
    low, high = REFINER_BOX
    check(high[1] < DECK + FLY_LIMIT, "the refiner (top %.1f) stays below the fly limit plane" % high[1])
    check(not overlaps(low, high, lab["lower"], lab["upper"]) and not overlaps(low, high, drums["lower"], drums["upper"]),
          "the refiner is outside the lab and drum volumes")
    check(inside(low, high, fire["lower"], fire["upper"]), "a fire at the refiner counts in the fire box")
    check(not inside(PROPANE, PROPANE, fire["lower"], fire["upper"]), "the stock propane tanks are outside the fire box")
    if stand_in:
        corner = stand_in[0]["pos"]
        check(inside(corner, corner, low, high), "the stand-in sits on the refiner")
    cabinet = one("dc_tents_supply")["pos"]
    check(not any(inside(cabinet, cabinet, v["lower"], v["upper"], (0, 2)) for v in (fly, fire)),
          "the deck cabinet stands off the deck, outside the work volumes")

    import career_scene
    spec = career_scene.load_specs()["islatents.xml"]
    appended = [line for e in spec["edits"] if "append" in e for line in e["append"]]
    check(any("MOD/%s" % LAYER in line for line in appended) and
          any('param0="scene=islatents"' in line for line in appended), "the scene loads the layer and the controller")
    check(any('<spawnpoint name="Field lab deck edge" pos="-93.6 3.2 24"' in line for line in appended),
          "the arrival is off the east deck edge")
    removed = [e["remove_block"] for e in spec["edits"] if "remove_block" in e]
    check(all("multiplayer" in r for r in removed), "the scene removes no stock structure (%s)" % removed)
    check(sorted({e["tags"] for e in spec["edits"] if "tag" in e}) == [REFINER], "the scene tags only the refiner")
    if os.path.isfile(os.path.join(harness.MOD, "maps", spec["namespace"], "main.xml")):
        lines = career_scene.build(spec, write=False)
        tagged = [line for line in lines if re.search(r'\btags="[^"]*\b%s\b' % REFINER, line)]
        check(len(tagged) == 1 and 'object="lab_refiner_tanks"' in tagged[0] and "explosive" in tagged[0],
              "the built scene tags the one refiner and keeps its explosive tag")
        check(not any(re.search(r'file="(sandbox|main)\.lua"', line) for line in lines),
              "the built scene drops sandbox.lua and main.lua")
        check(not any('<spawnpoint name="spawn" pos="183.0' in line for line in lines), "the stock spawn is gone")
        check(sum('object="B_Roof_Green"' in line and 'size="134 24 45"' in line for line in lines) >= 2,
              "the built scene keeps both tent roof halves")
    else:
        print("  (maps/%s not imported: built-scene checks skipped)" % spec["namespace"])


def test_briefing_and_load():
    print("islatents: briefing, load, kit")
    engine = site()
    check(shared(engine).jobError is None, "job 10 loads at 42 points (%s)" % shared(engine).jobError)
    lines = briefing_lines(engine, "islatents")
    for text in ("Lower Tent fly to 2.55 m", "Lower Drum strip to 0.45 m", "Put out all fires: Tent",
                 "Keep the Refiner tanks intact"):
        check(text in lines, "the briefing says %r" % text)
    points = engine.lua.eval("_T.contracts.islatents")
    check(sum(a.points for a in points.awards.values() if a.required) == 7 and
          sum(a.points for a in points.awards.values() if not a.required) == 3, "awards keep the 7 + 3 budget")
    check(len(harness.footprint_columns(engine, "dc_tents_lab")) > 0, "the lab grid is generated")
    engine.tick()
    tools = engine.e.tools
    check(all(tools["0:" + t] is True for t in ("sledge", "blowtorch", "shotgun", "plank", "pipebomb", "gun", "bomb")),
          "42 points give the earned kit through bombs")
    check(engine.e.ammo["0:blowtorch"] == 20 and engine.e.ammo["0:pipebomb"] == 6, "stock 20 fuel and 6 pipe bombs")
    supplies = list(shared(engine).supplies.values())
    check(any(s.startswith("Deck cabinet: 10 fuel, 2 ") for s in supplies), "the HUD lists the deck cabinet (%s)" % supplies)
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[4]["pass"], "dispatch: work outstanding, no fire")
    check(awards[2]["pass"], "dispatch: the refiner is intact")
    check(engine.finish() is None, "the standing tent blocks handoff")


def test_required_blocks_handoff():
    print("islatents: each required row blocks on its own")
    engine = site()
    fly, drums = engine.handle("dc_tents_fly"), engine.handle("dc_tents_drums")
    for handle, top, name in ((fly, DECK + FLY_LIMIT + 0.01, "a roof sheet 1 cm above the fly limit"),
                              (drums, DECK + DRUM_LIMIT + 0.01, "a drum 1 cm above the strip limit")):
        finish_required(engine)
        engine.e.occupied[handle] = top
        check(engine.finish() is None, name + " blocks handoff")
    finish_required(engine)
    set_footprint_share(engine, "dc_tents_lab", 0.89)
    check(engine.finish() is None, "89% of the lab blocks handoff")
    finish_required(engine)
    set_fire(engine, [-104.0, 3.75, 27.0])
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[4].text == "1 burning", "a burning deck plank shows")
    check(engine.finish() is None, "a fire under the tent blocks handoff")

    # Fresh obstruction after a pass: the second roof half slides back over the drums.
    finish_required(engine)
    check(sample(engine)[1]["pass"], "the required bundle passes")
    engine.e.occupied[drums] = DECK + 0.9
    check(not sample(engine)[1]["pass"] and engine.finish() is None, "a heap dropped back on the drums blocks again")
    check(shared(engine).requiredLost is False, "a re-blocked strip is not a permanent loss")


def test_fire():
    print("islatents: fire box")
    engine = site()
    finish_required(engine)
    set_fire(engine, PROPANE)
    check(sample(engine)[1]["pass"], "a fire at the propane tanks outside the tent does not count")
    set_fire(engine, [-108.0, 5.0, 27.2])
    check(not sample(engine)[1]["pass"], "a fire at the refiner counts")
    set_fire(engine, [-96.3, 8.3, 31.7])
    check(not sample(engine)[1]["pass"], "a fire in the roof's north-east corner counts")
    engine.e.fireAt = engine.lua.table()
    check(sample(engine)[1]["pass"], "extinguished: the bundle passes")
    set_fire(engine, [-100.0, 4.0, 24.0])
    check(not sample(engine)[1]["pass"] and engine.finish() is None, "a fire spreading back blocks handoff again")


def test_bonus():
    print("islatents: cold shutdown bonus")
    engine = site()
    refiner = engine.handle(REFINER)
    voxels = engine.e.entities[refiner].voxels
    finish_required(engine)
    engine.e.voxels[refiner] = int(voxels * 0.96)
    check(sample(engine)[2]["pass"], "a 4% chip keeps the refiner")
    start_pos = list(engine.e.entities[refiner].pos.values())
    engine.e.entities[refiner].pos = engine.lua.table_from([start_pos[0] + 0.3, start_pos[1], start_pos[2]])
    awards = sample(engine)
    check(not awards[2]["pass"] and awards[1]["pass"], "an intact refiner shoved 0.3 m loses only the bonus")
    engine.e.entities[refiner].pos = engine.lua.table_from(start_pos)
    engine.e.voxels[refiner] = int(voxels * 0.5)
    awards = sample(engine)
    check(not awards[2]["pass"] and shared(engine).requiredLost is False, "a blown refiner loses only the bonus")
    result = engine.finish()
    check(result is not None and result.points == 7 and result.gained == 7, "a required-only finish pays 7")
    check("best.islatents=7" in engine.reg(RECORD), "the best is saved for job 10")

    replay = site(dict(engine.e.reg.items()))
    finish_required(replay)
    result = replay.finish()
    check(result is not None and result.points == 10 and result.gained == 3, "a full replay pays only the 3 gained")


def test_coop_stock():
    print("islatents: co-op cabinet")
    engine = site(multiplayer=True, players=(1, 2))
    engine.tick()
    check(shared(engine).jobError is None, "job 10 loads in co-op")

    def stock(tool):
        return (engine.e.ammo["1:" + tool] or 0) + (engine.e.ammo["2:" + tool] or 0)

    fuel, bombs = stock("blowtorch"), stock("pipebomb")
    check(fuel == 20 and bombs == 6, "the crew shares one stock of 20 fuel and 6 pipe bombs (%s, %s)" % (fuel, bombs))
    engine.e.aim[2] = engine.handle("dc_tents_supply")
    engine.press(2, "interact")
    engine.tick()
    check(stock("blowtorch") - fuel == 10 and stock("pipebomb") - bombs == 2,
          "the cabinet adds 10 fuel and 2 pipe bombs once for the crew")


def run():
    test_layout()
    test_briefing_and_load()
    test_required_blocks_handoff()
    test_fire()
    test_bonus()
    test_coop_stock()
