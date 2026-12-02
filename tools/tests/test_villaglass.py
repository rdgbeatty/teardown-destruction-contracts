"""Job 4 · villaglass (Glass allowance, Villa Gordon) on the mocked engine.

The mock fakes occupancy per trigger. The planting-bay columns that are
occupied at load are derived here from the authored voxboxes in
villaglass-site.xml (a column counts when a voxbox overlaps its prism), which
also gives the baseline the kind should log in game.
"""

import math
import os
import xml.etree.ElementTree as ET

from harness import MOD, RECORD, check, job, start

import footprint_grid

LAYER = "villaglass-site.xml"
# Career score 9: the minimum a required-only route reaches job 4 with
# (2 + 3 + 4), which unlocks the blowtorch but not the shotgun.
REGISTRY = {RECORD: "1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;"
                    "mail.marinaclearance=1;mail.beachshade=1;mail.leeboatslot=1;mail.villaglass=1"}


def authored_boxes():
    """World AABBs of every voxbox in the layer (all are unrotated)."""
    boxes = []

    def walk(element, offset):
        pos = [float(v) for v in element.get("pos", "0 0 0").split()]
        world = [offset[i] + pos[i] for i in range(3)]
        if element.tag == "voxbox":
            assert element.get("rot") is None, "villaglass voxboxes are unrotated"
            size = [int(v) * 0.1 for v in element.get("size").split()]
            boxes.append((world, [world[i] + size[i] for i in range(3)]))
        for child in element:
            walk(child, world)

    walk(ET.parse(os.path.join(MOD, LAYER)).getroot(), [0.0, 0.0, 0.0])
    return boxes


def expected_baseline(engine):
    """Column handles whose prism an authored voxbox overlaps."""
    boxes = authored_boxes()
    occupied = []
    for handle in engine.handles("dc_villa_bay_column"):
        entity = engine.e.entities[handle]
        lower, upper = list(entity.lower.values()), list(entity.upper.values())
        for low, high in boxes:
            if all(low[i] < upper[i] - 1e-6 and high[i] > lower[i] + 1e-6 for i in range(3)):
                occupied.append(handle)
                break
    return occupied


def setup(registry=REGISTRY):
    engine = job(registry, "villaglass", LAYER)
    baseline = expected_baseline(engine)
    for handle in baseline:
        engine.e.occupied[handle] = 28.6
    screen = engine.handle("dc_villa_screen_zone")
    engine.e.occupied[screen] = 29.6
    start(engine)
    return engine, baseline, screen


def submit(engine):
    engine.e.aim[0] = engine.handle("dc_handoff")
    engine.press(0, "interact")
    engine.tick()
    return engine.lua.globals().shared.result


def debug_lines(engine):
    return [str(engine.reg("level.dcdebug.n%d" % i)) for i in range(1, int(engine.reg("level.dcdebug.count") or 0) + 1)]


def test_layer():
    print("Job layer and grid")
    new, old = footprint_grid.render("villaglass", LAYER)
    check(new == old, "the planting-bay grid in %s is up to date (tools/footprint_grid.py villaglass)" % LAYER)
    engine = job(REGISTRY, "villaglass", LAYER)
    columns = engine.handles("dc_villa_bay_column")
    check(len(columns) == 1100, "the 12.5 x 5.5 m bay has 50 x 22 = 1100 columns (%d)" % len(columns))
    baseline = expected_baseline(engine)
    print("  info  authored baseline: %d of %d columns, %d to clear" % (len(baseline), len(columns), math.ceil(0.75 * len(baseline))))
    check(400 <= len(baseline) <= 700, "the bay content occupies a sizeable share of the grid (%d)" % len(baseline))
    # Everything authored in the bay stays under the ceiling (2.2 m) and inside the zone.
    zone = engine.e.entities[engine.handle("dc_villa_bay")]
    lower, upper = list(zone.lower.values()), list(zone.upper.values())
    inside = [b for b in authored_boxes() if b[0][2] >= 84.0 and b[1][2] <= 91.0]
    check(all(lower[0] <= low[0] and high[0] <= upper[0] and lower[2] <= low[2] and high[2] <= upper[2]
              and high[1] <= upper[1] + 1e-6 for low, high in inside),
          "the planting bay content lies inside the zone and below its ceiling")
    # The panes and the screen stay out of the bay zone and the panes out of the screen zone.
    screen = engine.e.entities[engine.handle("dc_villa_screen_zone")]
    panes = [engine.e.entities[h] for h in engine.handles("dc_villa_pane")]
    check(len(panes) == 3 and all(p.pos[3] + 0.1 < screen.lower[3] for p in panes), "three panes south of the screen zone")
    check(screen.upper[3] < lower[2], "the screen zone ends before the bay zone")


def test_required_and_bonus():
    print("Villa Gordon greenhouse")
    engine, baseline, screen = setup()
    shared = engine.lua.globals().shared
    check(shared.jobError is None, "job 4 loads without errors (%s)" % shared.jobError)
    needed = math.ceil(0.75 * len(baseline))
    check(any(l == "footprint: Planting bay baseline %d of 1100 columns, %d to clear" % (len(baseline), needed)
              for l in debug_lines(engine)), "the footprint kind logs its baseline at load")
    engine.tick()
    check(engine.e.tools["0:blowtorch"] is True and engine.e.tools["0:shotgun"] is False, "score 9 brings the blowtorch only")
    check(engine.e.ammo["0:blowtorch"] == 20, "20 torch fuel on arrival (%s)" % engine.e.ammo["0:blowtorch"])
    texts = engine.draw()
    check(any("0% clear / 75%" in t for t in texts), "HUD shows the planting bay share")
    check(any("2.2 m high / 1.0 m limit" in t for t in texts), "HUD shows the screen height")
    check(any("Garden entrance cabinet: 10 fuel" in t for t in texts), "HUD lists the fuel cabinet")

    check(submit(engine) is None, "submitting with nothing done is refused")

    # Clear one column short of 75 %, and the screen.
    for handle in baseline[:needed - 1]:
        engine.e.occupied[handle] = None
    engine.e.occupied[screen] = 28.0
    check(submit(engine) is None, "one column short of 75 % blocks the handoff")
    engine.e.occupied[baseline[needed - 1]] = None
    engine.e.occupied[screen] = 28.6
    check(submit(engine) is None, "a screen 1.2 m high blocks the handoff")
    engine.e.occupied[screen] = 28.4
    engine.e.occupied[baseline[0]] = 27.9  # a falling rack lands on cleared ground
    check(submit(engine) is None, "rubble on cleared bay ground blocks the handoff again")
    engine.e.occupied[baseline[0]] = None
    pane = engine.handles("dc_villa_pane")[1]
    engine.e.voxels[pane] = 60
    result = submit(engine)
    check(result is not None and result.points == 4 and result.gained == 4, "required-only finish pays 4")
    check("best.villaglass=4" in engine.reg(RECORD), "best saved for job 4")

    replay, baseline, screen = setup(dict(engine.e.reg.items()))
    for handle in baseline:
        replay.e.occupied[handle] = None
    replay.e.occupied[screen] = None
    result = submit(replay)
    check(result is not None and result.points == 6 and result.best == 6 and result.gained == 2,
          "a full-bonus replay pays 6 and raises the best by 2")


def test_bonus_alone():
    print("Panes and cabinet")
    engine, baseline, screen = setup()
    engine.tick()
    engine.e.ammo["0:blowtorch"] = 5
    engine.e.aim[0] = engine.handle("dc_villa_fuel")
    engine.press(0, "interact")
    engine.tick()
    check(engine.e.ammo["0:blowtorch"] == 15, "the garden entrance cabinet tops up 10 fuel")
    engine.lua.globals().server.tick(5.1)
    awards = engine.lua.globals().shared.awards
    check(awards[1]["pass"] is False, "the required award fails with nothing cleared")
    check(awards[2]["pass"] is True and awards[2].conditions[1].text == "3 / 3 intact", "the pane bonus holds on its own")
    pane = engine.handles("dc_villa_pane")[0]
    engine.e.entities[pane].pos = engine.lua.table_from([55.5, 27.0, 82.5])
    engine.lua.globals().server.tick(5.1)
    awards = engine.lua.globals().shared.awards
    check(awards[2]["pass"] is False and awards[2].conditions[1].text == "2 / 3 intact", "a knocked pane loses the bonus")
    check(engine.lua.globals().shared.requiredLost is False, "losing a bonus pane keeps the job playable")


def test_briefing():
    print("Briefing")
    engine = job(REGISTRY, "villaglass", LAYER)
    lines = engine.lua.execute("""
		local out = {}
		for _, award in ipairs(_T.contracts.villaglass.awards) do
			for _, condition in ipairs(award.conditions) do out[#out + 1] = Objectives.summary(condition) end
		end
		return table.concat(out, '|')""")
    check(lines == "Clear 75% of Planting bay above 0.4 m|Lower Dividing screen to 1.0 m|Keep all 3 retained panes intact",
          "briefing lines (%s)" % lines)


def run():
    test_layer()
    test_required_and_bonus()
    test_bonus_alone()
    test_briefing()
