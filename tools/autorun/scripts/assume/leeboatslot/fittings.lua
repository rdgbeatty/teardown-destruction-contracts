#version 2

#include "../probelog.lua"

-- Job 3 (leeboatslot) fittings probe, scene probes/leeboatslot_fittings.xml.
--   A30  template="metal" is material "metal": a soft-only hole (the sledge's class)
--        leaves it, a soft+medium hole (the torch's class) cuts it; wood takes a soft hole.
--   A31  a static steel bar whose only support (a timber post) is destroyed falls dynamic.
--   A32  the piece of a static steel bar cut free between two supports falls away.
--   A34a a loose 0.6 x 0.4 x 0.4 m wood crate blocks IsTriggerEmpty(cell, true).
--   A34b a loose 2 m x 0.1 x 0.1 m steel strap piece blocks IsTriggerEmpty(cell, true).

local source = "leeboatslot"

local function centre(shape)
	local lower, upper = GetShapeBounds(shape)
	return VecLerp(lower, upper, 0.5)
end

local function fmt(v)
	return string.format("(%.2f %.2f %.2f)", v[1], v[2], v[3])
end

function server.init()
	server.time = 0
	server.step = 0
	server.metal = FindShape("lee_metal", true)
	server.wood = FindShape("lee_wood", true)
	server.post = FindShape("lee_post", true)
	server.freed = FindShape("lee_freed", true)
	server.cut = FindShape("lee_cut", true)
	server.freedStart = centre(server.freed)
end

local function cutFittings()
	-- A30: materials and hole classes.
	local metalAt = centre(server.metal)
	local woodAt = centre(server.wood)
	local metalType = GetShapeMaterialAtPosition(server.metal, metalAt)
	local woodType = GetShapeMaterialAtPosition(server.wood, woodAt)
	local metalVoxels = GetShapeVoxelCount(server.metal)
	local softOnMetal = MakeHole(metalAt, 0.3, 0, 0, true)
	local softOnWood = MakeHole(woodAt, 0.3, 0, 0, true)
	local mediumOnMetal = MakeHole(metalAt, 0.15, 0.15, 0, true)
	ProbeLog.result(source, "A30", metalType == "metal" and woodType == "wood" and softOnMetal == 0
		and softOnWood > 0 and mediumOnMetal > 0,
		string.format("materials %s/%s; soft hole r0.3 cut %d of %d metal voxels and %d wood voxels;"
			.. " soft+medium hole r0.15 cut %d metal voxels", metalType, woodType, softOnMetal, metalVoxels,
			softOnWood, mediumOnMetal))

	-- A31: destroy the post under the bar with soft holes (the bar is metal, A30).
	local lower, upper = GetShapeBounds(server.post)
	server.postCut = 0
	for y = lower[2] + 0.1, upper[2] + 0.05, 0.2 do
		server.postCut = server.postCut + MakeHole(Vec((lower[1] + upper[1]) / 2, y, (lower[3] + upper[3]) / 2), 0.4, 0, 0, true)
	end
	server.postLeft = IsHandleValid(server.post) and GetShapeVoxelCount(server.post) or 0

	-- A32: two torch-class cuts across the bar, 0.6 m in from each support.
	lower, upper = GetShapeBounds(server.cut)
	local y, z = (lower[2] + upper[2]) / 2, (lower[3] + upper[3]) / 2
	server.cutVoxels = MakeHole(Vec(12.65, y, z), 0.12, 0.12, 0, true) + MakeHole(Vec(13.65, y, z), 0.12, 0.12, 0, true)
end

local function report()
	-- A31
	local body = IsHandleValid(server.freed) and GetShapeBody(server.freed) or 0
	local now = body ~= 0 and centre(server.freed) or Vec()
	local dynamic = body ~= 0 and IsBodyDynamic(body)
	ProbeLog.result(source, "A31", dynamic and now[2] < server.freedStart[2] - 0.3,
		string.format("post cut %d voxels (%d left); bar body %d dynamic %s, centre %s -> %s", server.postCut,
			server.postLeft, body, tostring(dynamic), fmt(server.freedStart), fmt(now)))

	-- A32: no static shape may remain where the middle piece was.
	local static, dynamicCount = 0, 0
	for _, shape in ipairs(QueryAabbShapes(Vec(12.8, 1.45, -0.05), Vec(13.5, 1.65, 0.15)) or {}) do
		if IsBodyDynamic(GetShapeBody(shape)) then
			dynamicCount = dynamicCount + 1
		else
			static = static + 1
		end
	end
	ProbeLog.result(source, "A32", server.cutVoxels > 0 and static == 0,
		string.format("cuts removed %d voxels; shapes left at the middle: %d static, %d dynamic",
			server.cutVoxels, static, dynamicCount))

	-- A34
	local crate = FindBody("lee_crate", true)
	local crateEmpty = IsTriggerEmpty(FindTrigger("lee_gauge_crate", true), true)
	ProbeLog.result(source, "A34a", not crateEmpty,
		string.format("crate body dynamic %s; demolition-filtered cell empty %s", tostring(IsBodyDynamic(crate)),
			tostring(crateEmpty)))
	local strap = FindBody("lee_strap", true)
	local strapEmpty = IsTriggerEmpty(FindTrigger("lee_gauge_strap", true), true)
	ProbeLog.result(source, "A34b", not strapEmpty,
		string.format("strap body dynamic %s; demolition-filtered cell empty %s", tostring(IsBodyDynamic(strap)),
			tostring(strapEmpty)))
end

function server.tick(dt)
	server.time = server.time + dt
	if server.step == 0 and server.time > 1 then
		server.step = 1
		cutFittings()
	elseif server.step == 1 and server.time > 3.5 then
		server.step = 2
		report()
	end
end
