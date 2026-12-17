"""Job 3 · leeboatslot (Gone fishing, Lee Chemicals): offline tests.

The job targets the stock fishing house, turned 258 degrees; its triggers sit
in a group with the house's pose, so the layout checks work in that frame.

Run: python3 tools/test_career.py leeboatslot
"""

import math
import os
import xml.etree.ElementTree as ET

import harness
from harness import Engine, RECORD, check, office, start
from stock_layout import check_layer, check_scene

LAYER = "leeboatslot-site.xml"
# Score 6 after jobs 1 and 2: the blowtorch rank (job 3's minimum guaranteed kit).
REGISTRY = {RECORD: "1;best.marinaclearance=3;best.beachshade=3;mail.leeboatslot=1"}

# Stock shapes in the house's own frame (see the comment in leeboatslot-site.xml).
PLATFORM = ([-0.8, 0.9, -8.8], [3.1, 1.2, 4.5])
HUT = ([-0.8, 1.2, -8.8], [3.1, 4.2, -4.7])           # walls, posts, roof beams, roof props
SLIP_POSTS = [([-0.7, -0.6, 0.8], [-0.3, 2.8, 1.2]), ([-0.7, -0.1, 3.9], [-0.3, 4.9, 4.3])]
SIGN = ([-0.7, 4.5, -0.9], [-0.6, 7.2, 3.9])
SIGN_END_WALLS = [([-0.8, 1.4, 0.7], [-0.7, 2.6, 4.42])]  # the low planks on the water side


def frame_triggers():
    """Tagged triggers of the house frame group in that frame: {tag: [(lower, upper, value)]}."""
    root = ET.parse(os.path.join(harness.MOD, LAYER)).getroot()
    group = root.find("./group/group[@name='Fishing house frame']")
    found = {}
    for element in group:
        tags = element.get("tags", "")
        tag, _, value = tags.partition("=")
        pos = [float(v) for v in element.get("pos").split()]
        if element.tag == "trigger":
            size = [float(v) for v in element.get("size").split()]
            box = ([pos[0] - size[0] / 2, pos[1], pos[2] - size[2] / 2], [pos[0] + size[0] / 2, pos[1] + size[1], pos[2] + size[2] / 2])
        else:
            box = (pos, pos)
        found.setdefault(tag, []).append((box[0], box[1], value))
    return group, found


def inside(lower, upper, box_lower, box_upper, axes=(0, 1, 2), eps=1e-6):
    return all(box_lower[i] - eps <= lower[i] and upper[i] <= box_upper[i] + eps for i in axes)


def overlaps(a_lower, a_upper, b_lower, b_upper, eps=1e-6):
    return all(a_lower[i] < b_upper[i] - eps and b_lower[i] < a_upper[i] - eps for i in range(3))


def test_layout():
    print("leeboatslot: job layer layout (house frame)")
    group, found = frame_triggers()
    check(group.get("pos") == "-73.1 1.1 61.8" and group.get("rot") == "0 258 0",
          "the trigger group has the stock house's world pose")
    zone = found["dc_lee_hut_zone"][0]
    floor = found["dc_lee_floor"][0][0]
    slip = sorted(found["dc_lee_slip"], key=lambda c: int(c[2]))
    check(abs(floor[1] - PLATFORM[1][1]) < 1e-6, "the floor marker sits on the platform top")
    check(inside(floor, floor, zone[0], zone[1], axes=(0, 2)), "the floor marker is inside the hut zone")
    check(zone[0][1] <= floor[1] + 0.8 < zone[1][1], "the 0.8 m limit lies inside the hut zone")
    check(inside([HUT[0][0], zone[0][1], HUT[0][2]], HUT[1], zone[0], zone[1]) and zone[1][1] > HUT[1][1] + 0.3,
          "the hut zone holds the whole hut end, roof included")

    check(len(slip) == 3, "the slip has three cells")
    check(all(abs(c[1][2] - c[0][2] - 2.0) < 1e-6 for c in slip), "every slip cell is 2 m wide")
    check(all(abs(c[1][1] - PLATFORM[1][1] - 2.0) < 1e-6 for c in slip), "every slip cell reaches 2 m above the platform")
    check(all(abs(slip[i][1][0] - slip[i + 1][0][0]) < 1e-6 for i in range(2)), "the slip cells are contiguous")
    check(abs(slip[0][0][0] - PLATFORM[0][0]) < 1e-6 and abs(slip[-1][1][0] - PLATFORM[1][0]) < 1e-6,
          "the slip crosses the platform from the water's edge to the land")
    check(any(overlaps(w[0], w[1], slip[0][0], slip[0][1]) for w in SIGN_END_WALLS),
          "the slip's first cell starts in the sign end's water-side wall")
    casting = found["dc_casting_zone"][0]
    marker = found["dc_casting_ground"][0][0]
    check(marker[1] == 1.2 and inside(marker, marker, *casting[:2], axes=(0, 2)),
          "the casting marker sits on the platform inside the turned zone")
    check(inside([0.1, 1.4, 3.9], [2.9, 3.4, 4.4], *casting[:2]) and casting[0][2] > slip[0][1][2],
          "the casting zone catches the planks and inland upright beyond the slip")
    volumes = [zone, casting] + slip
    for name, box in [("slip post", SLIP_POSTS[0]), ("far slip post", SLIP_POSTS[1]), ("fish sign", SIGN)]:
        check(not any(overlaps(box[0], box[1], v[0], v[1]) for v in volumes), "the %s is outside every work volume" % name)
    gaps = [slip[0][0][2] - SLIP_POSTS[0][1][2], SLIP_POSTS[1][0][2] - slip[0][1][2]]
    check(all(0.3 <= g <= 0.4 for g in gaps), "the slip posts stand 0.3 to 0.4 m from its edges (%s)" % gaps)

    # World-frame checks shared with the other stock-target jobs (spawns and the
    # abort post on retained ground, nothing built). Stock seals are checked in
    # the house frame above: world boxes of turned shapes are too coarse.
    check_layer("leeboatslot", LAYER, [], {"dc_abort unbreakable"})


def test_scene():
    print("leeboatslot: scene spec")
    check_scene("leeboatslot", "leeboatslot.xml", LAYER, "leeboatslot", {"dc_lee_keep": 3},
                kept=['<group name="fishing house"'])


def site(registry=None, multiplayer=False, players=(0,)):
    """Job 3 with its starting geometry: the hut's roof 3.0 m above the
    platform and the slip's first two cells blocked (the water-side wall, the
    crate)."""
    engine = Engine(dict(registry or REGISTRY), [LAYER], "leeboatslot", multiplayer, players)
    engine.load("career.lua")
    engine.e.occupied[engine.handle("dc_lee_hut_zone")] = 5.3
    engine.e.occupied[engine.handle("dc_casting_zone")] = 4.5
    for cell in cells(engine)[:2]:
        engine.e.occupied[cell] = 3.5
    start(engine)
    return engine


def cells(engine):
    return sorted(engine.handles("dc_lee_slip"), key=lambda h: int(engine.e.entities[h].tags["dc_lee_slip"]))


def finish_required(engine):
    engine.e.occupied[engine.handle("dc_lee_hut_zone")] = 2.8  # 0.5 m of rubble on the platform
    engine.e.occupied[engine.handle("dc_casting_zone")] = None
    for cell in cells(engine):
        engine.e.occupied[cell] = None


def shared(engine):
    return engine.lua.globals().shared


def sample(engine):
    engine.lua.globals().server.tick(5.1)
    return shared(engine).awards


def test_briefing():
    print("leeboatslot: inbox and briefing")
    hq = office(dict(REGISTRY))
    hq.e.screen = 2
    hq.e.reg["level.democareer.office.request"] = "launch:leeboatslot"
    hq.tick()
    started = hq.e.started
    check(started is not None and started[1] == "demolitioncareerleeboatslot" and started[2] == "MOD/leeboatslot.xml",
          "launch starts the Lee Chemicals scene")
    term = Engine(dict(hq.e.reg.items()), [], None, screen=True)
    term.load("terminal.lua")
    term.e.uiScreen = 2
    term.e.screen = 2
    texts = term.draw()
    check("Required  +4   Boat slip" in texts, "the briefing shows the required bundle")
    check("Lower Fishing hut to 0.8 m" in texts, "the briefing lists the hut height")
    check("Open Boat slip 2.0 × 2.0 m" in texts, "the briefing lists the slip")
    check("Lower Casting end to 0.6 m" in texts, "the briefing lists the end screen")
    check("Bonus  +1   Club sign and posts" in texts, "the briefing shows the bonus")


def test_load_kit_and_hud():
    print("leeboatslot: load, kit, HUD")
    engine = site()
    check(shared(engine).jobError is None, "job 3 loads without errors (%s)" % shared(engine).jobError)
    engine.tick()
    check(engine.e.tools["0:blowtorch"] is True and engine.e.ammo["0:blowtorch"] == 20,
          "6 points give the blowtorch with its stock 20 fuel")
    texts = engine.draw()
    check("Fishing hut  •  3.0 m high / 0.8 m limit" in texts, "the HUD shows the hut height")
    check("Boat slip  •  2 of 3 sections blocked" in texts, "the HUD shows the blocked slip")
    check("Club sign and posts (bonus)  •  3 / 3 intact" in texts, "the HUD shows the bonus seals")
    check(list(shared(engine).supplies.values()) == [], "no cabinet on site")


def test_required_and_bonus():
    print("leeboatslot: required work, bonus and replay")
    engine = site()
    check(engine.finish() is None, "the standing hut and blocked slip refuse the handoff")
    finish_required(engine)
    engine.e.occupied[cells(engine)[2]] = 1.0 + 1.1 + 1.0  # a crate shoved to the land end, 0.8 m above the floor
    check(engine.finish() is None, "a heap left in the slip blocks the handoff")
    finish_required(engine)
    engine.e.occupied[engine.handle("dc_lee_hut_zone")] = 3.3
    check(engine.finish() is None, "the hut 1.0 m above the platform blocks the handoff")
    finish_required(engine)

    end = engine.handle("dc_casting_zone")
    engine.e.occupied[end] = 4.5
    check(engine.finish() is None, "the far screen alone blocks the handoff")
    engine.e.occupied[end] = 2.9
    check(sample(engine)[1]["pass"], "the screen passes at 0.6 m above the platform")
    engine.e.occupied[end] = 3.0
    check(engine.finish() is None, "a board falling back across the casting end reblocks it")
    finish_required(engine)

    keep = engine.handles("dc_lee_keep")
    check(len(keep) == 3, "three bonus seals: two slip posts and the sign")
    engine.e.voxels[keep[0]] = int(engine.e.entities[keep[0]].voxels * 0.5)
    awards = sample(engine)
    check(awards[1]["pass"] and not awards[2]["pass"] and shared(engine).requiredLost is False,
          "a broken slip post costs only the bonus")
    result = engine.finish()
    check(result is not None and result.points == 4 and result.gained == 4, "a required-only finish pays exactly 4")
    check("best.leeboatslot=4" in engine.reg(RECORD), "the best is saved for job 3")
    engine.tick(300)

    replay = site(dict(engine.e.reg.items()))
    finish_required(replay)
    result = replay.finish()
    check(result is not None and result.points == 5 and result.gained == 1, "a full-bonus replay pays 5 and gains 1")


def run():
    test_layout()
    test_scene()
    test_briefing()
    test_load_kit_and_hud()
    test_required_and_bonus()
