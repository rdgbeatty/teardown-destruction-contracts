"""Job 6 · cullbus (Keep the bus running, Cullington): offline tests.

Run: python3 tools/test_career.py cullbus
"""

import os
import xml.etree.ElementTree as ET

import harness
import stock_tags
from harness import occupy_footprint, set_footprint_share, Engine, RECORD, check, office, start

LAYER = "cullbus-site.xml"
SITE = os.path.join(harness.MOD, LAYER)

# Job 6 opens on the required route: 2 + 3 + 4 + 4 + 5 = 18 points.
MIN_RECORD = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;best.mallaisle=5;"
              "mail.marinaclearance=1;mail.beachshade=1;mail.leeboatslot=1;mail.villaglass=1;mail.mallaisle=1")

# The stock seals are tagged on official map geometry by tools/scenes/cullbus.py,
# not in the job layer; harness.Engine adds their stand-ins (tools/stock_tags.py).
STOCK_SEALS = stock_tags.STOCK[LAYER]

# Stock geometry the job measures (world boxes; see the comment in cullbus-site.xml).
PAD = ([-41.8, 11.8, -16.1], [-36.8, 12.5, -1.2])
SHELTER = ([-41.71, 12.5, -16.2], [-37.82, 16.07, -8.1])
FRONT_SUPPORTS = [([-38.5, 12.5, -16.0], [-38.2, 16.0, -15.7]), ([-38.5, 12.5, -8.6], [-38.2, 16.0, -8.3])]
SLAB = ([-46.1, 12.1, 1.2], [-38.0, 12.5, 14.2])
GARAGE_WALLS = ([-46.0, 12.5, 1.3], [-38.1, 16.3, 14.1])
GARAGE_RIDGE = 17.7
# Beige house fence (#1269): the south run #1271 carries the side gate; the
# west return #1272 and the east run #1270 are the bonus seals.
GATE_RUN = ([-54.9, 11.9, 1.1], [-46.0, 14.3, 1.5])
WEST_RETURN = ([-55.1, 11.9, 1.2], [-54.7, 14.3, 10.1])
EAST_RUN = ([-38.3, 11.9, 14.2], [-37.9, 14.3, 21.0])
GATE_GRADE = 12.5  # the brief's grade at the gate; unconfirmed offline (A310)
FENCE_TOP = GATE_RUN[1][1]


def prime_footprint(engine, cleared):
    """Sets the cleared share of the garage slab. Before the job starts, every
    column is occupied so the whole grid is the load baseline."""
    if engine.lua.globals().server.targets is None:
        occupy_footprint(engine, "dc_cullbus_lot_footprint")
    else:
        set_footprint_share(engine, "dc_cullbus_lot_footprint", cleared)


def site(registry=None, multiplayer=False, players=(0,), cleared=0.0):
    """The cullbus job with its starting geometry: the stock shelter's roof
    stands 3.6 m above the pad, the garage ridge 5.2 m above its slab, the
    two front supports block the strip's end cells and the standing fence run
    #1271 blocks both side gate cells."""
    engine = Engine({RECORD: MIN_RECORD} if registry is None else registry, [LAYER], "cullbus",
                    multiplayer, players)
    engine.load("career.lua")
    engine.e.occupied[engine.handle("dc_cullbus_shelter_zone")] = 16.1
    engine.e.occupied[engine.handle("dc_cullbus_garage_zone")] = GARAGE_RIDGE
    strip = cells(engine)
    engine.e.occupied[strip[0]] = 15.0
    engine.e.occupied[strip[3]] = 15.0
    for cell in gate(engine):
        engine.e.occupied[cell] = FENCE_TOP
    prime_footprint(engine, cleared)
    start(engine)
    return engine


def ordered(engine, tag):
    return sorted(engine.handles(tag), key=lambda h: int(engine.e.entities[h].tags[tag]))


def cells(engine):
    return ordered(engine, "dc_cullbus_strip")


def gate(engine):
    return ordered(engine, "dc_cullbus_gate")


def finish_required(engine):
    """The required work done: shelter and garage down to 0.4 m, strip and
    side gate clear, sign intact."""
    engine.e.occupied[engine.handle("dc_cullbus_shelter_zone")] = 12.9
    engine.e.occupied[engine.handle("dc_cullbus_garage_zone")] = 12.9
    for cell in cells(engine) + gate(engine):
        engine.e.occupied[cell] = None
        engine.e.loose[cell] = None


def fence_seal(engine, west):
    """The west return #1272 (west=True) or the east run #1270, by position."""
    for handle in engine.handles("dc_cullbus_fence"):
        if (engine.e.entities[handle].pos[1] < -50) == west:
            return handle
    raise KeyError("fence seal")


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

    # The side gate: two cells tiled along Z through the middle of fence run
    # #1271, 3 m wide, from 0.1 m above grade to 2.2 m above it.
    gate_cells = sorted(tagged("dc_cullbus_gate"), key=lambda e: int(e["tags"]["dc_cullbus_gate"]))
    check(len(gate_cells) == 2, "the side gate has two cells")
    check(all(abs(c["upper"][0] - c["lower"][0] - 3.0) < 1e-6 for c in gate_cells), "every gate cell is 3 m wide")
    check(all(abs(c["lower"][0] - gate_cells[0]["lower"][0]) < 1e-6 and
              abs(c["upper"][0] - gate_cells[0]["upper"][0]) < 1e-6 for c in gate_cells),
          "the gate cells span the same X")
    check(abs(gate_cells[0]["upper"][2] - gate_cells[1]["lower"][2]) < 1e-6 and
          gate_cells[0]["lower"][2] < gate_cells[1]["lower"][2], "the gate cells are contiguous along Z, south first")
    check(all(abs(c["lower"][1] - (GATE_GRADE + 0.1)) < 1e-6 for c in gate_cells),
          "the gate cells start 0.1 m above the brief's grade")
    check(all(abs(c["upper"][1] - GATE_GRADE - 2.2) < 1e-6 for c in gate_cells),
          "the gate cells reach 2.2 m above grade (y 14.7)")
    check(gate_cells[0]["lower"][2] < GATE_RUN[0][2] and gate_cells[-1]["upper"][2] > GATE_RUN[1][2],
          "the gate cells pass right through the fence's thickness")
    check(all(overlaps(GATE_RUN[0], GATE_RUN[1], c["lower"], c["upper"]) for c in gate_cells),
          "the standing fence run #1271 blocks every gate cell at dispatch")
    west_end = gate_cells[0]["lower"][0] - GATE_RUN[0][0]
    east_end = GATE_RUN[1][0] - gate_cells[0]["upper"][0]
    check(west_end >= 2.5 - 1e-6 and east_end >= 2.5 - 1e-6,
          "the gate leaves at least 2.5 m of fence at each end (%.1f m west, %.1f m east)" % (west_end, east_end))
    check(not overlaps(WEST_RETURN[0], WEST_RETURN[1], gate_cells[0]["lower"], gate_cells[-1]["upper"]) and
          not overlaps(EAST_RUN[0], EAST_RUN[1], gate_cells[0]["lower"], gate_cells[-1]["upper"]),
          "neither side fence reaches into the gate")
    check(not any(overlaps(c["lower"], c["upper"], v["lower"], v["upper"])
                  for c in gate_cells for v in [zone, garage] + footprint + strip),
          "the gate cells overlap no other work volume")

    # The paint marks the strip and lies below its cells.
    boxes = layer_boxes()
    paint = [b for b in boxes if b["group"] == "Boarding strip paint"]
    check(len(paint) == 4 and all(b["upper"][1] <= strip[0]["lower"][1] + 1e-6 for b in paint),
          "the strip paint lies below the gauge cells")
    check(abs(min(b["lower"][2] for b in paint) - strip[0]["lower"][2]) < 1e-6 and
          abs(max(b["upper"][2] for b in paint) - strip[-1]["upper"][2]) < 1e-6, "the paint spans the strip")
    # The gate paint: stripes on both faces of the fence, just outside each end of the gate.
    gate_paint = [b for b in boxes if b["group"] == "Side gate paint"]
    check(len(gate_paint) == 4, "four gate paint stripes")
    check(not any(overlaps(b["lower"], b["upper"], c["lower"], c["upper"]) for b in gate_paint for c in gate_cells),
          "the gate paint stays out of the gate cells")
    check(all(abs(b["upper"][2] - GATE_RUN[0][2]) < 1e-6 or abs(b["lower"][2] - GATE_RUN[1][2]) < 1e-6
              for b in gate_paint), "the gate paint sits on the fence faces")
    check(sorted({round(b["upper"][0], 3) for b in gate_paint} | {round(b["lower"][0], 3) for b in gate_paint}) ==
          [round(gate_cells[0]["lower"][0] - 0.2, 3), round(gate_cells[0]["lower"][0] - 0.1, 3),
           round(gate_cells[0]["upper"][0] + 0.1, 3), round(gate_cells[0]["upper"][0] + 0.2, 3)],
          "the gate paint marks both ends of the gate, 0.1 m outside it")
    # Voxboxes directly under the root group are the fuel cabinet's.
    check(all(b["group"] in ("Boarding strip paint", "Side gate paint", "Keep the bus running", "Career Co-op arrival")
              for b in boxes),
          "the layer builds nothing but the paint, the cabinet and the abort post")

    # Seals stay outside every measured volume.
    volumes = [zone, garage] + footprint + strip + gate_cells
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
        fence_lines = {key: [line for line in lines if pattern in line] for key, pattern in (
            ("gate", 'pos="-13.0 0.0 4.9" '), ("west", 'pos="-13.3 0.0 13.6" '),
            ("east", 'pos="6.5 -0.0 -2.8" '))}
        check(all(len(found) == 1 for found in fence_lines.values()), "the built scene keeps all three fence runs")
        check("dc_cullbus_fence" not in fence_lines["gate"][0], "the gate run #1271 is not sealed")
        check("dc_cullbus_fence" in fence_lines["west"][0] and "dc_cullbus_fence" in fence_lines["east"][0],
              "the west return #1272 and the east run #1270 carry the fence seals")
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
    check("Open Side gate 3.0 × 2.2 m" in texts, "the briefing lists the side gate")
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
    check("Side gate  •  2 of 2 sections blocked" in texts, "the HUD shows the fence across the side gate")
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
    check(any(m.text == "Side gate blocked" and not m["pass"] for m in markers), "a marker lights the closed side gate")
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

    # Only the new work left standing: the fence still closes the north gate cell.
    finish_required(engine)
    side = gate(engine)
    engine.e.occupied[side[1]] = FENCE_TOP
    check(submit(engine) is None, "the fence still standing in the gate blocks the handoff on its own")
    awards = sample(engine)
    check(not awards[1]["pass"] and all(awards[1].conditions[i]["pass"] for i in (1, 2, 3, 5)),
          "everything else in the required bundle is green")
    check(awards[1].conditions[4].text == "1 of 2 sections blocked", "the HUD counts the blocked gate section")
    check(shared(engine).requiredLost is False, "a closed gate is not a permanent loss")
    marker = [m for m in shared(engine).markers.values() if m.text == "Side gate blocked"]
    check(len(marker) == 1 and abs(marker[0].pos[3] - 1.6) < 1e-6, "the marker lights the blocked north gate cell")

    # And the gate alone is not enough: open gate, standing shelter.
    finish_required(engine)
    engine.e.occupied[shelter] = 16.1
    awards = sample(engine)
    check(awards[1].conditions[4]["pass"] and not awards[1]["pass"], "an open gate alone does not pass the bundle")
    check(submit(engine) is None, "an open gate alone does not open the handoff")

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
    check(not awards[1]["pass"] and awards[1].conditions[5].text == "0 / 1 intact", "a 10% loss loses the sign")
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

    # A side fence knocked over costs the bonus too, each on its own.
    fence = engine.handles("dc_cullbus_fence")
    check(len(fence) == 2, "two fence runs are sealed")
    west = fence_seal(engine, west=True)
    check(abs(engine.e.entities[west].pos[1] - WEST_RETURN[1][0]) < 1e-6,
          "the west fence seal is the return #1272, not the gate run")
    engine.e.entities[west].pos = engine.lua.table_from([-54.7, 11.9, 2.1])
    check(not sample(engine)[2]["pass"], "the west return pushed 0.9 m fails the bonus")
    engine.e.entities[west].pos = engine.lua.table_from([-54.7, 11.9, 1.2])
    east = fence_seal(engine, west=False)
    engine.e.voxels[east] = int(engine.e.entities[east].voxels * 0.9)
    awards = sample(engine)
    check(not awards[2]["pass"] and shared(engine).requiredLost is False,
          "a broken east run fails only the bonus")
    engine.e.voxels[east] = None
    check(sample(engine)[2]["pass"], "both side fences intact again: the bonus passes")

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


def test_gate_reblock():
    print("cullbus: side gate, re-blocked after a pass")
    engine = site()
    south, north = gate(engine)
    floor = engine.e.entities[south].lower[2]
    check(abs(floor - (GATE_GRADE + 0.1)) < 1e-6, "the gate floor is y 12.6")

    finish_required(engine)
    awards = sample(engine)
    check(awards[1]["pass"] and awards[1].conditions[4].text == "Open", "the cut gate reads Open and the bundle passes")
    check(awards[2].conditions[3].text == "2 / 2 intact",
          "cutting the gate run leaves both side fence seals intact")

    # The garage roof slides into the gap after the pass: a light heap 0.4 m
    # above the gate floor is above the 0.3 m rubble allowance.
    engine.e.loose[south] = floor + 0.4
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[4].text == "1 of 2 sections blocked",
          "a heap dropped in the open gate blocks it again")
    check(submit(engine) is None, "the re-blocked gate refuses the handoff")
    check(shared(engine).requiredLost is False, "a re-blocked gate can still be cleared")

    # Scraps below the allowance are forgiven.
    engine.e.loose[south] = floor + 0.2
    check(sample(engine)[1]["pass"], "scraps 0.2 m deep in the gate are forgiven")

    # A heavy piece the demolition filter sees blocks however low it lies.
    engine.e.loose[south] = None
    engine.e.occupied[north] = floor + 0.1
    check(sample(engine)[1].conditions[4].text == "1 of 2 sections blocked", "a heavy piece in the gate blocks it")

    # A roof section across both cells.
    engine.e.occupied[south] = floor + 0.8
    engine.e.occupied[north] = floor + 0.8
    check(sample(engine)[1].conditions[4].text == "2 of 2 sections blocked", "a fallen roof section closes both cells")

    # Cleared again: the handoff opens and pays the required 5.
    finish_required(engine)
    result = submit(engine)
    check(result is not None and result.points == 5, "clearing the gate again opens the handoff (pays 5)")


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
    test_gate_reblock()
    test_coop_stock()
