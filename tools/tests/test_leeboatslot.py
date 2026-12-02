"""Job 3 · leeboatslot (Gone fishing): job flow, HUD and job-layer geometry."""

import os
import xml.etree.ElementTree as ET

from harness import MOD, RECORD, check, job, office, start

LAYER = "leeboatslot-site.xml"
# Score 6 after jobs 1 and 2: the blowtorch rank (job 3's minimum guaranteed kit).
REGISTRY = {RECORD: "1;best.marinaclearance=3;best.beachshade=3;mail.leeboatslot=1"}
BAYS = ("red", "blue")


def cells(engine, bay):
    tag = "dc_lee_%s_lane" % bay
    return sorted(engine.handles(tag), key=lambda h: int(engine.e.entities[h].tags[tag]))


def frames(engine, bay):
    return engine.handles("dc_lee_%s_frame" % bay)


def block_all(engine):
    for bay in BAYS:
        for cell in cells(engine, bay):
            engine.e.occupied[cell] = 3.0


def clear(engine, bay):
    for cell in cells(engine, bay):
        engine.e.occupied[cell] = None


def damage(engine, handle, share=0.9):
    engine.e.voxels[handle] = int(engine.e.entities[handle].voxels * share)


def launch(registry=None):
    engine = job(dict(registry or REGISTRY), "leeboatslot", LAYER)
    block_all(engine)
    start(engine)
    return engine


def submit(engine):
    engine.e.aim[0] = engine.handle("dc_handoff")
    engine.press(0, "interact")
    engine.tick()
    return engine.lua.globals().shared.result


def rows(engine):
    engine.lua.globals().server.tick(5.1)  # one sample
    awards = engine.lua.globals().shared.awards
    return [awards[i].conditions[1].text for i in (1, 2)], [awards[i]["pass"] for i in (1, 2)]


def markers(engine):
    return [m.text for m in engine.lua.globals().shared.markers.values()]


def debug_lines(engine):
    count = int(engine.reg("level.dcdebug.count") or 0)
    return [str(engine.reg("level.dcdebug.n%d" % i)) for i in range(1, count + 1)]


def test_load_and_kit():
    print("Job 3 loads with the torch kit")
    engine = launch()
    shared = engine.lua.globals().shared
    check(shared.jobError is None, "leeboatslot loads without errors (%s)" % shared.jobError)
    lines = debug_lines(engine)
    check(any(l == "bays: Boat opening baseline: Red 7/7 blocked, Blue 7/7 blocked" for l in lines),
          "the bays kind logs its baseline at load")
    check(any(l == "career: job init, error nil" for l in lines), "job init reports no error")
    engine.tick()
    check(engine.e.tools["0:blowtorch"] is True and engine.e.tools["0:sledge"] is True,
          "the blowtorch rank enables the torch with the starter kit")
    check(engine.e.ammo["0:blowtorch"] == 20, "the solo crew gets 20 torch fuel (got %s)" % engine.e.ammo["0:blowtorch"])
    check(list(shared.supplies.values()) == [], "no supply cabinet on site")
    texts = engine.draw()
    check("Boat opening  •  Red 7/7, Blue 7/7 blocked" in texts, "HUD shows both bays blocked (%s)" % texts)
    check("Window frames (bonus)  •  Red 2/2, Blue 2/2 intact" in texts, "HUD shows both bays' frames before a choice")
    shown = markers(engine)
    check("Red bay blocked" in shown and "Blue bay blocked" in shown, "both bays are marked before a choice")
    check(shown.count("Red frame") == 2 and shown.count("Blue frame") == 2, "all four frames are marked before a choice")


def test_required_and_bonus():
    print("Job 3 required route and bonus")
    engine = launch()
    check(submit(engine) is None, "submitting with both bays blocked is refused")
    red = cells(engine, "red")
    clear(engine, "red")
    engine.e.occupied[red[6]] = 2.9  # the loft joist still reaches into the gauge
    check(submit(engine) is None, "the last blocked approach cell blocks the handoff")
    (texts, passes) = rows(engine)
    check(texts[0] == "Red 1/7, Blue 7/7 blocked", "HUD counts the blocked cells per bay (%s)" % texts[0])
    engine.e.occupied[red[0]] = 2.6  # a strap left hanging in the aperture
    engine.e.occupied[red[6]] = None
    check(submit(engine) is None, "a strap left in the aperture blocks the handoff")
    engine.e.occupied[red[0]] = None
    damage(engine, frames(engine, "red")[0], 0.5)  # the used bay's own frames do not count
    damage(engine, frames(engine, "blue")[1])
    texts, passes = rows(engine)
    check(texts == ["Red bay open", "Blue 1/2 intact"] and passes == [True, False],
          "one open bay: the other is the spare bay (%s %s)" % (texts, passes))
    shown = markers(engine)
    check("Red bay open" in shown and "Blue frame lost" in shown and "Red frame" not in shown,
          "markers show the counted bay and only the spare bay's frames (%s)" % shown)
    result = submit(engine)
    check(result is not None and result.points == 4 and result.gained == 4, "required-only finish pays 4")
    check("best.leeboatslot=4" in engine.reg(RECORD), "best saved for job 3")
    engine.tick(300)
    check(engine.e.started[1] == "demolitioncareerhq", "the crew returns to headquarters")

    replay = launch(dict(engine.e.reg.items()))
    clear(replay, "blue")
    damage(replay, frames(replay, "blue")[0], 0.3)
    result = submit(replay)
    check(result is not None and result.points == 5 and result.best == 5 and result.gained == 1,
          "opening the blue bay and keeping the red frames pays the bonus")

    back = office(dict(replay.e.reg.items()))
    check(back.reg("level.democareer.office.score") == 11, "career score is 3 + 3 + 5 = 11")


def test_both_bays():
    print("Job 3 with both bays open")
    engine = launch()
    clear(engine, "red")
    clear(engine, "blue")
    damage(engine, frames(engine, "blue")[0])
    texts, passes = rows(engine)
    check(texts == ["Red and Blue bays open", "Red 2/2 intact"] and passes == [True, True],
          "both open: the bay with the damaged frames counts as the opening (%s %s)" % (texts, passes))
    damage(engine, frames(engine, "red")[1])
    texts, passes = rows(engine)
    check(passes == [True, False], "both open and both bays damaged: no bonus (%s)" % texts)
    result = submit(engine)
    check(result is not None and result.points == 4, "both open still pays the required 4")


def test_frame_displaced():
    print("Job 3 frame pose")
    engine = launch()
    clear(engine, "red")
    frame = frames(engine, "blue")[0]
    pos = list(engine.e.entities[frame].pos.values())
    engine.e.entities[frame].pos = engine.lua.table_from([pos[0], pos[1] - 1.0, pos[2]])
    texts, passes = rows(engine)
    check(passes[1] is False and texts[1] == "Blue 1/2 intact", "a fallen spare-bay frame loses the bonus")
    check(engine.lua.globals().shared.requiredLost is not True, "a lost bonus frame does not offer a retry")


def test_briefing():
    print("Job 3 briefing")
    hq = office(REGISTRY)
    summaries = hq.lua.execute("""
		local lines = {}
		for _, award in ipairs(Contracts.catalog.leeboatslot.awards) do
			lines[#lines + 1] = Objectives.summary(award.conditions[1])
		end
		return table.concat(lines, '|')
	""")
    check(summaries == "Open the Red or Blue bay 2.0 × 2.0 m with its 3 m approach|"
          "Keep all 2 window frames of the bay you leave standing", "briefing names both bays (%s)" % summaries)
    playable = hq.lua.execute("return Contracts.playable(Contracts.catalog.leeboatslot)")
    check(playable is True, "job 3 is launchable")
    hq.e.screen = 2
    hq.e.reg["level.democareer.office.request"] = "launch:leeboatslot"
    hq.tick()
    check(hq.e.started is not None and hq.e.started[1] == "demolitioncareerleeboatslot"
          and hq.e.started[2] == "MOD/leeboatslot.xml", "the HQ launches job 3's scene")


# --- Job-layer geometry (the harness parser ignores untagged shapes) --------

def boxes(path):
    """Every voxbox and trigger of the layer as (name, kind, template, lower, upper, tags).
    The layer uses no rotations; voxbox sizes are in 0.1 m voxels from the min corner."""
    found = []

    def walk(element, offset):
        pos = [float(v) for v in element.get("pos", "0 0 0").split()]
        world = [offset[i] + pos[i] for i in range(3)]
        if element.get("rot") and element.tag in ("voxbox", "trigger"):
            raise AssertionError("rotated %s in the job layer" % element.tag)
        if element.tag == "voxbox":
            size = [int(v) / 10 for v in element.get("size").split()]
            found.append((element.get("name") or "", "voxbox", element.get("template"), world,
                          [world[i] + size[i] for i in range(3)], element.get("tags") or ""))
        elif element.tag == "trigger":
            size = [float(v) for v in element.get("size").split()]
            lower = [world[0] - size[0] / 2, world[1], world[2] - size[2] / 2]
            found.append(("", "trigger", None, lower, [lower[0] + size[0], world[1] + size[1], lower[2] + size[2]],
                          element.get("tags") or ""))
        for child in element:
            walk(child, world if element.tag in ("group", "body", "prefab") else offset)

    walk(ET.parse(os.path.join(MOD, path)).getroot(), [0, 0, 0])
    return found


def overlaps(a_lo, a_hi, b_lo, b_hi, eps=1e-6):
    return all(a_lo[i] < b_hi[i] - eps and b_lo[i] < a_hi[i] - eps for i in range(3))


def test_layer_geometry():
    print("Job 3 layer geometry")
    items = boxes(LAYER)
    named = {name: (lo, hi) for name, kind, _, lo, hi, _ in items if name}
    floor = 2.4
    for bay in BAYS:
        title = bay.capitalize()
        lane = sorted([(lo, hi, tags) for _, kind, _, lo, hi, tags in items if "dc_lee_%s_lane=" % bay in tags],
                      key=lambda c: int(c[2].split("=")[1]))
        check(len(lane) == 7, "%s bay has 7 gauge cells" % title)
        contiguous = all(abs(lane[i][1][2] - lane[i + 1][0][2]) < 1e-6 for i in range(len(lane) - 1))
        same = all(abs(c[0][0] - lane[0][0][0]) < 1e-6 and abs(c[1][0] - lane[0][1][0]) < 1e-6
                   and abs(c[0][1] - floor - 0.1) < 1e-6 and abs(c[1][1] - floor - 2.0) < 1e-6 for c in lane)
        check(contiguous and same, "%s bay gauge is one continuous 2 m prism from 0.1 to 2.0 m" % title)
        x0, x1 = lane[0][0][0], lane[0][1][0]
        z0, z1 = lane[0][0][2], lane[-1][1][2]
        check(abs(x1 - x0 - 2.0) < 1e-6, "%s bay gauge is 2.0 m wide" % title)
        west, east = named["%s bay west post" % title], named["%s bay east post" % title]
        lintel = named["%s bay lintel" % title]
        check(west[1][0] <= x0 + 1e-6 and east[0][0] >= x1 - 1e-6 and lintel[0][1] >= floor + 2.0 - 1e-6,
              "%s bay aperture (posts and lintel) frames the whole gauge" % title)
        wall_inner = 60.3
        check(abs(z1 - (wall_inner + 3.0)) < 1e-6, "%s bay gauge runs 3 m behind the wall" % title)
        doors = [(lo, hi) for name, kind, _, lo, hi, _ in items if kind == "voxbox" and lo[2] >= 60.0 - 1e-6
                 and hi[2] <= wall_inner + 1e-6 and lo[0] >= west[1][0] - 1e-6 and hi[0] <= east[0][0] + 1e-6]
        check(doors and all(lo[2] >= z0 - 1e-6 for lo, hi in doors), "%s bay doors lie inside the gauge" % title)
        metal = [(name, lo, hi) for name, kind, template, lo, hi, _ in items if template == "metal"
                 and overlaps(lo, hi, [x0, floor, z0 - 1], [x1, floor + 3, z1])]
        check(len(metal) == 4 and all(lo[2] >= z0 - 1e-6 and hi[1] <= floor + 2.0 + 1e-6 for _, lo, hi in metal),
              "%s bay: three straps and the winch bar cross the gauge, inside it (%d)" % (title, len(metal)))
        solid = [(lo, hi) for name, kind, _, lo, hi, tags in items if kind == "voxbox" and "unbreakable" not in tags]
        empty = [c[2] for c in lane if not any(overlaps(lo, hi, c[0], c[1]) for lo, hi in solid)]
        check(not empty, "every %s bay cell starts blocked by authored material (%s)" % (title, empty))
        seals = [(lo, hi) for _, kind, _, lo, hi, tags in items if tags == "dc_lee_%s_frame" % bay]
        check(len(seals) == 2, "%s bay has two frame seals" % title)
    cells = [(lo, hi) for _, kind, _, lo, hi, tags in items if kind == "trigger"]
    seals = [(lo, hi) for _, kind, _, lo, hi, tags in items if "_frame" in tags]
    check(not any(overlaps(s[0], s[1], c[0], c[1]) for s in seals for c in cells), "no frame seal is inside a gauge")
    unbreakable = [(lo, hi) for _, kind, _, lo, hi, tags in items if "unbreakable" in tags and kind == "voxbox"]
    check(not any(overlaps(u[0], u[1], c[0], c[1]) for u in unbreakable for c in cells),
          "no unbreakable shape reaches into a gauge")


def run():
    test_load_and_kit()
    test_required_and_bonus()
    test_both_bays()
    test_frame_displaced()
    test_briefing()
    test_layer_geometry()
