#version 2
#include "../probelog.lua"

function server.init()
	server.time = 0
	server.hull = FindShape("slip_probe_hull", true)
	if server.hull ~= 0 then
		server.initial = GetShapeWorldTransform(server.hull)
	end
end

function server.tick(dt)
	if server.reported then return end
	server.time = server.time + dt
	if server.time < 3 then return end
	server.reported = true
	if not server.initial or not IsHandleValid(server.hull) then
		ProbeLog.result("islaslipway", "A210", false, "missing hull")
		ProbeLog.result("islaslipway", "A211", false, "missing hull")
		return
	end
	local now = GetShapeWorldTransform(server.hull)
	local a, b = server.initial.rot, now.rot
	local dot = math.abs(a[1]*b[1] + a[2]*b[2] + a[3]*b[3] + a[4]*b[4])
	local angle = math.deg(2 * math.acos(math.min(1, dot)))
	local offset = VecLength(VecSub(now.pos, server.initial.pos))
	local count = GetShapeVoxelCount(server.hull)
	ProbeLog.result("islaslipway", "A210", offset <= 0.25 and angle <= 10 and count >= 2723,
		string.format("hull moved %.3f m, turned %.2f degrees, %d voxels", offset, angle, count))
	local _, high = GetShapeBounds(server.hull)
	local gap = 2.5 - high[2] -- World stripe 12.7, stand floor 10.2.
	ProbeLog.result("islaslipway", "A211", gap >= 0,
		string.format("hull top %.3f m, stripe gap %.3f m", high[2] + 10.2, gap))
end
