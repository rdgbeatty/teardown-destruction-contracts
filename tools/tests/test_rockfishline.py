"""Job 8. Mock occupied columns and stock deck pose, never water or breakability."""
from harness import Engine, RECORD, briefing_lines, check, occupy_footprint, set_footprint_share, start
from stock_layout import check_layer, check_scene

LAYER = "rockfishline-site.xml"
CAREER = ("1;best.marinaclearance=2;best.beachshade=3;best.leeboatslot=4;best.villaglass=4;"
          "best.mallaisle=5;best.cullbus=5;best.marinaboatdoor=6")
HEIGHTS = {
    "oil": (3.9, .45), "bay": (3.9, .6), "upper": (8.6, .4), "roof": (8.6, .4),
    "stair": (8.6, .4), "yard": (3, .6), "berth": (1.7, .6), "span": (4.8, .1),
}


def site():
    engine = Engine({RECORD: CAREER}, [LAYER], "rockfishline")
    engine.load("career.lua")
    for tag, (floor, limit) in HEIGHTS.items():
        engine.e.occupied[engine.handle("dc_fish_" + tag)] = floor + limit + .5
    occupy_footprint(engine, "dc_fish_hall")
    start(engine)
    check(engine.lua.globals().shared.jobError is None, "fish hall loads at 29 points")
    check(engine.finish() is None, "initial line blocks handoff")
    for tag, (floor, limit) in HEIGHTS.items():
        engine.e.occupied[engine.handle("dc_fish_" + tag)] = floor + limit
    set_footprint_share(engine, "dc_fish_hall", .85)
    return engine


def run():
    check_scene("rockfishline", "rockfishline.xml", LAYER, "rockfishline", {"dc_fish_deck": 1},
                ('size="96 9 15"', 'size="31 3 399"'))
    check_layer("rockfishline", LAYER, [
        ("dc_fish_" + tag, "dc_fish_" + tag + "_ground", limit, None)
        for tag, (_, limit) in HEIGHTS.items()
    ], ["dc_abort unbreakable", "dc_fish_supply unbreakable"])
    engine = site()
    check("Lower Oil corner to 0.45 m" in briefing_lines(engine, "rockfishline"), "precise oil limit")
    check(len(engine.handles("dc_fish_hall_column")) == 1350, "one combined hall baseline")
    set_footprint_share(engine, "dc_fish_hall", .84)
    check(engine.finish() is None, "84 percent fails")
    set_footprint_share(engine, "dc_fish_hall", .85)
    for tag, (floor, limit) in HEIGHTS.items():
        handle = engine.handle("dc_fish_" + tag)
        engine.e.occupied[handle] = floor + limit + .01
        check(engine.finish() is None, tag + " alone rejects handoff")
        engine.e.occupied[handle] = floor + limit
    cells = engine.handles("dc_fish_walk")
    check(len(cells) == 3, "three boardwalk cells")
    for cell in cells:
        engine.e.occupied[cell] = 3.2
        check(engine.finish() is None, "fresh boardwalk obstruction blocks handoff")
        engine.e.occupied[cell] = None
    result = engine.finish()
    check(result is not None and result.points == 9, "intact deck pays all nine points")
    engine = site()
    engine.e.voxels[engine.handle("dc_fish_deck")] = 100
    result = engine.finish()
    check(result is not None and result.points == 6, "a broken deck costs only the bonus")
