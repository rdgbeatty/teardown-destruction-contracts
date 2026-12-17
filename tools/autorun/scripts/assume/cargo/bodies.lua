#version 2

#include "../probelog.lua"

local function cargo(id, tag, start)
	local bodies = FindBodies(tag, true)
	local cores = FindShapes(tag .. "_core", true)
	if #bodies ~= 1 or #cores ~= 1 then
		ProbeLog.result("cargo", id, false, string.format("%d bodies and %d cores", #bodies, #cores))
		return
	end
	local body = bodies[1]
	local shift = VecLength(VecSub(GetBodyTransform(body).pos, start))
	local speed = VecLength(GetBodyVelocity(body))
	local voxels = GetShapeVoxelCount(cores[1])
	local attached = GetShapeBody(cores[1]) == body and IsBodyDynamic(body)
	ProbeLog.result("cargo", id, attached and voxels > 0 and shift < 0.25 and speed < 0.2,
		string.format("%s attached %s, %d voxels, shift %.3f, speed %.3f", tag, tostring(attached), voxels, shift, speed))
end

function server.init()
	server.age = 0
end

function server.tick(dt)
	if server.age >= 3 then return end
	server.age = server.age + dt
	if server.age >= 3 then
		cargo("A140", "probe_amp", Vec(-2, 0.02, 0))
		cargo("A250", "probe_container", Vec(2, 0.02, 0))
	end
end
