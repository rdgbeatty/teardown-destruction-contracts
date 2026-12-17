#version 2
#include "../probelog.lua"

function server.init()
	server.time = 0
	server.lamp = FindShape("half_probe_light", true)
	if server.lamp ~= 0 then
		server.initial = GetShapeWorldTransform(server.lamp)
	end
end

function server.tick(dt)
	if server.reported then return end
	server.time = server.time + dt
	if server.time < 2 then return end
	server.reported = true
	local empty, high = IsTriggerEmpty(FindTrigger("half_probe_floor", true), false)
	local y = empty and 0 or high[2]
	local gauge = FindTrigger("half_probe_gauge", true)
	local clear = IsTriggerEmpty(gauge, true) and IsTriggerEmpty(gauge, false)
	ProbeLog.result("cullhalfhouse", "A200", clear and math.abs(y - 0.4) < 0.01,
		string.format("foundation top %.3f m, gauge empty %s", y, tostring(clear)))
	if not server.initial or not IsHandleValid(server.lamp) then
		ProbeLog.result("cullhalfhouse", "A201", false, "missing work light")
		return
	end
	local now = GetShapeWorldTransform(server.lamp)
	local a, b = server.initial.rot, now.rot
	local dot = math.abs(a[1]*b[1] + a[2]*b[2] + a[3]*b[3] + a[4]*b[4])
	local turn = math.deg(2 * math.acos(math.min(1, dot)))
	local offset = VecLength(VecSub(now.pos, server.initial.pos))
	local count = GetShapeVoxelCount(server.lamp)
	ProbeLog.result("cullhalfhouse", "A201", offset <= 0.25 and turn <= 10 and count >= 440,
		string.format("light drift %.3f m, turn %.2f degrees, %d voxels", offset, turn, count))
end
