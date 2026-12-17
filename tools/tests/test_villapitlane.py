"""Job 14 · villapitlane (The last lap, Villa Gordon): offline tests.

Run: python3 tools/test_career.py villapitlane

Coordinates are in the frame of Villa Gordon's "Everything" group, as the
layer's are: world (X, Y, Z) is (46.3 - X, Y + 19.3, 98.7 - Z) there. The
constants below are world values from docs/maps/villagordon.md#villapitlane.

Mocked: occupancy of the shelf zones and lane cells, and the race cars. The
cars are not in the layer (the scene spec tags stock car #3770 with an inline
edit), so the test adds them as vehicle entities and stubs the engine calls the
circuit kind needs, as tools/tests/test_kind_fire_circuit.py does:
  A112  FindVehicles, GetPlayerVehicle, IsVehicleInTrigger, GetVehicleBody
        (vehicle entities with a position, engine.driving[player])
  A113  GetBodyVelocity on a vehicle body (engine.velocity)
Nothing here models collapse, suspension, steering or turn space.
"""

import os

import harness
from harness import Engine, RECORD, briefing_lines, check, start
from stock_layout import check_layer, inside, overlaps

LAYER = "villapitlane-site.xml"
CAR = "dc_pit_car"
# Job 14 opens after leeoffice on the required route: 49 + 8 + 8 + 8 = 73 points.
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6;best.rockfishline=6;best.fruststage=7;"
          "best.islatents=7;best.quilezbypass=8;best.beachbar=8;best.leeoffice=8")

ROOT = (46.3, -19.3, 98.7)  # "Everything" group, yaw -180
FLOOR, PAD_TOP = 2.3, 2.4
LIMIT, RUBBLE = 0.4, 0.3


def w2l(p):
    return [ROOT[0] - p[0], p[1] - ROOT[1], ROOT[2] - p[2]]


def box_w2l(lower, upper):
    a, b = w2l(lower), w2l(upper)
    return [min(a[i], b[i]) for i in range(3)], [max(a[i], b[i]) for i in range(3)]


# World boxes, docs/maps/villagordon.md#villapitlane.
WEST_SHELVES = [([53.8, y, 118.4], [54.5, y + 0.1, 125.9]) for y in (3.5, 4.9, 6.3, 7.7)]  # #5100 #5121-#5123
EAST_SHELVES = [([74.1, y, 118.4], [74.8, y + 0.1, 125.9]) for y in (3.5, 4.9, 6.3, 7.7)]  # #5127-#5124
GEARBOX = ([53.98, 3.6, 119.84], [54.36, 4.1, 120.23])   # #5152
HELMET = ([74.22, 3.6, 118.97], [74.68, 4.3, 119.43])     # #5154
WEST_WALL = ([53.3, 2.3, 114.9], [53.7, 9.7, 126.7])      # #5097
EAST_WALL = ([74.9, 2.3, 114.9], [75.3, 9.7, 126.7])      # #5092
WEST_PAD = ([43.0, 2.3, 132.6], [53.2, 2.4, 141.9])       # #5105
EAST_PAD = ([58.9, 2.3, 132.6], [69.1, 2.4, 141.9])       # #5104
BACKDROP = ([59.4, 2.4, 116.7], [68.2, 6.3, 116.8])       # #5081
WEST_CAR = [48.6, PAD_TOP, 137.2]                          # #3770
EAST_CAR = [64.6, PAD_TOP, 137.2]                          # #3771
CAR_REACH = 2.5  # m from the car's origin: racingcar_red footprint, any heading
GATES = [(56, 130), (64, 120), (64, 129)]                  # brief: 5 x 3 m, Y 2.3..5.3
LANE = ([61.3, 2.3, 117.2], [66.3, 5.3, 132.3])
SHELF_TOP = w2l([0, 7.8, 0])[1]
GROUND = w2l([0, FLOOR, 0])[1]

STUBS = """
-- A112: vehicles are entities of kind "vehicle" with a pos; a vehicle is in a
-- trigger when its pos is; engine.driving[player] = vehicle handle.
engine.driving = {}
engine.velocity = {}
function FindVehicles(tag)
	local found = {}
	for h, e in pairs(engine.entities) do
		if e.kind == "vehicle" and not e.deleted and e.tags[tag] ~= nil then found[#found + 1] = h end
	end
	table.sort(found)
	return found
end
function GetPlayerVehicle(p) return engine.driving[p] or 0 end
function IsVehicleInTrigger(t, v) return IsPointInTrigger(t, engine.entities[v].pos) end
function GetVehicleBody(v) return v end
-- A113
function GetBodyVelocity(b) return engine.velocity[b] or { 0, 0, 0 } end
"""


def shared(engine):
    return engine.lua.globals().shared


def sample(engine):
    engine.lua.globals().server.tick(5.1)
    return shared(engine).awards


def add_car(engine, world, tagged):
    lua = engine.lua
    index = max(int(k) for k in engine.e.entities.keys()) + 1
    engine.e.entities[index] = lua.table_from({
        "kind": "vehicle", "pos": lua.table_from(w2l(world)),
        "tags": lua.table_from({CAR: ""} if tagged else {})})
    return index


def lane_cells(engine):
    return sorted(engine.handles("dc_pit_lane"), key=lambda h: int(engine.e.entities[h].tags["dc_pit_lane"]))


def site(registry=None, multiplayer=False, players=(0,)):
    """Dispatch: both shelf banks stand to the top shelf, the straight is open,
    the west car sits on the west pad and the east car on the east pad."""
    engine = Engine({RECORD: CAREER} if registry is None else registry, [LAYER], "villapitlane",
                    multiplayer, players, extra_lua=STUBS)
    west = add_car(engine, WEST_CAR, True)
    east = add_car(engine, EAST_CAR, False)
    engine.load("career.lua")
    for zone in ("dc_pit_west", "dc_pit_east"):
        engine.e.occupied[engine.handle(zone)] = SHELF_TOP
    start(engine)
    return engine, west, east


def finish_required(engine):
    """Both banks exactly at the limit, every lane cell empty."""
    for zone in ("dc_pit_west", "dc_pit_east"):
        engine.e.occupied[engine.handle(zone)] = GROUND + LIMIT
    for cell in lane_cells(engine):
        engine.e.occupied[cell] = None
        engine.e.loose[cell] = None


def drive(engine, car, world_xz, driver=0):
    x, z = world_xz
    engine.e.entities[car].pos = engine.lua.table_from(w2l([x, PAD_TOP + 0.3, z]))
    engine.e.driving = engine.lua.table()
    if driver is not None:
        engine.e.driving[driver] = car
    engine.tick()


def full_lap(engine, car):
    for gate in GATES:
        drive(engine, car, gate)
    drive(engine, car, (64.0, 137.2))
    engine.e.velocity[car] = engine.lua.table_from([0.1, 0, 0])


def test_layout():
    print("villapitlane: job layer")
    west_target = box_w2l(*GEARBOX)
    east_target = box_w2l(*HELMET)
    check_layer("villapitlane", LAYER, [
        ("dc_pit_west", "dc_pit_west_floor", LIMIT, west_target),
        ("dc_pit_east", "dc_pit_east_floor", LIMIT, east_target),
    ], ["dc_abort unbreakable", "dc_pit_supply unbreakable"])

    found = harness.parse_layer(os.path.join(harness.MOD, LAYER))

    def tagged(tag):
        return [e for e in found if tag in e["tags"]]

    for zone_tag, shelves, wall, side in (("dc_pit_west", WEST_SHELVES, WEST_WALL, "west"),
                                          ("dc_pit_east", EAST_SHELVES, EAST_WALL, "east")):
        zone = tagged(zone_tag)[0]
        check(all(overlaps(*box_w2l(*s), zone["lower"], zone["upper"]) for s in shelves),
              "all four %s shelf runs reach into %s" % (side, zone_tag))
        check(all(box_w2l(*s)[1][1] > GROUND + LIMIT for s in shelves), "every %s shelf stands above the limit" % side)
        check(not overlaps(*box_w2l(*wall), zone["lower"], zone["upper"]), "the %s cement wall is outside the zone" % side)
        check(abs(zone["upper"][1] - w2l([0, 8.1, 0])[1]) < 1e-6, "%s caps at world Y 8.1" % zone_tag)

    cells = sorted(tagged("dc_pit_lane"), key=lambda e: int(e["tags"]["dc_pit_lane"]))
    lane = box_w2l(LANE[0], LANE[1])
    check(len(cells) == 5 and [int(c["tags"]["dc_pit_lane"]) for c in cells] == [1, 2, 3, 4, 5], "five lane cells numbered 1 to 5")
    check(all(abs(cells[i]["lower"][2] - cells[i + 1]["upper"][2]) < 1e-6 for i in range(4)),
          "the lane cells are adjacent along Z")
    span_lower = [min(c["lower"][i] for c in cells) for i in range(3)]
    span_upper = [max(c["upper"][i] for c in cells) for i in range(3)]
    check(all(abs(span_lower[i] - lane[0][i]) < 1e-6 and abs(span_upper[i] - lane[1][i]) < 1e-6 for i in (0, 2)),
          "the lane spans world X 61.3..66.3, Z 117.2..132.3")
    check(abs(span_upper[1] - lane[1][1]) < 1e-6 and 0 < span_lower[1] - GROUND <= 0.1 + 1e-6,
          "the lane runs from just above the floor to world Y 5.3")
    check(not overlaps(*box_w2l(*BACKDROP), span_lower, span_upper), "the #5081 backdrop is outside the lane")
    for zone_tag in ("dc_pit_west", "dc_pit_east"):
        zone = tagged(zone_tag)[0]
        check(not overlaps(zone["lower"], zone["upper"], span_lower, span_upper), "%s and the lane do not overlap" % zone_tag)

    gates = sorted(tagged("dc_pit_gate"), key=lambda e: int(e["tags"]["dc_pit_gate"]))
    check([int(g["tags"]["dc_pit_gate"]) for g in gates] == [1, 2, 3], "three gates numbered 1 to 3")
    for gate, (x, z) in zip(gates, GATES):
        centre = w2l([x, FLOOR, z])
        size = [gate["upper"][i] - gate["lower"][i] for i in range(3)]
        check(abs(gate["pos"][0] - centre[0]) < 1e-6 and abs(gate["pos"][2] - centre[2]) < 1e-6
              and abs(gate["lower"][1] - GROUND) < 1e-6 and all(abs(a - b) < 1e-6 for a, b in zip(size, (5, 3, 3))),
              "gate %s is 5 x 3 m at world (%s, %s), Y 2.3..5.3" % (gate["tags"]["dc_pit_gate"], x, z))
    park = tagged("dc_pit_park")[0]
    pad = box_w2l(*EAST_PAD)
    check(all(abs(park["lower"][i] - (pad[0][i] + 0.5)) < 1e-6 and abs(park["upper"][i] - (pad[1][i] - 0.5)) < 1e-6
              for i in (0, 2)) and abs(park["lower"][1] - pad[1][1]) < 1e-6,
          "the park box is the east pad with a 0.5 m inset, from the pad top")
    check(not overlaps(park["lower"], park["upper"], span_lower, span_upper), "the park box is clear of the lane")
    east_car = w2l(EAST_CAR)
    check(inside(east_car, east_car, park["lower"], park["upper"], (0, 2)), "car #3771 starts in the park box")
    west_car = w2l(WEST_CAR)
    check(not any(inside(west_car, west_car, t["lower"], t["upper"], (0, 2)) for t in gates + [park]),
          "car #3770 starts outside every gate and the park box")

    west_pad = box_w2l(*WEST_PAD)
    for tag in ("dc_spawn", "dc_abort", "dc_pit_supply"):
        for entity in tagged(tag):
            p = entity["pos"]
            check(inside(p, p, west_pad[0], west_pad[1], (0, 2)) and abs(p[1] - west_pad[1][1]) < 1e-6,
                  "%s stands on the west pad top" % tag)
            check(((p[0] - west_car[0]) ** 2 + (p[2] - west_car[2]) ** 2) ** 0.5 > CAR_REACH + 0.5,
                  "%s is clear of the west car" % tag)
            check(not any(inside(p, p, t["lower"], t["upper"], (0, 2)) for t in gates + [park] + cells),
                  "%s is off the gates, park and lane" % tag)


def test_scene():
    print("villapitlane: scene spec")
    import career_scene
    spec = career_scene.load_specs()["villapitlane.xml"]
    appended = [line for e in spec["edits"] if "append" in e for line in e["append"]]
    check(any('pos="46.3 -19.3 98.7" rot="0.0 -180.0 0.0"' in line for line in appended),
          "the layer is instanced in Villa Gordon's root frame")
    check(any("MOD/%s" % LAYER in line for line in appended) and
          any('param0="scene=villapitlane"' in line for line in appended), "the scene loads the layer and the controller")
    removed = [e["remove_block"] for e in spec["edits"] if "remove_block" in e]
    check(all("multiplayer" in r or "alarmlight" in r for r in removed), "the scene removes no stock structure (%s)" % removed)
    check(not any("tag" in e for e in spec["edits"]), "the scene tags no seals")
    inline = [e for e in spec["edits"] if "inline" in e]
    check(len(inline) == 1 and inline[0].get("vehicle") == CAR and 'pos="0\\.0 0\\.0 0\\.1"' in inline[0]["inline"]
          and "racingcar_red" in inline[0]["inline"], "one inline edit tags the west car (pos 0.0 0.0 0.1)")
    if not os.path.isfile(os.path.join(harness.MOD, "maps", spec["namespace"], "main.xml")):
        print("  (maps/%s not imported: built-scene checks skipped)" % spec["namespace"])
        return
    try:
        lines = career_scene.build(spec, write=False)
    except career_scene.SpecError as error:
        check(False, "villapitlane.xml builds (%s)" % error)
        return
    check(sum(CAR in line for line in lines) == 1, "the built scene tags exactly one vehicle %s" % CAR)
    east = [line for line in lines if '<instance pos="-16.0 0.0 0.1"' in line and "racingcar_red" in line]
    check(len(east) == 1 and CAR not in east[0], "the east car #3771 stays a plain stock instance")
    check(not any('file="main.lua"' in line or 'file="sandbox.lua"' in line for line in lines),
          "the built scene drops main.lua and sandbox.lua")


def test_briefing_and_load():
    print("villapitlane: briefing, load, cabinet")
    engine, _, _ = site()
    check(shared(engine).jobError is None, "job 14 loads at 73 points (%s)" % shared(engine).jobError)
    lines = briefing_lines(engine, "villapitlane")
    for text in ("Lower West shelves to 0.4 m", "Lower East shelves to 0.4 m", "Open Pit straight 5.0 × 3.0 m",
                 "Drive the west race car through every gate in order and park on the east display pad"):
        check(text in lines, "the briefing says %r" % text)
    contract = engine.lua.eval("_T.contracts.villapitlane")
    check(sum(a.points for a in contract.awards.values() if a.required) == 9 and
          sum(a.points for a in contract.awards.values() if not a.required) == 4, "awards keep the 9 + 4 budget")
    engine.tick()
    supplies = list(shared(engine).supplies.values())
    check(any(s == "Pit cabinet: 20 fuel, 4 wires" for s in supplies), "the HUD lists the pit cabinet (%s)" % supplies)
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[3]["pass"], "dispatch: shelves standing, straight open")
    check(awards[2].conditions[1].text == "Gate 0 of 3", "dispatch: no gates passed")
    check(engine.finish() is None, "the standing shelves block handoff")

    # A dry player at the cabinet (refills stop at capacity).
    engine.e.ammo["0:blowtorch"] = 0
    engine.e.ammo["0:wire"] = 0
    engine.e.aim[0] = engine.handle("dc_pit_supply")
    engine.press(0, "interact")
    engine.tick()
    check(engine.e.ammo["0:blowtorch"] == 20 and engine.e.ammo["0:wire"] == 4,
          "a dry player takes 20 fuel and 4 wires (%s, %s)" % (engine.e.ammo["0:blowtorch"], engine.e.ammo["0:wire"]))


def test_required():
    print("villapitlane: each required row blocks on its own")
    engine, _, _ = site()
    finish_required(engine)
    check(sample(engine)[1]["pass"], "both banks at 0.4 m and an open straight pass")
    for zone, name in (("dc_pit_west", "a west shelf"), ("dc_pit_east", "an east shelf")):
        finish_required(engine)
        engine.e.occupied[engine.handle(zone)] = GROUND + LIMIT + 0.01
        check(engine.finish() is None, "%s 1 cm above the limit blocks handoff" % name)

    cells = lane_cells(engine)
    bottom = engine.e.entities[cells[2]].lower[2]
    finish_required(engine)
    engine.e.loose[cells[2]] = bottom + RUBBLE + 0.1
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[3].text == "1 of 5 sections blocked",
          "a trophy heap 0.4 m deep in the straight blocks it")
    check(engine.finish() is None and shared(engine).requiredLost is False, "and refuses handoff without losing the job")
    engine.e.loose[cells[2]] = bottom + 0.2
    check(sample(engine)[1]["pass"], "scraps 0.2 m deep are forgiven")
    engine.e.loose[cells[2]] = None
    engine.e.occupied[cells[4]] = bottom + 0.1
    check(not sample(engine)[1]["pass"], "a fallen shelf run the filter sees blocks however low")

    # A car parked in the straight is not rubble.
    finish_required(engine)
    lower, upper = box_w2l([62.5, FLOOR, 122.0], [65.0, FLOOR + 1.1, 126.5])
    engine.e.vehicles = engine.lua.table_from([engine.lua.table_from({
        "vehicle": 999, "body": 999, "lower": engine.lua.table_from(lower), "upper": engine.lua.table_from(upper)})])
    check(sample(engine)[1]["pass"], "a car standing in the straight does not block it")


def test_bonus():
    print("villapitlane: victory lap")
    engine, west, east = site()
    finish_required(engine)
    drive(engine, west, GATES[1])
    check(sample(engine)[2].conditions[1].text == "Gate 0 of 3", "gate 2 before gate 1 does not count")
    drive(engine, east, GATES[0])
    check(sample(engine)[2].conditions[1].text == "Gate 0 of 3", "the east car earns no gates")
    drive(engine, west, GATES[0], driver=None)
    check(sample(engine)[2].conditions[1].text == "Gate 0 of 3", "a pushed, undriven car does not count")
    drive(engine, west, GATES[0])
    drive(engine, west, GATES[1])
    check(sample(engine)[2].conditions[1].text == "Gate 2 of 3", "gates in order count while driven")
    drive(engine, west, GATES[2])
    drive(engine, west, (64.0, 137.2))
    engine.e.velocity[west] = engine.lua.table_from([2, 0, 0])
    condition = sample(engine)[2].conditions[1]
    check(not condition["pass"] and condition.text.startswith("Drive done"), "a rolling car is not parked")
    engine.e.velocity[west] = engine.lua.table_from([0.1, 0, 0])
    check(sample(engine)[2]["pass"], "parked at rest on the east pad passes")
    drive(engine, west, (64.0, 133.0))
    check(not sample(engine)[2]["pass"], "a car 0.1 m short of the inset does not count as parked")
    drive(engine, west, (64.0, 137.2))
    check(sample(engine)[2]["pass"], "the completed drive latches")
    engine.e.driving[0] = None  # Step out to interact (Crew.canInteract).
    result = engine.finish()
    check(result is not None and result.points == 13 and result.gained == 13, "a full finish pays 13")
    check("best.villapitlane=13" in engine.reg(RECORD), "the best is saved for job 14")


def test_car_lost():
    print("villapitlane: losing the car")
    engine, west, _ = site()
    finish_required(engine)
    full_lap(engine, west)
    check(sample(engine)[2]["pass"], "a full lap passes")
    engine.e.entities[west].deleted = True
    engine.tick()
    awards = sample(engine)
    check(not awards[2]["pass"] and awards[1]["pass"] and shared(engine).requiredLost is False,
          "a destroyed car loses only the bonus")
    engine.e.driving[0] = None  # Step out to interact (Crew.canInteract).
    result = engine.finish()
    check(result is not None and result.points == 9 and result.gained == 9, "a required-only finish pays 9")

    replay, west2, _ = site(dict(engine.e.reg.items()))
    finish_required(replay)
    full_lap(replay, west2)
    replay.e.driving[0] = None
    result = replay.finish()
    check(result is not None and result.points == 13 and result.gained == 4, "a full replay pays only the 4 gained")


def test_coop():
    print("villapitlane: co-op")
    engine, west, _ = site(multiplayer=True, players=(1, 2))
    check(shared(engine).jobError is None, "job 14 loads in co-op")
    finish_required(engine)
    for gate in GATES:
        drive(engine, west, gate, driver=2)
    check(sample(engine)[2].conditions[1].text.startswith("Drive done"), "a guest driving earns the gates")


def run():
    test_layout()
    test_scene()
    test_briefing_and_load()
    test_required()
    test_bonus()
    test_car_lost()
    test_coop()
