"""The bays condition kind (scripts/conditions/bays.lua): load validation, the
OR between bays, the spare-bay rule and its texts, on a fixture layer with test
contracts."""

from harness import Engine, RECORD, check, start

LAYER = "tools/tests/fixtures/bays-layer.xml"  # the old job 3 bays (contract-built layer)
BAYS = ('{ { name = "Red bay", short = "Red", lane = "dc_lee_red_lane", frames = "dc_lee_red_frame" },'
        ' { name = "Blue bay", short = "Blue", lane = "dc_lee_blue_lane", frames = "dc_lee_blue_frame" } }')


def contract(conditions):
    return ('Contracts.catalog.testbays = { sceneId = "t", file = "MOD/t.xml", title = "T", sender = "S",'
            ' subject = "Bays", message = "", awards = { { name = "Bays", required = true, points = 1,'
            ' conditions = { %s } } } }' % conditions)


def condition(mode="open", bays=BAYS, frames=2):
    return ('{ kind = "bays", mode = "%s", name = "Opening", bays = %s, frames = %d,'
            ' width = 2, headroom = 2, length = 3 }' % (mode, bays, frames))


def engine_with(conditions, blocked=("red", "blue")):
    engine = Engine({RECORD: "1;best.marinaclearance=3;best.beachshade=3"}, [LAYER], "testbays")
    engine.load("career.lua", before_main=contract(conditions))
    for bay in blocked:
        for cell in engine.handles("dc_lee_%s_lane" % bay):
            engine.e.occupied[cell] = 3.0
    start(engine)
    return engine


def error(engine):
    return engine.lua.globals().shared.jobError


def status(engine):
    # Measure directly: a contract whose only award passes would otherwise
    # complete itself (job.lua's countdown) and stop sampling.
    return engine.lua.execute(
        "Objectives.tick(server.contract, server.targets, 5.1)"
        " local snapshot = Objectives.sample(server.contract, server.targets)"
        " shared.markers = snapshot.markers"
        " local row = snapshot.awards[1].conditions[1]"
        " return row.pass, row.text")


def run():
    print("bays kind: load validation")
    engine = engine_with(condition(bays='{ { name = "Red bay", short = "Red", lane = "dc_lee_red_lane",'
                                        ' frames = "dc_lee_red_frame" } }'))
    check(error(engine) == "List at least two bays for Opening.", "a single bay is rejected (%s)" % error(engine))
    engine = engine_with(condition(mode="either"))
    check(error(engine) == "Unknown bay mode for Opening.", "an unknown mode is rejected (%s)" % error(engine))
    engine = engine_with(condition(frames=3))
    check(error(engine) == "Expected 3 seals for Red bay window frames but found 2.",
          "a frame count mismatch is reported through the seal kind (%s)" % error(engine))
    engine = engine_with(condition(bays=BAYS.replace("dc_lee_blue_lane", "dc_missing_lane")))
    check(error(engine) == "Missing the lane gauge for Blue bay.",
          "a missing gauge is reported through the lane kind (%s)" % error(engine))
    engine = engine_with(condition(), blocked=("red",))
    check(error(engine) == "Blue bay is already open at the start of Opening.",
          "a bay that starts open is rejected (%s)" % error(engine))
    engine = engine_with(condition())
    check(error(engine) is None, "two blocked bays load (%s)" % error(engine))

    print("bays kind: open mode")
    red = sorted(engine.handles("dc_lee_red_lane"), key=lambda h: int(engine.e.entities[h].tags["dc_lee_red_lane"]))
    for cell in red[:4]:
        engine.e.occupied[cell] = None
    check(status(engine) == (False, "Red 3/7, Blue 7/7 blocked"), "partial progress shows per-bay counts")
    markers = list(engine.lua.globals().shared.markers.values())
    first = [m for m in markers if m.text == "Red bay blocked"][0]
    lower, upper = engine.e.entities[red[4]].lower, engine.e.entities[red[4]].upper
    check(abs(first.pos[3] - (lower[3] + upper[3]) / 2) < 1e-6, "the marker lights the first blocked cell")
    for cell in red:
        engine.e.occupied[cell] = None
    check(status(engine) == (True, "Red bay open"), "one open bay passes")
    engine.e.occupied[red[2]] = 2.7
    check(status(engine) == (False, "Red 1/7, Blue 7/7 blocked"), "rubble back in the gauge fails again (live)")

    print("bays kind: spare mode")
    engine = engine_with(condition(mode="spare"))
    frames = {bay: engine.handles("dc_lee_%s_frame" % bay) for bay in ("red", "blue")}
    engine.e.voxels[frames["red"][0]] = 1
    check(status(engine) == (True, "Red 1/2, Blue 2/2 intact"), "before a choice: achievable while a bay is intact")
    engine.e.voxels[frames["blue"][1]] = 1
    check(status(engine) == (False, "Red 1/2, Blue 1/2 intact"), "before a choice: lost once no bay is intact")
    engine.e.voxels[frames["red"][0]] = None
    for cell in engine.handles("dc_lee_red_lane"):
        engine.e.occupied[cell] = None
    check(status(engine) == (False, "Blue 1/2 intact"), "red open: only the blue frames count")
    for cell in engine.handles("dc_lee_blue_lane"):
        engine.e.occupied[cell] = None
    check(status(engine) == (True, "Red 2/2 intact"), "both open: the intact bay is the spare")
    engine.e.voxels[frames["blue"][1]] = None
    check(status(engine) == (True, "Red 2/2 intact"), "both open and intact: the first bay is the spare on a tie")

    print("bays kind: summaries")
    summary = engine.lua.execute("return Objectives.summary(Contracts.catalog.testbays.awards[1].conditions[1])")
    check(summary == "Keep all 2 window frames of the bay you leave standing", "spare summary (%s)" % summary)
