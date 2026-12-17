"""Finishing a contract (scripts/job.lua) and the HUD that reports it
(scripts/hud.lua), on Muratori Beach (job 2): a required bundle (sunshade
height, deck walkway, veranda) and a keep-intact bonus (two stock roof posts).

- Every award passing starts a 5 s countdown; the contract completes if a fresh
  measurement at its end still passes them all, and anything failing cancels it.
- Once the required work is done, any crew member can hold interact for 1.5 s
  while aiming at nothing usable to finish early.
"""

from harness import RECORD, check, job, start

REGISTRY = {RECORD: "1;best.marinaclearance=2;mail.marinaclearance=1;mail.beachshade=1"}
DT = 1 / 60


def beach(multiplayer=False, players=(0,)):
    engine = job(dict(REGISTRY), "beachshade", "beach-shade.xml", multiplayer=multiplayer, players=players)
    engine.zone = engine.handle("dc_beach_shade_zone")
    engine.lanes = sorted(engine.handles("dc_beach_lane"),
                          key=lambda h: int(engine.e.entities[h].tags["dc_beach_lane"]))
    engine.rails = engine.handles("dc_beach_post")
    engine.e.occupied[engine.zone] = 6.8
    engine.e.occupied[engine.handle("dc_veranda_zone")] = 6.4
    start(engine)
    return engine


def shared(engine):
    return engine.lua.globals().shared


def do_required(engine):
    engine.e.occupied[engine.zone] = 4.6
    engine.e.occupied[engine.handle("dc_veranda_zone")] = None


def break_rail(engine):
    rail = engine.rails[0]
    engine.e.voxels[rail] = int(engine.e.entities[rail].voxels * 0.9)


def seconds(engine, count):
    engine.tick(int(round(count / DT)), dt=DT)


def test_countdown():
    print("Job finish: every award passing completes after a countdown")
    engine = beach()
    texts = engine.draw()
    check("Finish every amber item. The job completes when all are green." in texts,
          "the HUD asks for the amber items first")
    check("Required work done" not in texts, "no banner before the required work")
    do_required(engine)
    seconds(engine, 1.05)
    check(shared(engine).autoFinishIn == 5, "the countdown starts at 5 (%s)" % shared(engine).autoFinishIn)
    texts = engine.draw()
    check("All objectives complete" in texts and "Contract complete in 5" in texts, "the banner shows the countdown")
    seconds(engine, 2)
    check(shared(engine).autoFinishIn == 3 and shared(engine).result is None, "it counts down")
    seconds(engine, 3.1)
    result = shared(engine).result
    check(result is not None and result.points == 4 and result.allPass, "the contract completes with full marks")
    check("best.beachshade=4" in engine.reg(RECORD), "the best is saved")
    check("Contract complete: full marks" in engine.draw(), "the result card says full marks")


def test_countdown_cancelled():
    print("Job finish: a loss during the countdown cancels it")
    engine = beach()
    do_required(engine)
    seconds(engine, 1.05)
    check(shared(engine).autoFinishIn == 5, "the countdown starts")
    seconds(engine, 3)
    break_rail(engine)
    seconds(engine, 2.1)
    check(shared(engine).result is None and shared(engine).autoFinishIn is None,
          "a rail broken before the end cancels it (%s)" % shared(engine).autoFinishIn)
    texts = engine.draw()
    check("Required work done" in texts and any("Hold interact (E)" in t for t in texts),
          "the banner falls back to the early finish")
    seconds(engine, 20)
    check(shared(engine).result is None, "it does not complete on its own with the bonus lost")


def test_hold_to_finish():
    print("Job finish: hold interact to finish early")
    engine = beach()
    engine.e.aim[0] = 0
    engine.hold(0, "interact", 2)
    check(shared(engine).result is None and shared(engine).finishHold is None,
          "holding does nothing before the required work is done")
    do_required(engine)
    break_rail(engine)
    seconds(engine, 1.05)
    check(shared(engine).requirementsMet and not shared(engine).allPass, "required done, bonus lost")
    engine.hold(0, "interact", 0.75)
    check(shared(engine).finishHold == 0.5, "the hold shows its progress (%s)" % shared(engine).finishHold)
    engine.tick()
    check(shared(engine).finishHold is None, "letting go resets the hold")
    engine.e.aim[0] = engine.rails[1]
    engine.hold(0, "interact", 2)
    check(shared(engine).result is None, "aiming at a body does not finish")
    result = engine.finish()
    check(result is not None and result.points == 3 and not result.allPass, "a held finish pays the required 3")
    check(result.finishedBy is None, "solo results do not name the player")


def test_hold_requires_fresh_measurement():
    print("Job finish: the hold takes a fresh measurement")
    engine = beach()
    do_required(engine)
    break_rail(engine)
    seconds(engine, 1.05)
    engine.e.aim[0] = 0
    # The 1 s sample runs about 0.95 s into the hold; the shade falls after it.
    engine.hold(0, "interact", 1.0)
    engine.e.occupied[engine.lanes[1]] = 5.5  # the shade fell into the walkway
    engine.hold(0, "interact", 0.6)
    check(shared(engine).result is None, "rubble since the last sample blocks the finish")
    check("Complete every required item before finishing." in engine.draw(), "the HUD says why")


def test_coop_finish():
    print("Job finish: any crew member can finish in co-op")
    engine = beach(multiplayer=True, players=(1, 2))
    do_required(engine)
    break_rail(engine)
    seconds(engine, 1.05)
    engine.e.aim[2] = 0
    engine.e.aim[1] = engine.rails[1]
    engine.hold(2, "interact", 1.6)
    result = shared(engine).result
    check(result is not None and result.finishedBy == "Player2", "a non-host player finishes (%s)" % (result and result.finishedBy))
    check("Finished by Player2" in engine.draw(), "the result card names who finished")


def run():
    test_countdown()
    test_countdown_cancelled()
    test_hold_to_finish()
    test_hold_requires_fresh_measurement()
    test_coop_finish()
