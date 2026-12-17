#version 2

#include "../probelog.lua"

function server.init()
	server.age = 0
	server.released = false
	server.done = false
end

function server.tick(dt)
	if server.done then return end
	server.age = server.age + dt
	if not server.released and server.age >= 0.6 then
		local bodies = FindBodies("probe_sign", true)
		local faces = FindShapes("probe_face", true)
		if #bodies ~= 1 or #faces ~= 1 then
			ProbeLog.result("beachbar", "A170", false, string.format("%d bodies and %d faces", #bodies, #faces))
			ProbeLog.result("beachbar", "A171", false, "Missing sign")
			server.done = true
			return
		end
		server.body, server.face = bodies[1], faces[1]
		local joints = GetShapeJoints(server.face)
		local y = GetBodyTransform(server.body).pos[2]
		local count = GetShapeVoxelCount(server.face)
		ProbeLog.result("beachbar", "A170", #joints == 2 and math.abs(y - 2) < 0.1 and count == 346
			and GetShapeBody(server.face) == server.body and IsBodyDynamic(server.body),
			string.format("%d joints, %d voxels, Y %.2f, mass %.2f kg", #joints, count, y, GetBodyMass(server.body)))
		for _, joint in ipairs(joints) do Delete(joint) end
		server.released = true
	elseif server.released and server.age >= 2.5 then
		local valid = IsHandleValid(server.body) and IsHandleValid(server.face)
		local count = valid and GetShapeVoxelCount(server.face) or 0
		local y = valid and GetBodyTransform(server.body).pos[2] or -1
		ProbeLog.result("beachbar", "A171", valid and y < 1 and count >= 329 and GetShapeBody(server.face) == server.body,
			string.format("After release %d voxels, Y %.2f", count, y))
		server.done = true
	end
end
