#version 2

#include "../probelog.lua"

-- Deliver kind assumptions A50 to A54 (docs/assumptions/job-mallaisle.md).
local dropPos = Vec(0, 1.2, -3)
local deckLocal = Vec(-0.5, 0.1, -0.3)

local function v(p)
	return string.format("(%.3f %.3f %.3f)", p[1], p[2], p[3])
end

local function near(a, b, tolerance)
	return VecLength(VecSub(a, b)) <= tolerance
end

function server.init()
	server.time = 0
	server.step = 0
	server.drop = FindBody("probe_cart_drop", true)
	server.dropCore = FindShape("probe_cart_drop_core", true)
	server.stand = FindBody("probe_cart_stand", true)
	server.standCore = FindShape("probe_cart_stand_core", true)

	local t = GetBodyTransform(server.drop)
	server.startRot = t.rot
	ProbeLog.result("deliver", "A50a", near(t.pos, dropPos, 0.05),
		"GetBodyTransform at init is the <body> pos: " .. v(t.pos) .. " authored " .. v(dropPos))
	local localPos = GetShapeLocalTransform(server.dropCore).pos
	ProbeLog.result("deliver", "A50b", near(localPos, deckLocal, 0.02),
		"a child voxbox's local pos is its authored pos in the body frame: " .. v(localPos) .. " authored " .. v(deckLocal))

	local bodies = FindBodies("probe_cart_stand", true)
	local cores = FindShapes("probe_cart_stand_core", true)
	ProbeLog.result("deliver", "A52", #bodies == 1 and #cores == 1 and GetShapeBody(cores[1]) == server.stand
		and IsBodyDynamic(server.stand),
		string.format("FindBodies %d, FindShapes %d, GetShapeBody %s body %s, dynamic %s",
			#bodies, #cores, tostring(cores[1] and GetShapeBody(cores[1])), tostring(server.stand),
			tostring(IsBodyDynamic(server.stand))))
	server.standVoxels = GetShapeVoxelCount(server.standCore)
	ProbeLog.line("deliver", string.format("A54 info: stock cart mass %.1f kg, deck voxels %d",
		GetBodyMass(server.stand), server.standVoxels))
end

function server.tick(dt)
	server.time = server.time + dt
	if server.step == 0 and server.time > 0.3 then
		server.step = 1
		local speed = VecLength(GetBodyVelocity(server.drop))
		ProbeLog.result("deliver", "A51a", speed > 0.5,
			string.format("a falling body reads a velocity: %.2f m/s at %.2f s", speed, server.time))
		local center = TransformToParentPoint(GetShapeWorldTransform(server.standCore), Vec(0.5, 0.05, 0.3))
		server.holeAt = center
		MakeHole(center, 0.25, 0.25, 0.25)
	elseif server.step == 1 and server.time > 1.5 then
		server.step = 2
		local voxels = IsHandleValid(server.standCore) and GetShapeVoxelCount(server.standCore) or -1
		ProbeLog.result("deliver", "A53", voxels >= 0 and voxels < server.standVoxels
			and GetShapeBody(server.standCore) == server.stand,
			string.format("after MakeHole at %s the core keeps its handle and body (%s) with %d of %d voxels",
				v(server.holeAt), tostring(GetShapeBody(server.standCore) == server.stand), voxels, server.standVoxels))
	elseif server.step == 2 and server.time > 4.5 then
		server.step = 3
		local speed = VecLength(GetBodyVelocity(server.drop))
		local spin = VecLength(GetBodyAngularVelocity(server.drop))
		ProbeLog.result("deliver", "A51b", speed <= 0.1 and spin <= 0.2,
			string.format("a settled body reads at rest: %.3f m/s, %.3f rad/s", speed, spin))
		local t = GetBodyTransform(server.drop)
		local mapped = TransformToParentPoint(t, deckLocal)
		local shape = GetShapeWorldTransform(server.dropCore).pos
		local up = QuatRotateVec(t.rot, Vec(0, 1, 0))
		local upMapped = VecSub(TransformToParentPoint(t, Vec(0, 1, 0)), t.pos)
		local turned = 2 * math.deg(math.acos(math.min(1, math.abs(t.rot[1] * server.startRot[1] + t.rot[2] * server.startRot[2]
			+ t.rot[3] * server.startRot[3] + t.rot[4] * server.startRot[4]))))
		ProbeLog.result("deliver", "A50c", near(mapped, shape, 0.02) and near(up, upMapped, 0.01),
			"after landing: TransformToParentPoint(body, deck) " .. v(mapped) .. " deck shape " .. v(shape)
			.. ", up " .. v(up) .. " vs " .. v(upMapped) .. string.format(", body turned %.0f deg since init", turned))
	end
end
