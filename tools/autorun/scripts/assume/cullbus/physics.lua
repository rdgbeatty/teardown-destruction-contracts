#version 2

#include "../probelog.lua"

-- Job 6 (cullbus) probes, scene probes/cullbus_physics.xml. docs/assumptions/job-cullbus.md A60 to A62.
-- MakeHole(position, soft, medium, hard) stands in for the tools: the sledge
-- breaks soft materials, the blowtorch cuts through weak metal too.

local function shape(tag)
	return FindShape(tag, true)
end

-- Angle in degrees between two rotations (as objectives.lua computes it).
local function quatAngle(a, b)
	local dot = math.abs(a[1] * b[1] + a[2] * b[2] + a[3] * b[3] + a[4] * b[4])
	return math.deg(2 * math.acos(math.min(1, dot)))
end

local function fmt(v)
	return string.format("(%.2f %.2f %.2f)", v[1], v[2], v[3])
end

-- Highest point of the roof compound (y), or the bottom of the box once it has fallen out.
function server.roofTop()
	local empty, high = IsTriggerEmpty(server.roofZone, false)
	return empty and 1.2 or high[2]
end

function server.init()
	server.time = 0
	server.step = 0
	server.wood = shape("cullprobe_wood")
	server.glass = shape("cullprobe_glass")
	server.metal = shape("cullprobe_metal")
	server.plates = FindShapes("cullprobe_plate", true)
	server.plate = server.plates[1] or 0
	server.roofZone = FindTrigger("cullprobe_roofzone", true)
	server.counts = {
		wood = GetShapeVoxelCount(server.wood),
		glass = GetShapeVoxelCount(server.glass),
		metal = GetShapeVoxelCount(server.metal),
		plate = GetShapeVoxelCount(server.plate),
	}
	server.plateStart = GetShapeWorldTransform(server.plate)
	server.roofStart = server.roofTop()
end

-- A60: soft-only holes break wood and glass but not metal; a medium hole cuts metal.
local function probeTiers()
	local c = server.counts
	MakeHole(Vec(-3.0, 0.2, -3.0), 0.3, 0, 0, true)
	MakeHole(Vec(-2.0, 0.2, -3.0), 0.3, 0, 0, true)
	MakeHole(Vec(-1.0, 0.2, -3.0), 0.3, 0, 0, true)
	local wood, glass, metalSoft = GetShapeVoxelCount(server.wood), GetShapeVoxelCount(server.glass), GetShapeVoxelCount(server.metal)
	MakeHole(Vec(-1.0, 0.2, -3.0), 0.3, 0.3, 0, true)
	local metalMedium = GetShapeVoxelCount(server.metal)
	ProbeLog.result("cullbus", "A60", wood < c.wood and glass < c.glass and metalSoft == c.metal and metalMedium < c.metal,
		string.format("soft hole: wood %d->%d, glass %d->%d, metal %d->%d; medium hole: metal ->%d",
			c.wood, wood, c.glass, glass, c.metal, metalSoft, metalMedium))
end

-- A62 phase 1: cut both steel posts (soft and medium radius) at 0.5 m; the wall still stands.
local function cutPosts()
	MakeHole(Vec(3.1, 0.5, -2.9), 0.25, 0.25, 0, true)
	MakeHole(Vec(4.9, 0.5, -2.9), 0.25, 0.25, 0, true)
end

-- A62 phase 2: cut the timber wall along its length at 0.5 m.
local function cutWall()
	for x = 3.3, 4.75, 0.15 do
		MakeHole(Vec(x, 0.5, -2.9), 0.25, 0, 0, true)
	end
end

function server.tick(dt)
	server.time = server.time + dt
	local t = server.time
	if server.step == 0 and t > 0.5 then
		server.step = 1
		probeTiers()
		-- A61, before the cut: one tagged shape at its authored corner.
		local at = server.plateStart.pos
		server.plateFound = #server.plates == 1 and VecLength(VecSub(at, Vec(1.2, 1.7, -3.0))) < 0.05
		server.plateFoundText = string.format("%d shape(s) tagged, at %s (authored corner 1.20 1.70 -3.00)", #server.plates, fmt(at))
		MakeHole(Vec(1.1, 0.4, -2.9), 0.2, 0, 0, true)  -- cut the timber pole
		cutPosts()
	elseif server.step == 1 and t > 2.0 then
		server.step = 2
		server.roofAfterPosts = server.roofTop()
		cutWall()
	elseif server.step == 2 and t > 4.0 then
		server.step = 3
		local valid = IsHandleValid(server.plate)
		local plateNow = valid and GetShapeWorldTransform(server.plate) or server.plateStart
		local moved = VecLength(VecSub(plateNow.pos, server.plateStart.pos))
		local turned = quatAngle(plateNow.rot, server.plateStart.rot)
		local voxels = valid and GetShapeVoxelCount(server.plate) or 0
		ProbeLog.result("cullbus", "A61", server.plateFound and valid and voxels >= server.counts.plate * 0.95
			and (moved > 0.25 or turned > 10),
			string.format("%s; after the pole cut: valid %s, voxels %d/%d, moved %.2f m, turned %.0f deg, body dynamic %s",
				server.plateFoundText, tostring(valid), voxels, server.counts.plate, moved, turned,
				tostring(valid and IsBodyDynamic(GetShapeBody(server.plate)))))

		local start = server.roofStart
		local afterPosts = server.roofAfterPosts
		local now = server.roofTop()
		local heldDrop = start - afterPosts
		local finalDrop = start - now
		ProbeLog.result("cullbus", "A62", heldDrop < 0.05 and finalDrop > 0.15,
			string.format("roof top y %.2f; posts cut, wall standing: %.2f (drop %.2f); wall cut too: %.2f (drop %.2f)",
				start, afterPosts, heldDrop, now, finalDrop))
	end
end
