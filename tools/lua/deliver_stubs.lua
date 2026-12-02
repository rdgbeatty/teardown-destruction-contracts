-- Local stubs for unverified engine calls (A50 to A52, docs/assumptions/job-mallaisle.md),
-- used by test_kind_deliver.py and test_mallaisle.py.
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
