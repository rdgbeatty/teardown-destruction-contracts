#version 2

#include "../probelog.lua"

-- Job 6 (cullbus) side gate probes, scene probes/cullbus_gate.xml.
-- docs/assumptions/job-cullbus.md A311 to A313. MakeHole(position, soft, medium,
-- hard) with only a soft radius stands in for the sledge.

-- Angle in degrees between two rotations (as objectives.lua computes it).
local function quatAngle(a, b)
	local dot = math.abs(a[1] * b[1] + a[2] * b[2] + a[3] * b[3] + a[4] * b[4])
	return math.deg(2 * math.acos(math.min(1, dot)))
end

local function fmt(v)
	return string.format("(%.2f %.2f %.2f)", v[1], v[2], v[3])
end

-- Total voxels and a description of every shape still carrying the run's tag.
local function runPieces()
	local total, parts = 0, {}
	for _, shape in ipairs(FindShapes("gateprobe_run", true)) do
		local voxels = GetShapeVoxelCount(shape)
		total = total + voxels
		if voxels > 0 then
			parts[#parts + 1] = string.format("%d vox at %s dynamic %s", voxels,
				fmt(GetShapeWorldTransform(shape).pos), tostring(IsBodyDynamic(GetShapeBody(shape))))
		end
	end
	return total, table.concat(parts, "; ")
end

function server.init()
	server.time = 0
	server.step = 0
	server.run = FindShape("gateprobe_run", true)
	server.ret = FindShape("gateprobe_return", true)
	server.cell = FindTrigger("gateprobe_cell", true)
	server.runVoxels = GetShapeVoxelCount(server.run)
	server.retVoxels = GetShapeVoxelCount(server.ret)
	server.retStart = GetShapeWorldTransform(server.ret)
end

-- The full-height gate: soft holes 0.35 m in radius on a 0.3 m grid through the
-- middle of the run, x -1.5..1.5 and y 0.15..2.25 (reaching about x +-1.85, y 2.6).
local function cutGate()
	for x = -1.5, 1.501, 0.3 do
		for y = 0.15, 2.251, 0.3 do
			MakeHole(Vec(x, y, 0.2), 0.35, 0, 0, true)
		end
	end
end

function server.tick(dt)
	server.time = server.time + dt
	local t = server.time
	if server.step == 0 and t > 0.5 then
		server.step = 1
		local filterEmpty = IsTriggerEmpty(server.cell, true)
		server.blockedBefore = not filterEmpty
		-- A311: one soft hole in the middle of the run.
		MakeHole(Vec(0, 1.2, 0.2), 0.3, 0, 0, true)
		local after = GetShapeVoxelCount(server.run)
		ProbeLog.result("cullbus", "A311", after < server.runVoxels,
			string.format("fence brush run %d voxels, after one soft 0.3 m hole %d", server.runVoxels, after))
		cutGate()
	elseif server.step == 1 and t > 3.5 then
		server.step = 2
		local valid = IsHandleValid(server.ret)
		local now = valid and GetShapeWorldTransform(server.ret) or server.retStart
		local moved = VecLength(VecSub(now.pos, server.retStart.pos))
		local turned = quatAngle(now.rot, server.retStart.rot)
		local voxels = valid and GetShapeVoxelCount(server.ret) or 0
		local total, pieces = runPieces()
		ProbeLog.result("cullbus", "A312", valid and voxels >= server.retVoxels * 0.95 and moved <= 0.25 and turned <= 10,
			string.format("return: valid %s, voxels %d/%d, moved %.2f m, turned %.1f deg, at %s; run left %d/%d: %s",
				tostring(valid), voxels, server.retVoxels, moved, turned, fmt(now.pos), total, server.runVoxels, pieces))

		local filterEmpty = IsTriggerEmpty(server.cell, true)
		local plainEmpty, high = IsTriggerEmpty(server.cell, false)
		ProbeLog.result("cullbus", "A313", server.blockedBefore and filterEmpty and plainEmpty,
			string.format("cell blocked before the cut %s; after: filter empty %s, plain empty %s%s",
				tostring(server.blockedBefore), tostring(filterEmpty), tostring(plainEmpty),
				plainEmpty and "" or (" highest " .. fmt(high))))
	end
end
