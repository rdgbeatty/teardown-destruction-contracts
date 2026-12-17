#version 2

#include "../probelog.lua"

local function inspect(tag, id, expected)
	local bodies = FindBodies(tag, true)
	local cores = FindShapes(tag .. "_core", true)
	if #bodies ~= 1 or #cores ~= 1 then
		ProbeLog.result("rockthreeshifts", id, false, string.format("%d bodies, %d cores", #bodies, #cores))
		return
	end
	local body, core = bodies[1], cores[1]
	local count = GetShapeVoxelCount(core)
	local y = GetBodyTransform(body).pos[2]
	local speed = VecLength(GetBodyVelocity(body))
	local mass = GetBodyMass(body)
	local ok = GetShapeBody(core) == body and IsBodyDynamic(body) and count == expected
		and math.abs(y) < 0.1 and speed <= 0.1 and mass > 0
	ProbeLog.result("rockthreeshifts", id, ok, string.format("%s mass %.1f kg, %d voxels, Y %.2f, speed %.2f",
		tag, mass, count, y, speed))
end

function server.init()
	server.age = 0
end

function server.tick(dt)
	if not server.age then return end
	server.age = server.age + dt
	if server.age >= 3 then
		inspect("probe_fish", "A230", 944)
		inspect("probe_medium", "A231", 824)
		server.age = nil
	end
end
