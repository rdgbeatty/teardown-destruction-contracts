"""Job 6 · cullbus (Keep the bus running, Cullington): offline tests.

Run: python3 tools/test_career.py cullbus
"""

import os
import xml.etree.ElementTree as ET

import harness
from harness import occupy_footprint, set_footprint_share, Engine, RECORD, check, office, start

LAYER = "cullbus-site.xml"
SITE = os.path.join(harness.MOD, LAYER)

# Job 6 opens on the required route: 2 + 3 + 4 + 4 + 5 = 18 points.
MIN_RECORD = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;best.mallaisle=5;"
              "mail.marinaclearance=1;mail.beachshade=1;mail.leeboatslot=1;mail.villaglass=1;mail.mallaisle=1")

# The stock seals are tagged on official map geometry by tools/scenes/cullbus.py,
# not in the job layer, and the maps are not committed. These stand-ins carry
# the same tags at the stock shapes' world corners (maptools.py tree cullington)
# so the mock engine finds them; `box` is the stock shape's world box.
STOCK_SEALS = [
    {"kind": "voxbox", "tags": {"dc_cullbus_sign": ""}, "pos": [-37.2, 12.3, -1.7], "voxels": 2 * 35 * 2,
     "box": ([-37.7, 12.3, -1.7], [-36.5, 17.0, -1.5])},       # sign pole, sign on top
    {"kind": "voxbox", "tags": {"dc_cullbus_pole": ""}, "pos": [-40.3, 12.3, 0.3], "voxels": 600,
     "box": ([-41.3, 12.3, 0.2], [-39.3, 19.3, 0.5])},         # electric_pole1.vox
    {"kind": "voxbox", "tags": {"dc_cullbus_fence": ""}, "pos": [-46.0, 11.9, 1.5], "voxels": 89 * 24 * 4,
     "box": ([-54.9, 11.9, 1.1], [-46.0, 14.3, 1.5])},         # south fence run
    {"kind": "voxbox", "tags": {"dc_cullbus_fence": ""}, "pos": [-38.3, 11.9, 21.0], "voxels": 68 * 24 * 4,
     "box": ([-38.3, 11.9, 14.2], [-37.9, 14.3, 21.0])},       # east fence run
]

# Stock geometry the job measures (world boxes; see the comment in cullbus-site.xml).
PAD = ([-41.8, 11.8, -16.1], [-36.8, 12.5, -1.2])
SHELTER = ([-41.71, 12.5, -16.2], [-37.82, 16.07, -8.1])
FRONT_SUPPORTS = [([-38.5, 12.5, -16.0], [-38.2, 16.0, -15.7]), ([-38.5, 12.5, -8.6], [-38.2, 16.0, -8.3])]
SLAB = ([-46.1, 12.1, 1.2], [-38.0, 12.5, 14.2])
GARAGE_WALLS = ([-46.0, 12.5, 1.3], [-38.1, 16.3, 14.1])
GARAGE_RIDGE = 17.7


def add_stock_seals(engine):
    for seal in STOCK_SEALS:
        entity = {key: value for key, value in seal.items() if key != "box"}
        engine.e.entities[len(engine.e.entities) + 1] = engine.to_lua(entity)


def prime_footprint(engine, cleared):
    """Sets the cleared share of the garage slab. Before the job starts, every
    column is occupied so the whole grid is the load baseline."""
    if engine.lua.globals().server.targets is None:
        occupy_footprint(engine, "dc_cullbus_lot_footprint")
    else:
        set_footprint_share(engine, "dc_cullbus_lot_footprint", cleared)


def site(registry=None, multiplayer=False, players=(0,), cleared=0.0):
    """The cullbus job with its starting geometry: the stock shelter's roof
    stands 3.6 m above the pad, the garage ridge 5.2 m above its slab, and the
    two front supports block the strip's end cells."""
    engine = Engine({RECORD: MIN_RECORD} if registry is None else registry, [LAYER], "cullbus",
                    multiplayer, players)
    add_stock_seals(engine)
    engine.load("career.lua")
    engine.e.occupied[engine.handle("dc_cullbus_shelter_zone")] = 16.1
    engine.e.occupied[engine.handle("dc_cullbus_garage_zone")] = GARAGE_RIDGE
    strip = cells(engine)
    engine.e.occupied[strip[0]] = 15.0
    engine.e.occupied[strip[3]] = 15.0
    prime_footprint(engine, cleared)
    start(engine)
    return engine


def cells(engine):
    return sorted(engine.handles("dc_cullbus_strip"), key=lambda h: int(engine.e.entities[h].tags["dc_cullbus_strip"]))


def finish_required(engine):
    """The required work done: shelter and garage down to 0.4 m, strip clear,
    sign intact."""
    engine.e.occupied[engine.handle("dc_cullbus_shelter_zone")] = 12.9
    engine.e.occupied[engine.handle("dc_cullbus_garage_zone")] = 12.9
    for cell in cells(engine):
        engine.e.occupied[cell] = None


def submit(engine):
    return engine.finish()


def shared(engine):
    return engine.lua.globals().shared


def sample(engine):
    """Runs one sampling step and returns the published award rows."""
    engine.lua.globals().server.tick(5.1)
    return shared(engine).awards


# ---------------------------------------------------------------------------
# Layout checks on the job layer itself (world coordinates, no rotations).
# harness.parse_layer only keeps tagged elements, so this local parser reads
# every voxbox with its world box, its name and the group it sits in.
# ---------------------------------------------------------------------------

def layer_boxes():
    boxes = []

    def walk(element, offset, group):
        position = [float(v) for v in element.get("pos", "0 0 0").split()]
        world = [offset[i] + position[i] for i in range(3)]
        if element.tag == "group":
            group = element.get("name")
        if element.tag == "voxbox":
            size = [int(v) * 0.1 for v in element.get("size").split()]
            boxes.append({"name": element.get("name"), "group": group, "tags": element.get("tags") or "",
                          "lower": world, "upper": [world[i] + size[i] for i in range(3)]})
        for child in element:
            walk(child, world, group)

    walk(ET.parse(SITE).getroot(), [0, 0, 0], None)
    return boxes


def overlaps(a_lower, a_upper, b_lower, b_upper, axes=(0, 1, 2), eps=1e-6):
    return all(a_lower[i] < b_upper[i] - eps and b_lower[i] < a_upper[i] - eps for i in axes)


def inside(lower, upper, box_lower, box_upper, axes=(0, 1, 2), eps=1e-6):
    return all(box_lower[i] - eps <= lower[i] and upper[i] <= box_upper[i] + eps for i in axes)


def test_layout():
    print("cullbus: job layer layout")
    entities = harness.parse_layer(SITE)

    def tagged(tag):
        return [e for e in entities if tag in e["tags"]]

    zone = tagged("dc_cullbus_shelter_zone")[0]
    garage = tagged("dc_cullbus_garage_zone")[0]
    footprint = tagged("dc_cullbus_lot_footprint")
    strip = sorted(tagged("dc_cullbus_strip"), key=lambda e: int(e["tags"]["dc_cullbus_strip"]))
    ground = tagged("dc_cullbus_ground")[0]["pos"]
    lot_ground = tagged("dc_cullbus_lot_ground")[0]["pos"]
    pad_top = PAD[1][1]
    slab_top = SLAB[1][1]

    # The shelter zone holds the whole stock shelter.
    check(abs(ground[1] - pad_top) < 1e-6, "the ground marker sits on the pad top (y 12.5)")
    check(inside(ground, ground, zone["lower"], zone["upper"], axes=(0, 2)), "the ground marker is inside the shelter zone")
    check(zone["lower"][1] <= pad_top + 0.6 < zone["upper"][1], "the 0.6 m limit lies inside the shelter zone")
    check(inside([SHELTER[0][0], zone["lower"][1], SHELTER[0][2]], SHELTER[1], zone["lower"], zone["upper"]),
          "the shelter zone holds the whole stock shelter")
    check(inside(zone["lower"], zone["upper"], [PAD[0][0], -99, -99], [99, 99, 99], axes=(0,)),
          "the shelter zone does not reach west of the pad")

    # The garage zone holds the garage and stops short of its neighbours.
    check(abs(lot_ground[1] - slab_top) < 1e-6, "the lot ground marker sits on the slab top (y 12.5)")
    check(inside(lot_ground, lot_ground, garage["lower"], garage["upper"], axes=(0, 2)),
          "the lot ground marker is inside the garage zone")
    check(garage["lower"][1] <= slab_top + 0.6 < garage["upper"][1], "the 0.6 m limit lies inside the garage zone")
    check(garage["upper"][1] > GARAGE_RIDGE + 0.1, "the garage zone reaches above the ridge")
    check(GARAGE_WALLS[0][0] - garage["lower"][0] > -0.1 and garage["upper"][0] >= GARAGE_WALLS[1][0]
          and garage["lower"][2] <= GARAGE_WALLS[0][2] and garage["upper"][2] >= GARAGE_WALLS[1][2],
          "the garage zone covers the walls (within 0.1 m of the west wall)")
    check(len(footprint) == 1 and inside(footprint[0]["lower"], footprint[0]["upper"], garage["lower"], garage["upper"]),
          "the slab footprint lies inside the garage zone")
    check(inside(footprint[0]["lower"], footprint[0]["upper"], SLAB[0], [SLAB[1][0], 99, SLAB[1][2]], axes=(0, 2)),
          "the slab footprint lies on the slab")
    check(inside(lot_ground, lot_ground, footprint[0]["lower"], footprint[0]["upper"], axes=(0, 2)),
          "the lot ground marker is inside the footprint")

    # The strip: four adjacent 2 m wide cells, 2.5 m headroom above the pad.
    check(len(strip) == 4, "the boarding strip has four cells")
    check(all(abs(c["upper"][0] - c["lower"][0] - 2.0) < 1e-6 for c in strip), "every strip cell is 2 m wide")
    check(all(abs(c["upper"][1] - pad_top - 2.5) < 1e-6 for c in strip), "every strip cell reaches 2.5 m above the pad")
    check(all(abs(strip[i]["upper"][2] - strip[i + 1]["lower"][2]) < 1e-6 for i in range(3)),
          "the strip cells are contiguous along the curb")
    check(all(c["lower"][1] - pad_top <= 0.15 + 1e-6 for c in strip), "the strip floor allowance is at most 0.15 m")
    curb = PAD[1][0]
    check(all(abs(c["upper"][0] - curb) < 1e-6 for c in strip), "the strip runs along the curb (x -36.8)")
    check(all(inside(c["lower"], c["lower"], PAD[0], PAD[1], axes=(0, 2)) and
              inside(c["upper"], c["upper"], PAD[0], PAD[1], axes=(0, 2)) for c in strip), "the strip lies on the pad")
    blocked = [any(overlaps(s[0], s[1], c["lower"], c["upper"]) for s in FRONT_SUPPORTS) for c in strip]
    check(blocked == [True, False, False, True], "the stock front supports start in the strip's end cells")

    # The paint marks the strip and lies below its cells.
    boxes = layer_boxes()
    paint = [b for b in boxes if b["group"] == "Boarding strip paint"]
    check(len(paint) == 4 and all(b["upper"][1] <= strip[0]["lower"][1] + 1e-6 for b in paint),
          "the strip paint lies below the gauge cells")
    check(abs(min(b["lower"][2] for b in paint) - strip[0]["lower"][2]) < 1e-6 and
          abs(max(b["upper"][2] for b in paint) - strip[-1]["upper"][2]) < 1e-6, "the paint spans the strip")
    # Voxboxes directly under the root group are the fuel cabinet's.
    check(all(b["group"] in ("Boarding strip paint", "Keep the bus running", "Career Co-op arrival") for b in boxes),
          "the layer builds nothing but the paint, the cabinet and the abort post")

    # Seals stay outside every measured volume.
    volumes = [zone, garage] + footprint + strip
    for seal in STOCK_SEALS:
        name = list(seal["tags"])[0]
        check(not any(overlaps(seal["box"][0], seal["box"][1], v["lower"], v["upper"]) for v in volumes),
              "%s is outside every work volume" % name)

    # Retained ground: abort post, spawns and cabinet are outside every volume.
    for tag in ("dc_abort", "dc_cullbus_fuel", "dc_spawn"):
        for entity in tagged(tag):
            point = entity["pos"]
            check(not any(inside(point, point, v["lower"], v["upper"], axes=(0, 2)) for v in volumes),
                  "%s at %s is outside the work volumes" % (tag, point))
    for entity in tagged("dc_spawn") + tagged("dc_abort"):
        check(inside(entity["pos"], entity["pos"], PAD[0], PAD[1], axes=(0, 2)), "%s stands on the pad" % entity["kind"])
    cabinet = tagged("dc_cullbus_fuel")[0]["pos"]
    check(cabinet[0] > -29.0 and cabinet[0] - curb > 8, "the fuel cabinet is across the street (x %.1f)" % cabinet[0])
    coop = [e for e in entities if "dc_spawn" in e["tags"]]
    check(len(coop) == 4, "four co-op spawn points")

    import career_scene
    spec = career_scene.load_specs()["cullbus.xml"]
    appended = [e for e in spec["edits"] if "append" in e][0]["append"]
    check(any('pos="-39.6 12.5 -2.6"' in line for line in appended), "the arrival spawn is on the pad, north of the work")
    check(any("MOD/cullbus-site.xml" in line for line in appended) and
          any('param0="scene=cullbus"' in line for line in appended), "the scene loads the job layer and the controller")
    check(all("multiplayer" in e["remove_block"] for e in spec["edits"] if "remove_block" in e),
          "the scene removes no stock structure (only the multiplayer group)")
    tagged_edits = {e["tags"]: e for e in spec["edits"] if "tag" in e}
    check(sorted(tagged_edits) == ["dc_cullbus_fence", "dc_cullbus_pole", "dc_cullbus_sign"],
          "the scene tags the sign, the power pole and the fence")
    if os.path.isfile(os.path.join(harness.MOD, "maps", "cullington", "main.xml")):
        lines = career_scene.build(spec, write=False)
        counts = {tag: sum('tags="%s"' % tag in line for line in lines) for tag in tagged_edits}
        check(counts == {"dc_cullbus_sign": 1, "dc_cullbus_pole": 1, "dc_cullbus_fence": 2},
              "the built scene carries one sign, one pole and two fence tags (%s)" % counts)
        check(sum('<voxbox name="corner support" pos="' in line and 'prop="true"' in line for line in lines) == 4,
              "the built scene keeps the four stock shelter supports")
    else:
        print("  (maps/cullington not imported: built-scene checks skipped)")


def test_briefing():
    print("cullbus: inbox and briefing")
    hq = office({RECORD: MIN_RECORD})
    count = hq.reg("level.democareer.office.mail.count")
    check(hq.reg("level.democareer.office.mail.%d" % count) == "cullbus", "an 18-point career opens job 6")
    hq.e.screen = 2
    hq.e.reg["level.democareer.office.request"] = "read:cullbus"
    hq.tick()
    hq.e.reg["level.democareer.office.request"] = "launch:cullbus"
    hq.tick()
    started = hq.e.started
    check(started is not None and started[1] == "demolitioncareercullbus" and started[2] == "MOD/cullbus.xml",
          "launch starts the Cullington scene")
    term = Engine(dict(hq.e.reg.items()), [], None, screen=True)
    term.load("terminal.lua")
    term.e.uiScreen = 2
    term.e.screen = 2
    texts = term.draw()
    joined = "\n".join(texts)
    check("Keep the bus running" in joined, "the terminal lists job 6")
    check("Required  +5   Clear the stop and the lot" in texts, "the briefing shows the required bundle")
    check("Lower Shelter to 0.6 m" in texts, "the briefing lists the shelter height")
    check("Open Boarding strip 2.0 × 2.5 m" in texts, "the briefing lists the boarding strip")
    check("Lower Garage to 0.6 m" in texts, "the briefing lists the garage height")
    check("Keep the Bus stop sign intact" in texts, "the briefing lists the sign seal")
    check("Bonus  +2   Clean handover" in texts, "the briefing shows the bonus")


def test_load_kit_and_hud():
    print("cullbus: load, kit, HUD")
    engine = site()
    check(shared(engine).jobError is None, "job 6 loads without errors (%s)" % shared(engine).jobError)
    engine.tick()
    tools = engine.e.tools
    check(all(tools["0:" + t] is True for t in ("sledge", "spraycan", "extinguisher", "blowtorch", "shotgun", "plank")),
          "18 points give the sledge, spray can, extinguisher, blowtorch, shotgun and planks")
    check(tools["0:pipebomb"] is False, "pipe bombs stay locked below 20 points")
    ammo = engine.e.ammo
    check((ammo["0:blowtorch"], ammo["0:shotgun"], ammo["0:plank"]) == (20, 12, 8),
          "solo arrival carries the stock 20 fuel, 12 shells and 8 planks")
    texts = engine.draw()
    check("Required +5  Clear the stop and the lot" in texts, "the HUD heads the required bundle")
    check("Shelter  •  3.6 m high / 0.6 m limit" in texts, "the HUD shows the shelter height")
    check("Boarding strip  •  2 of 4 sections blocked" in texts, "the HUD shows the blocked strip")
    check("Garage  •  5.2 m high / 0.6 m limit" in texts, "the HUD shows the garage height")
    check("Bus stop sign  •  1 / 1 intact" in texts, "the HUD shows the sign seal")
    check("Fuel cabinet: 10 fuel" in texts, "the HUD lists the fuel cabinet")
    check("Finish every amber item. The job completes when all are green." in texts, "the HUD hint asks for the required work")
    markers = list(shared(engine).markers.values())
    sign = engine.e.entities[engine.handle("dc_cullbus_sign")].pos
    seal_marks = [m for m in markers if m.text == "Seal"]
    check(len(seal_marks) == 4, "four seal markers: the sign, the pole and two fence runs")
    check(any(abs(m.pos[2] - (sign[2] + 0.6)) < 1e-6 and abs(m.pos[3] - sign[3]) < 1e-6 for m in seal_marks),
          "a seal marker stands 0.6 m above the sign pole's corner")
    check(any(m.text == "Boarding strip blocked" for m in markers), "a marker lights the first blocked strip cell")
    check(any(m.text == "Shelter" and not m["pass"] for m in markers), "a marker stands over the unfinished shelter")
    check(any(m.text == "Garage" and not m["pass"] for m in markers), "a marker stands over the unfinished garage")


def test_cabinet():
    print("cullbus: fuel cabinet")
    engine = site()
    engine.tick()
    cabinet = engine.handle("dc_cullbus_fuel")
    engine.e.aim[0] = cabinet
    engine.press(0, "interact")
    engine.tick()
    check(engine.e.ammo["0:blowtorch"] == 20, "a full tank takes nothing from the cabinet")
    check("Fuel cabinet: 10 fuel" in list(shared(engine).supplies.values()), "the cabinet keeps its 10 fuel")
    engine.e.ammo["0:blowtorch"] = 4
    engine.press(0, "interact")
    engine.tick()
    check(engine.e.ammo["0:blowtorch"] == 14, "the cabinet tops up 10 fuel")
    check(list(shared(engine).supplies.values()) == [], "the empty cabinet leaves the HUD")
    engine.e.ammo["0:blowtorch"] = 0
    engine.press(0, "interact")
    engine.tick()
    check(engine.e.ammo["0:blowtorch"] == 0, "an empty cabinet gives no more fuel")


def test_required_blocks_handoff():
    print("cullbus: each required condition blocks the handoff")
    engine = site()
    shelter = engine.handle("dc_cullbus_shelter_zone")
    garage = engine.handle("dc_cullbus_garage_zone")
    strip = cells(engine)
    check(submit(engine) is None, "the standing shelter and garage block the handoff")

    finish_required(engine)
    engine.e.occupied[shelter] = 13.2  # 0.7 m of rubble left in the shelter
    check(submit(engine) is None, "rubble above 0.6 m in the shelter blocks the handoff")
    check(sample(engine)[1].conditions[1].text == "0.7 m high / 0.6 m limit", "the HUD shows 0.7 m left in the shelter")

    finish_required(engine)
    engine.e.occupied[strip[0]] = 12.8  # a support stub left in the south cell
    check(submit(engine) is None, "a stub left in the strip blocks the handoff")
    awards = sample(engine)
    check(awards[1].conditions[2].text == "1 of 4 sections blocked", "the HUD counts the blocked section")
    marker = [m for m in shared(engine).markers.values() if m.text == "Boarding strip blocked"]
    check(len(marker) == 1 and abs(marker[0].pos[3] - (-14.95)) < 1e-6, "the marker lights the blocked south cell")

    finish_required(engine)
    engine.e.occupied[garage] = 13.5  # a 1 m pile of the garage roof left
    check(submit(engine) is None, "a garage pile above 0.6 m blocks the handoff")
    check(sample(engine)[1].conditions[3].text == "1.0 m high / 0.6 m limit", "the HUD shows 1.0 m left in the garage")

    finish_required(engine)
    check(sample(engine)[1]["pass"], "the required bundle passes when done")
    texts = engine.draw()
    check("Required work done" in texts and any("Hold interact (E)" in t for t in texts),
          "the HUD offers the early finish once the required work is done")


def test_sign_loss():
    print("cullbus: losing the bus stop sign")
    engine = site()
    sign = engine.handle("dc_cullbus_sign")
    finish_required(engine)
    # A chipped pole: 96% of its voxels left still counts as intact.
    engine.e.voxels[sign] = int(engine.e.entities[sign].voxels * 0.96)
    check(sample(engine)[1]["pass"], "a 4% chip keeps the sign")
    engine.e.voxels[sign] = int(engine.e.entities[sign].voxels * 0.9)
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[4].text == "0 / 1 intact", "a 10% loss loses the sign")
    check(shared(engine).requiredLost is True, "a lost sign is a permanent required loss")
    texts = engine.draw()
    check("Bus stop sign was lost. Abandon from the pause menu and accept the job again." in texts,
          "the HUD names the lost sign and offers the retry")
    check(any(m.text == "Seal lost" for m in shared(engine).markers.values()), "the sign marker reads Seal lost")
    check(submit(engine) is None, "the handoff refuses a run without the sign")

    knocked = site()
    finish_required(knocked)
    pole = knocked.handle("dc_cullbus_sign")
    knocked.e.entities[pole].pos = knocked.lua.table_from([-37.4, 12.4, -1.2])  # knocked over by falling debris
    check(not sample(knocked)[1]["pass"], "a sign knocked off its base is lost")
    check(submit(knocked) is None, "a knocked-over sign blocks the handoff")


def test_bonus():
    print("cullbus: clean handover bonus")
    engine = site(cleared=0.0)
    check(shared(engine).jobError is None, "the bonus conditions load (%s)" % shared(engine).jobError)
    texts = engine.draw()
    check("Garage slab  •  0% clear / 90%" in texts, "the HUD shows the slab row")

    # The bonus can pass on its own, but alone it does not allow a handoff.
    prime_footprint(engine, 0.95)
    awards = sample(engine)
    check(awards[2]["pass"] and not awards[1]["pass"], "the bonus passes on its own")
    check(submit(engine) is None, "the bonus alone does not open the handoff")

    # A lost power pole costs the bonus but not the job.
    pole = engine.handle("dc_cullbus_pole")
    engine.e.voxels[pole] = int(engine.e.entities[pole].voxels * 0.5)
    awards = sample(engine)
    check(not awards[2]["pass"] and shared(engine).requiredLost is False, "a lost pole fails only the bonus")
    engine.e.voxels[pole] = None

    # A fence run knocked over costs the bonus too.
    fence = engine.handles("dc_cullbus_fence")
    check(len(fence) == 2, "two fence runs are sealed")
    engine.e.entities[fence[0]].pos = engine.lua.table_from([-46.0, 11.9, 2.4])
    check(not sample(engine)[2]["pass"], "a fence run pushed 0.9 m fails the bonus")
    engine.e.entities[fence[0]].pos = engine.lua.table_from([-46.0, 11.9, 1.5])

    # Required-only finish: 89% of the slab is not enough for the bonus.
    prime_footprint(engine, 0.89)
    finish_required(engine)
    result = submit(engine)
    check(result is not None and result.points == 5 and result.best == 5 and result.gained == 5,
          "a required-only finish pays exactly 5")
    check("best.cullbus=5" in engine.reg(RECORD), "the best is saved for job 6")
    engine.tick(300)
    check(engine.e.started[1] == "demolitioncareerhq", "the crew returns to headquarters")

    # Full replay: the bonus adds 2 on top of the saved best.
    replay = site(dict(engine.e.reg.items()), cleared=0.0)
    finish_required(replay)
    prime_footprint(replay, 0.9)
    result = submit(replay)
    check(result is not None and result.points == 7 and result.best == 7 and result.gained == 2,
          "a full-bonus replay pays 7 and raises the best by 2")


def test_coop_stock():
    print("cullbus: co-op locker and cabinet")
    engine = site(multiplayer=True, players=(1, 2))
    engine.tick()
    check(shared(engine).jobError is None, "job 6 loads in co-op")
    total = (engine.e.ammo["1:blowtorch"] or 0) + (engine.e.ammo["2:blowtorch"] or 0)
    check(total == 20, "the crew shares one 20-fuel stock without a locker (got %s)" % total)
    engine.e.aim[2] = engine.handle("dc_cullbus_fuel")
    engine.press(2, "interact")
    engine.tick()
    total = (engine.e.ammo["1:blowtorch"] or 0) + (engine.e.ammo["2:blowtorch"] or 0)
    check(total == 30, "the cabinet adds 10 fuel for the whole crew (got %s)" % total)


def run():
    test_layout()
    test_briefing()
    test_load_kit_and_hud()
    test_cabinet()
    test_required_blocks_handoff()
    test_sign_loss()
    test_bonus()
    test_coop_stock()
