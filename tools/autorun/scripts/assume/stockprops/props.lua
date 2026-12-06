#version 2

#include "../probelog.lua"

-- Stock structure probes, scene probes/stock_props.xml.
-- docs/assumptions/stock-structures.md A70 to A78.
-- Every reading is logged in full whichever way it goes: these probes decide
-- how missions measure official props and rotated landmarks.

local function fmt(v)
	return string.format("(%.2f %.2f %.2f)", v[1], v[2], v[3])
end

local function trigger(tag)
	return FindTrigger(tag, true)
end

-- "occupied top 2.61" or "empty", for the filter (true) or the plain test (false).
local function occupancy(zone, filter)
	local empty, high = IsTriggerEmpty(zone, filter)
	if empty then
		return true, "empty"
	end
	return false, string.format("occupied top %.2f", high[2])
end

-- Filter and plain readings of a zone, and the filter's verdict (true = counted).
local function readZone(tag)
	local zone = trigger(tag)
	local filterEmpty, filterText = occupancy(zone, true)
	local _, plainText = occupancy(zone, false)
	return not filterEmpty, string.format("filter %s, plain %s", filterText, plainText)
end

local function bodyText(shape)
	if shape == 0 then
		return "shape not found"
	end
	local body = GetShapeBody(shape)
	local lower, upper = GetShapeBounds(shape)
	return string.format("dynamic %s, jointed to static %s, active %s, bounds %s to %s",
		tostring(IsBodyDynamic(body)), tostring(IsBodyJointedToStatic(body)),
		tostring(IsBodyActive(body)), fmt(lower), fmt(upper))
end

-- A70 to A72 and A78: read once everything has settled on the floor.
local function readStanding()
	local shelterCounted, shelterText = readZone("stockprobe_shelter_zone")
	local roof = FindShape("stockprobe_roof", true)
	local post = FindShape("stockprobe_post", true)
	local roofTop = roof ~= 0 and select(2, GetShapeBounds(roof))[2] or -1
	ProbeLog.result("stockprops", "A70", shelterCounted,
		string.format("jointed shelter: %s; roof top %.2f (authored 2.60); post: %s; roof: %s",
			shelterText, roofTop, bodyText(post), bodyText(roof)))

	local propCounted, propText = readZone("stockprobe_prop_zone")
	local _, bodyZoneText = readZone("stockprobe_body_zone")
	local staticCounted, staticText = readZone("stockprobe_static_zone")
	ProbeLog.result("stockprops", "A71", propCounted,
		string.format("prop voxbox: %s (%s); <body dynamic> block: %s; static control: %s (counted %s)",
			propText, bodyText(FindShape("stockprobe_propblock", true)), bodyZoneText,
			staticText, tostring(staticCounted)))

	local shelfCounted, shelfText = readZone("stockprobe_shelf_zone")
	local shelves = FindShapes("stockprobe_shelf", true)
	local shelf = shelves[1] or 0
	ProbeLog.result("stockprops", "A72", shelfCounted,
		string.format("built-in storage shelf: %s; %s", shelfText, bodyText(shelf)))

	ProbeLog.result("stockprops", "A78", #shelves >= 1 and shelf ~= 0 and IsBodyDynamic(GetShapeBody(shelf)),
		string.format("%d shape(s) tagged stockprobe_shelf, voxels %d",
			#shelves, shelf ~= 0 and GetShapeVoxelCount(shelf) or 0))
end

local function shapesText(tag)
	local shapes = FindShapes(tag, true)
	local parts, total = {}, 0
	for i = 1, #shapes do
		local count = GetShapeVoxelCount(shapes[i])
		total = total + count
		local lower, upper = GetShapeBounds(shapes[i])
		parts[#parts + 1] = string.format("%d voxels y %.2f to %.2f", count, lower[2], upper[2])
	end
	return #shapes, total, table.concat(parts, "; ")
end

-- A79: every dynamic shape the zone's bounds touch, with voxels, vehicle and inside flags.
local function readLoose()
	local zone = trigger("stockprobe_rubble_zone")
	local lower, upper = GetTriggerBounds(zone)
	local shapes = QueryAabbShapes(lower, upper) or {}
	local parts, chunk, scraps, vehicleShapes, unflagged = {}, false, 0, 0, 0
	for i = 1, #shapes do
		local shape = shapes[i]
		local body = GetShapeBody(shape)
		if IsBodyDynamic(body) then
			local voxels = GetShapeVoxelCount(shape)
			local vehicle = GetBodyVehicle(body) ~= 0
			local inside = IsShapeInTrigger(zone, shape)
			if vehicle then
				vehicleShapes = vehicleShapes + 1
			elseif HasTag(shape, "stockprobe_chunk") then
				chunk = inside and voxels == 500
			elseif HasTag(shape, "stockprobe_scrap") then
				scraps = scraps + ((inside and voxels == 8) and 1 or 0)
			else
				unflagged = unflagged + 1
			end
			parts[#parts + 1] = string.format("%d vox%s%s", voxels, vehicle and " vehicle" or "", inside and "" or " outside")
		end
	end
	ProbeLog.result("stockprops", "A79", chunk and scraps == 2 and vehicleShapes >= 1 and unflagged == 0,
		string.format("%d shapes in the bounds, dynamic: %s; chunk ok %s, scraps ok %d/2, vehicle shapes %d, other %d",
			#shapes, table.concat(parts, ", "), tostring(chunk), scraps, vehicleShapes, unflagged))
end

-- A75 to A77: occupancy of each turned trigger against IsPointInTrigger at its cube.
local function turnedPair(tagA, cubeA, tagB, cubeB)
	local a, b = trigger(tagA), trigger(tagB)
	local aEmpty, aText = occupancy(a, true)
	local bEmpty, bText = occupancy(b, true)
	local aPoint, bPoint = IsPointInTrigger(a, cubeA), IsPointInTrigger(b, cubeB)
	local rotated = (aEmpty ~= bEmpty) and (aPoint == not aEmpty) and (bPoint == not bEmpty)
	return rotated, string.format("%s: %s, cube point inside %s; %s: %s, cube point inside %s",
		tagA, aText, tostring(aPoint), tagB, bText, tostring(bPoint))
end

local function readTurned()
	local own, ownText = turnedPair("stockprobe_rot_a", Vec(-7, 0.2, 9), "stockprobe_rot_b", Vec(-1, 0.2, 7))
	ProbeLog.result("stockprops", "A75", own, "own rot: " .. ownText)
	local grp, grpText = turnedPair("stockprobe_grp_c", Vec(5, 0.2, 9), "stockprobe_grp_d", Vec(11, 0.2, 7))
	ProbeLog.result("stockprops", "A76", grp, "group rot: " .. grpText)

	local rotA = trigger("stockprobe_rot_a")
	local lower, upper = GetTriggerBounds(rotA)
	local halfX, halfZ = (upper[1] - lower[1]) / 2, (upper[3] - lower[3]) / 2
	local turn = GetTriggerTransform(rotA)
	local _, yaw = GetQuatEuler(turn.rot)
	ProbeLog.result("stockprops", "A77", math.abs(halfX - 1.63) < 0.05 and math.abs(halfZ - 1.63) < 0.05,
		string.format("bounds %s to %s: half extents x %.2f z %.2f (world box 1.63, unturned 0.30 and 2.00); transform yaw %.1f",
			fmt(lower), fmt(upper), halfX, halfZ, yaw))
end

function server.init()
	server.time = 0
	server.step = 0
end

function server.tick(dt)
	server.time = server.time + dt
	local t = server.time
	if server.step == 0 and t > 1.0 then
		server.step = 1
		readStanding()
		readTurned()
		readLoose()
		-- A73: cut the split column through its middle.
		local count, total, text = shapesText("stockprobe_split")
		server.splitBefore = string.format("before: %d shape(s), %d voxels (%s)", count, total, text)
		MakeHole(Vec(10.0, 1.0, 0.0), 0.3, 0, 0, true)
		-- A74: push the topple column over at its top, towards -X.
		local column = FindShape("stockprobe_topple", true)
		server.topple = column
		server.toppleBefore = column ~= 0 and select(2, GetShapeBounds(column))[2] or -1
		if column ~= 0 then
			local body = GetShapeBody(column)
			ApplyBodyImpulse(body, Vec(14.0, 1.9, 0.0), Vec(-GetBodyMass(body) * 4, 0, 0))
		end
	elseif server.step == 1 and t > 4.0 then
		server.step = 2
		local count, total, text = shapesText("stockprobe_split")
		ProbeLog.result("stockprops", "A73", count >= 2,
			string.format("%s; after the cut: %d shape(s), %d voxels (%s)", server.splitBefore, count, total, text))

		local column = server.topple
		local valid = column ~= 0 and IsHandleValid(column)
		local after = valid and select(2, GetShapeBounds(column))[2] or -1
		ProbeLog.result("stockprops", "A74", server.toppleBefore > 1.9 and after > 0 and after < 0.6,
			string.format("column top y %.2f before the push, %.2f after (valid %s)", server.toppleBefore, after, tostring(valid)))
	end
end
