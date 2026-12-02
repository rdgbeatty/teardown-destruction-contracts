"""The deliver condition kind (scripts/conditions/deliver.lua) on a small test layer.

The mock engine (mock_engine.ENGINE) models only verified behaviour, so this file
stubs the engine calls the kind needs that are still Unverified, each named by
its assumption ID in docs/assumptions/job-mallaisle.md:
  A50  GetBodyTransform with rotation, TransformToParentPoint, QuatRotateVec,
       TransformToLocalTransform (pure transform maths)
  A51  GetBodyVelocity, GetBodyAngularVelocity (engine.velocity / engine.spin)
  A52  GetShapeBody (engine.shapeBody)
DELIVER_STUBS is also used by test_mallaisle.py.
"""

import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import Engine, RECORD, check, start  # noqa: E402

DELIVER_STUBS = r"""
local E = engine
E.velocity = E.velocity or {}
E.spin = E.spin or {}
E.shapeBody = E.shapeBody or {}
local function qmul(a, b)
	return { a[4] * b[1] + a[1] * b[4] + a[2] * b[3] - a[3] * b[2],
		a[4] * b[2] - a[1] * b[3] + a[2] * b[4] + a[3] * b[1],
		a[4] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[4],
		a[4] * b[4] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3] }
end
-- A50: transform maths.
function QuatRotateVec(q, v)
	local tx = 2 * (q[2] * v[3] - q[3] * v[2])
	local ty = 2 * (q[3] * v[1] - q[1] * v[3])
	local tz = 2 * (q[1] * v[2] - q[2] * v[1])
	return { v[1] + q[4] * tx + (q[2] * tz - q[3] * ty),
		v[2] + q[4] * ty + (q[3] * tx - q[1] * tz),
		v[3] + q[4] * tz + (q[1] * ty - q[2] * tx) }
end
function TransformToParentPoint(t, p) return VecAdd(t.pos, QuatRotateVec(t.rot, p)) end
function TransformToLocalTransform(parent, child)
	local inverse = { -parent.rot[1], -parent.rot[2], -parent.rot[3], parent.rot[4] }
	return Transform(QuatRotateVec(inverse, VecSub(child.pos, parent.pos)), qmul(inverse, child.rot))
end
-- A50: a body's pose, with the rotation a test sets in engine.entities[h].rot.
function GetBodyTransform(h)
	local e = E.entities[h]
	local r = e.rot
	return Transform({ e.pos[1], e.pos[2], e.pos[3] }, r and { r[1], r[2], r[3], r[4] } or Quat())
end
-- A51: velocities a test sets.
function GetBodyVelocity(h) return E.velocity[h] or Vec() end
function GetBodyAngularVelocity(h) return E.spin[h] or Vec() end
-- A52: the body a test assigns to a shape.
function GetShapeBody(h) return E.shapeBody[h] or 0 end
"""

LAYER = """<prefab version="2.0.0">
<group name="deliver test">
		<body tags="dc_handoff" pos="0 0 0"><voxbox pos="0 0 0" size="2 2 2"/></body>
		<location tags="dc_handoff_marker" pos="0 2 0"/>
		<trigger tags="dc_test_bay" pos="10 0 0" type="box" size="2 1.5 2"/>
		<body tags="dc_test_crate" pos="0 0 0" dynamic="true">
			<voxbox tags="dc_test_core" pos="-.5 0 -.5" size="10 5 10"/>
			<voxbox tags="dc_test_trim" pos="-.5 .5 -.5" size="10 1 1"/>
		</body>
		<body tags="dc_test_decoy" pos="10 0 0" dynamic="true">
			<voxbox pos="-.5 0 -.5" size="10 5 10"/>
		</body>
</group>
</prefab>
"""

POINTS = "{ { -0.5, 0, -0.5 }, { 0.5, 0, 0.5 }, { -0.5, 0.6, 0.5 }, { 0.5, 0.6, -0.5 } }"


def contract(extra="", item="dc_test_crate", points=POINTS):
    return ('Contracts.catalog.testdeliver = { sceneId = "t", file = "MOD/t.xml", title = "T", sender = "S",'
            ' subject = "Deliver", message = "", awards = { { name = "Deliver the crate", required = true, points = 2,'
            ' conditions = { { kind = "deliver", name = "Crate", item = "%s", destination = "dc_test_bay",'
            ' place = "the test bay", points = %s%s } } } } }' % (item, points, extra))


class Site:
    def __init__(self, layer_path, extra="", **kwargs):
        self.engine = Engine({RECORD: "1;best.marinaclearance=2"}, [layer_path], "testdeliver", extra_lua=DELIVER_STUBS)
        self.engine.load("career.lua", before_main=contract(extra, **kwargs))
        e = self.engine
        self.crate = e.handle("dc_test_crate", "body")
        self.core = e.handle("dc_test_core")
        self.trim = e.handle("dc_test_trim")
        e.e.shapeBody[self.core] = self.crate
        e.e.shapeBody[self.trim] = self.crate
        start(e)
        self.g = e.lua.globals()

    def move(self, x, y, z, rot=None):
        e = self.engine
        for handle, offset in ((self.crate, (0, 0, 0)), (self.core, (-0.5, 0, -0.5)), (self.trim, (-0.5, 0.5, -0.5))):
            e.e.entities[handle].pos = e.lua.table_from([x + offset[0], y + offset[1], z + offset[2]])
        e.e.entities[self.crate].rot = e.lua.table_from(rot) if rot else None

    def status(self):
        return self.engine.lua.execute(
            "local s = Objectives.sample(server.contract, server.targets)"
            " return s.awards[1].conditions[1].text, s.awards[1].conditions[1].pass, #s.markers")

    def submit(self):
        e = self.engine
        e.e.aim[0] = e.handle("dc_handoff")
        e.press(0, "interact")
        e.tick()
        return self.g.shared.result


def run():
    print("Deliver kind")
    folder = tempfile.mkdtemp()
    layer = os.path.join(folder, "deliver-test.xml")
    with open(layer, "w", encoding="utf-8") as handle:
        handle.write(LAYER)

    site = Site(layer, extra=', core = "dc_test_core", trim = "dc_test_trim", dwell = 2, tilt = 25')
    g = site.g
    check(g.shared.jobError is None, "a deliver contract loads (%s)" % g.shared.jobError)
    summary = site.engine.lua.execute("return Objectives.summary(Contracts.catalog.testdeliver.awards[1].conditions[1])")
    check(summary == "Park Crate in the test bay", "briefing line (%s)" % summary)
    text, passed, markers = site.status()
    check(text == "10.0 m from the test bay" and not passed and markers == 2,
          "away from the bay: distance, a bay marker and an item marker (%s, %s markers)" % (text, markers))
    check(site.submit() is None, "the handoff is refused while the item is away")

    site.move(10, 0, 0)
    site.engine.e.velocity[site.crate] = site.engine.lua.table_from([0.5, 0, 0])
    site.engine.tick(180)
    text, passed, _ = site.status()
    check(text == "Settling" and not passed, "inside but moving does not count (%s)" % text)
    site.engine.e.velocity[site.crate] = None
    site.engine.tick(60)
    text, passed, _ = site.status()
    check(text == "Settling" and not passed, "1 s at rest is not enough (%s)" % text)
    site.engine.tick(61)
    text, passed, markers = site.status()
    check(text == "Parked" and passed and markers == 1, "2 s at rest inside parks the item (%s)" % text)

    site.move(10.8, 0, 0)
    text, passed, _ = site.status()
    check(text == "2 of 4 marks outside" and not passed, "a fresh evaluation sees marks outside the bay (%s)" % text)
    site.move(10, 0, 0)
    site.engine.e.spin[site.crate] = site.engine.lua.table_from([0, 1, 0])
    site.engine.tick(150)
    text, passed, _ = site.status()
    check(text == "Settling", "a spinning item is not at rest (%s)" % text)
    site.engine.e.spin[site.crate] = None
    site.engine.tick(125)
    check(site.status()[0] == "Parked", "parked again after settling")

    site.engine.e.voxels[site.core] = int(500 * 0.9)
    text, passed, _ = site.status()
    check(text == "Damaged" and not passed, "a core below 95%% of its voxels fails (%s)" % text)
    site.engine.e.voxels[site.core] = None
    site.engine.e.shapeBody[site.core] = 0
    check(site.status()[0] == "Damaged", "a core knocked off the item fails")
    site.engine.e.shapeBody[site.core] = site.crate
    site.engine.e.entities[site.trim].pos = site.engine.lua.table_from([9.5, 0.9, -0.5])
    check(site.status()[0] == "Damaged", "a trim seal displaced 0.4 m on the item fails")
    site.engine.e.entities[site.trim].pos = site.engine.lua.table_from([9.5, 0.5, -0.5])
    check(site.status()[0] == "Parked", "the restored item parks")

    # Still holding at handoff: moving it out just before submitting fails.
    site.move(4, 0, 0)
    check(site.submit() is None, "the handoff takes a fresh measurement: an item moved away fails")
    site.move(10, 0, 0)
    site.engine.tick(130)
    result = site.submit()
    check(result is not None and result.points == 2, "a parked item pays at handoff")

    # Pose check, on an item without trim (the mock's shape transforms do not rotate).
    tilt = Site(layer, extra=', core = "dc_test_core", tilt = 25')
    half = math.radians(40) / 2
    tilt.move(10, 0.5, 0, rot=[0, 0, math.sin(half), math.cos(half)])
    tilt.engine.tick(130)
    text, passed, _ = tilt.status()
    check(text == "Not upright" and not passed, "an item tipped 40 degrees is not parked (%s)" % text)
    half = math.radians(90) / 2
    tilt.move(10, 0, 0, rot=[0, math.sin(half), 0, math.cos(half)])
    tilt.engine.tick(130)
    check(tilt.status()[0] == "Parked", "an item turned 90 degrees about the vertical is parked")
    tilt.engine.e.entities[tilt.crate].deleted = True
    text, passed, markers = tilt.status()
    check(text == "Lost" and not passed and markers == 1, "a deleted item reads Lost")
    lost = tilt.engine.lua.execute("return Objectives.sample(server.contract, server.targets).requiredLost")
    check(lost is False, "deliver is not a permanentLoss kind: a failed required delivery offers no retry")

    # Only the named item scores: the decoy sits in the bay from the start.
    named = Site(layer)
    named.engine.tick(130)
    check(named.status()[0] == "10.0 m from the test bay", "another body in the bay does not count")
    double = Engine({}, [layer], "testdeliver", extra_lua=DELIVER_STUBS)
    double.load("career.lua", before_main=contract())
    double.e.entities[double.handle("dc_test_decoy")].tags["dc_test_crate"] = ""
    start(double)
    check(double.lua.globals().shared.jobError is not None, "two bodies with the item tag fail to load")
    few = Engine({}, [layer], "testdeliver", extra_lua=DELIVER_STUBS)
    few.load("career.lua", before_main=contract(points="{ { 0, 0, 0 } }"))
    start(few)
    error = few.lua.globals().shared.jobError
    check(error is not None and "two or more" in error, "one marked extremity fails to load (%s)" % error)
    missing = Engine({}, [layer], "testdeliver", extra_lua=DELIVER_STUBS)
    missing.load("career.lua", before_main=contract(', core = "dc_test_core"'))
    start(missing)
    check(missing.lua.globals().shared.jobError is not None, "a core seal that is not on the item fails to load")
