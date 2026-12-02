"""Job 6 · cullbus (Keep the bus running, Cullington): offline tests.

Run: python3 tools/test_career.py cullbus

The bonus uses the footprint kind, which is built in parallel (job 4). Until it
is merged, scripts/conditions/footprint.lua is an empty stub, so site() installs
a clearly labelled FAKE footprint kind, and only when ObjectiveKinds.footprint
is nil. Every assertion whose outcome depends on the footprint kind lives in
test_footprint_bonus(); the other tests only need the job to load. At
integration, give the real kind its load baseline in prime_footprint().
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

# FAKE footprint kind (test only, not engine behaviour). Installed only when the
# real kind is absent. Its result is the share the test puts in
# CullbusTestFootprint.cleared; load checks the authored zone and ground tags.
FAKE_FOOTPRINT = r"""
if ObjectiveKinds.footprint == nil then
	CullbusTestFootprint = { cleared = 0, fake = true }
	ObjectiveKinds.footprint = {
		load = function(condition)
			local zones = FindTriggers(condition.zone, true)
			if #zones == 0 or FindLocation(condition.ground, true) == 0 then
				return nil, "Check the footprint zone and ground marker for " .. condition.name .. "."
			end
			CullbusTestFootprint.condition = condition
			return { zones = zones }
		end,
		evaluate = function(condition, target)
			local share = CullbusTestFootprint.cleared
			local pass = share >= condition.share
			local text = string.format("%d%% clear / %d%% needed", math.floor(share * 100 + 0.5), math.floor(condition.share * 100 + 0.5))
			return pass, text, { { pos = Objectives.triggerCenter(target.zones[1]), text = condition.name, pass = pass } }
		end,
		summary = function(condition)
			return string.format("Clear %d%% of %s above %.1f m", math.floor(condition.share * 100 + 0.5), condition.name, condition.cutoff)
		end,
	}
end
"""


def prime_footprint(engine, cleared):
    """Sets the footprint result. With the fake kind it is a plain value; the
    real kind needs its baseline columns occupied here instead (integration)."""
    fake = engine.lua.globals().CullbusTestFootprint
    if fake is not None:
        fake.cleared = cleared
    elif engine.lua.globals().server.targets is None:
        occupy_footprint(engine, "dc_cullbus_footprint")  # before load: the whole grid is the baseline
    else:
        set_footprint_share(engine, "dc_cullbus_footprint", cleared)


def site(registry=None, multiplayer=False, players=(0,), cleared=0.0):
    """The cullbus job with its starting geometry: the shelter stands 3.0 m above
    the pad (roof top y 15.5) and every boarding-strip cell is blocked."""
    engine = Engine({RECORD: MIN_RECORD} if registry is None else registry, [LAYER], "cullbus",
                    multiplayer, players)
    engine.load("career.lua", before_main=FAKE_FOOTPRINT)
    engine.e.occupied[engine.handle("dc_cullbus_shelter_zone")] = 15.5
    for cell in cells(engine):
        engine.e.occupied[cell] = 15.0
    prime_footprint(engine, cleared)
    start(engine)
    return engine


def cells(engine):
    return sorted(engine.handles("dc_cullbus_strip"), key=lambda h: int(engine.e.entities[h].tags["dc_cullbus_strip"]))


def finish_required(engine):
    """The required work done: shelter down to 0.4 m, strip clear, flag intact."""
    engine.e.occupied[engine.handle("dc_cullbus_shelter_zone")] = 12.9
    for cell in cells(engine):
        engine.e.occupied[cell] = None


def submit(engine):
    engine.e.aim[0] = engine.handle("dc_handoff")
    engine.press(0, "interact")
    engine.tick()
    return engine.lua.globals().shared.result


def shared(engine):
    return engine.lua.globals().shared


def sample(engine):
    """Runs one 5 s sampling step and returns the published award rows."""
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
    footprint = tagged("dc_cullbus_footprint")
    strip = sorted(tagged("dc_cullbus_strip"), key=lambda e: int(e["tags"]["dc_cullbus_strip"]))
    ground = tagged("dc_cullbus_ground")[0]["pos"]
    pad_top = 12.5
    check(abs(ground[1] - pad_top) < 1e-6, "the ground marker sits on the pad top (y 12.5)")
    check(inside(ground, ground, zone["lower"], zone["upper"], axes=(0, 2)), "the ground marker is inside the shelter zone")
    check(zone["lower"][1] <= pad_top + 0.6 < zone["upper"][1], "the 0.6 m limit lies inside the shelter zone")
    check(len(footprint) == 1 and inside(footprint[0]["lower"], footprint[0]["upper"], zone["lower"], zone["upper"]),
          "the footprint lies inside the shelter zone")
    check(inside(ground, ground, footprint[0]["lower"], footprint[0]["upper"], axes=(0, 2)),
          "the ground marker is inside the footprint")

    # The strip: four adjacent 2 m wide cells, 2.5 m headroom above the pad.
    check(len(strip) == 4, "the boarding strip has four cells")
    check(all(abs(c["upper"][0] - c["lower"][0] - 2.0) < 1e-6 for c in strip), "every strip cell is 2 m wide")
    check(all(abs(c["upper"][1] - pad_top - 2.5) < 1e-6 for c in strip), "every strip cell reaches 2.5 m above the pad")
    check(all(abs(strip[i]["upper"][2] - strip[i + 1]["lower"][2]) < 1e-6 for i in range(3)),
          "the strip cells are contiguous along the curb")
    check(all(c["lower"][1] - pad_top <= 0.15 + 1e-6 for c in strip), "the strip floor allowance is at most 0.15 m")
    curb = -36.8
    check(all(abs(c["upper"][0] - curb) < 1e-6 for c in strip), "the strip runs along the curb (x -36.8)")

    boxes = layer_boxes()
    shelter = [b for b in boxes if b["group"] == "Contract shelter"]
    flag = [b for b in boxes if b["group"] == "Stop flag"]
    seals = [b for b in boxes if "dc_cullbus_flag" in b["tags"]]
    check(len(seals) == 1 and seals[0] in flag, "one stop-flag seal, on the flag")
    check(all(inside(b["lower"], b["upper"], zone["lower"], zone["upper"], axes=(0, 2))
              and b["upper"][1] < zone["upper"][1] for b in shelter),
          "every shelter piece is inside the height zone")
    roof_top = max(b["upper"][1] for b in shelter)
    check(footprint[0]["upper"][1] > roof_top + 0.1, "the footprint ceiling is above the roof")
    check(all(b["lower"][1] >= pad_top - 1e-6 for b in boxes if b["group"] != "Keep the bus running"),
          "nothing is buried below the pad top")

    # The flag stays outside every measured volume, but close to the work.
    volumes = [zone] + footprint + strip
    check(not any(overlaps(b["lower"], b["upper"], v["lower"], v["upper"]) for b in flag for v in volumes),
          "the stop flag is outside the shelter zone, the footprint and the boarding gauge")
    gap = min(b["lower"][2] for b in flag) - strip[-1]["upper"][2]
    check(0.5 <= gap <= 2.0, "the flag stands just past the end of the strip (%.2f m)" % gap)

    # Initially blocked: the front posts and the curb railing stand in the strip.
    posts = [b for b in shelter if (b["name"] or "").startswith("Front post")]
    railing = [b for b in boxes if b["group"] == "Curbside loading strip"]
    blocked = [any(overlaps(b["lower"], b["upper"], c["lower"], c["upper"]) for b in posts + railing) for c in strip]
    check(all(blocked), "every strip cell starts blocked by a front post or the railing")
    steel = [b for b in shelter if (b["name"] or "").startswith(("Back post", "Front post", "Timetable leg"))]
    check(len(steel) == 8, "eight steel members need the torch (six posts, two timetable legs)")
    check(all(b["upper"][1] - pad_top > 0.6 for b in steel), "every steel member reaches above the height limit")
    check(all(abs(b["upper"][0] - b["lower"][0]) <= 0.2 + 1e-6 and abs(b["upper"][2] - b["lower"][2]) <= 0.2 + 1e-6
              for b in steel), "steel members are 0.2 m sections (one short torch cut each)")
    eaves = min(b["lower"][1] for b in shelter if (b["name"] or "").endswith("eave"))
    check(eaves > strip[0]["upper"][1], "the eaves sit above the gauge headroom")

    # Retained ground: handoff, abort, spawns and cabinet are outside every volume.
    for tag in ("dc_handoff", "dc_abort", "dc_cullbus_fuel", "dc_handoff_marker", "dc_spawn"):
        for entity in tagged(tag):
            point = entity["pos"]
            check(not any(inside(point, point, v["lower"], v["upper"], axes=(0, 2)) for v in volumes),
                  "%s at %s is outside the work volumes" % (tag, point))
    pad = ([-41.8, 12.5, -16.1], [-36.8, 12.5, -1.2])
    for entity in tagged("dc_spawn") + tagged("dc_handoff") + tagged("dc_abort"):
        check(inside(entity["pos"], entity["pos"], pad[0], pad[1], axes=(0, 2)), "%s stands on the pad" % entity["kind"])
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
    check("Required  +5   Rebuild the stop" in texts, "the briefing shows the required bundle")
    check("Lower Shelter to 0.6 m" in texts, "the briefing lists the shelter height")
    check("Open Boarding strip 2.0 × 2.5 m" in texts, "the briefing lists the boarding strip")
    # Current shared seal wording for a single seal (see the job 6 report).
    check("Keep the Stop flag intact" in texts, "the briefing lists the stop flag seal")
    check("Bonus  +2   Shelter footprint" in texts, "the briefing shows the bonus")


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
    check("Required +5  Rebuild the stop" in texts, "the HUD heads the required bundle")
    check("Shelter  •  3.0 m high / 0.6 m limit" in texts, "the HUD shows the shelter height")
    check("Boarding strip  •  4 of 4 sections blocked" in texts, "the HUD shows the blocked strip")
    check("Stop flag  •  1 / 1 intact" in texts, "the HUD shows the stop flag seal")
    check("Fuel cabinet: 10 fuel" in texts, "the HUD lists the fuel cabinet")
    check("Complete the required work, then submit the job." in texts, "the HUD hint asks for the required work")
    markers = list(shared(engine).markers.values())
    flag = engine.e.entities[engine.handle("dc_cullbus_flag")].pos
    seal_marks = [m for m in markers if m.text == "Seal"]
    check(len(seal_marks) == 1 and abs(seal_marks[0].pos[2] - (flag[2] + 0.6)) < 1e-6,
          "one seal marker 0.6 m above the flag plate")
    check(any(m.text == "Boarding strip blocked" for m in markers), "a marker lights the first blocked strip cell")
    check(any(m.text == "Shelter" and not m["pass"] for m in markers), "a marker stands over the unfinished shelter")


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
    zone = engine.handle("dc_cullbus_shelter_zone")
    strip = cells(engine)
    check(submit(engine) is None, "the standing shelter blocks the handoff")

    finish_required(engine)
    engine.e.occupied[zone] = 13.2  # 0.7 m of rubble left in the shelter
    check(submit(engine) is None, "rubble above 0.6 m in the shelter blocks the handoff")
    check(sample(engine)[1].conditions[1].text == "0.7 m high / 0.6 m limit", "the HUD shows 0.7 m left")

    finish_required(engine)
    engine.e.occupied[strip[3]] = 12.8  # a post stub left in the north cell
    check(submit(engine) is None, "a stub left in the strip blocks the handoff")
    awards = sample(engine)
    check(awards[1].conditions[2].text == "1 of 4 sections blocked", "the HUD counts the blocked section")
    marker = [m for m in shared(engine).markers.values() if m.text == "Boarding strip blocked"]
    check(len(marker) == 1 and abs(marker[0].pos[3] - (-8.25)) < 1e-6, "the marker lights the blocked north cell")

    finish_required(engine)
    check(sample(engine)[1]["pass"], "the required bundle passes when done")
    check("Submit the job at the green handoff post." in engine.draw(), "the HUD sends the crew to the handoff")


def test_flag_loss():
    print("cullbus: losing the stop flag")
    engine = site()
    flag = engine.handle("dc_cullbus_flag")
    finish_required(engine)
    # A chipped plate: 96% of its voxels left still counts as intact.
    engine.e.voxels[flag] = int(engine.e.entities[flag].voxels * 0.96)
    check(sample(engine)[1]["pass"], "a 4% chip keeps the flag")
    engine.e.voxels[flag] = int(engine.e.entities[flag].voxels * 0.9)
    awards = sample(engine)
    check(not awards[1]["pass"] and awards[1].conditions[3].text == "0 / 1 intact", "a 10% loss loses the flag")
    check(shared(engine).requiredLost is True, "a lost flag is a permanent required loss")
    texts = engine.draw()
    check("Stop flag was lost. Abandon from the pause menu and accept the job again." in texts,
          "the HUD names the lost flag and offers the retry")
    check(any(m.text == "Seal lost" for m in shared(engine).markers.values()), "the flag marker reads Seal lost")
    check(submit(engine) is None, "the handoff refuses a run without the flag")

    knocked = site()
    finish_required(knocked)
    plate = knocked.handle("dc_cullbus_flag")
    knocked.e.entities[plate].pos = knocked.lua.table_from([-37.4, 12.6, -5.6])  # the pole was cut, the plate fell
    check(not sample(knocked)[1]["pass"], "a flag knocked off its pole is lost")
    check(submit(knocked) is None, "a knocked-off flag blocks the handoff")


def test_footprint_bonus():
    """Every assertion that depends on the footprint kind's result. With the fake
    kind the result is the share the test sets; at integration, drive the real
    kind's occupancy instead and keep these expectations."""
    print("cullbus: footprint bonus (FAKE footprint kind until job 4 merges)")
    engine = site(cleared=0.0)
    check(shared(engine).jobError is None, "the footprint condition loads (%s)" % shared(engine).jobError)
    fake = engine.lua.globals().CullbusTestFootprint
    if fake is not None:
        condition = fake.condition
        check((condition.zone, condition.ground, condition.cutoff, condition.share, condition.cell) ==
              ("dc_cullbus_footprint", "dc_cullbus_ground", 0.2, 0.9, 0.25),
              "the bonus asks for 90% of the footprint above 0.2 m on a 0.25 m grid")
    texts = engine.draw()
    check("Shelter footprint (bonus)  •  0% clear / 90% needed" in texts or not fake, "the HUD shows the bonus row")

    # The bonus can pass on its own, but alone it does not allow a handoff.
    prime_footprint(engine, 0.95)
    awards = sample(engine)
    check(awards[2]["pass"] and not awards[1]["pass"], "the footprint bonus passes on its own")
    check(submit(engine) is None, "the bonus alone does not open the handoff")

    # Required-only finish: 89% of the footprint is not enough for the bonus.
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
    test_flag_loss()
    test_footprint_bonus()
    test_coop_stock()
