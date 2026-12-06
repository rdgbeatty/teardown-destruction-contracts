#version 2

#include "../probelog.lua"

-- Rubble height and instant feedback probes, scene probes/rubble_feedback.xml.
-- docs/assumptions/rubble-height.md A80 to A87. Every reading is logged.

local function fmt(v)
	return string.format("(%.2f %.2f %.2f)", v[1], v[2], v[3])
end

local function zone(tag)
	return FindTrigger(tag, true)
end

-- "empty" or "top 1.45", and the top (nil when empty).
local function plainTop(trigger, filter)
	local empty, high = IsTriggerEmpty(trigger, filter or false)
	if empty then
		return "empty", nil
	end
	return string.format("top %.2f", high[2]), high[2]
end

-- Events of a type, as text, and the list of their first values.
local function events(kind)
	local count = GetEventCount(kind)
	local parts = {}
	local values = {}
	for i = 1, count do
		local a, b = GetEvent(kind, i)
		values[#values + 1] = { a, b }
		parts[#parts + 1] = (type(a) == "table" and fmt(a) or tostring(a)) .. " " ..
			(type(b) == "table" and fmt(b) or tostring(b))
	end
	return count, values, table.concat(parts, "; ")
end

local function dynamicShapesNear(lower, upper)
	local shapes = QueryAabbShapes(lower, upper) or {}
	local tagged, untagged, parts = 0, 0, {}
	for i = 1, #shapes do
		if IsBodyDynamic(GetShapeBody(shapes[i])) then
			if HasTag(shapes[i], "rb_sever") then
				tagged = tagged + 1
			else
				untagged = untagged + 1
			end
			local low, high = GetShapeBounds(shapes[i])
			parts[#parts + 1] = string.format("%d vox y %.2f..%.2f%s", GetShapeVoxelCount(shapes[i]),
				low[2], high[2], HasTag(shapes[i], "rb_sever") and " tagged" or "")
		end
	end
	return tagged, untagged, table.concat(parts, ", ")
end

local function vehicleNear(lower, upper)
	local bodies = QueryAabbBodies(lower, upper) or {}
	for i = 1, #bodies do
		local vehicle = GetBodyVehicle(bodies[i])
		if vehicle ~= 0 then
			return vehicle
		end
	end
	return 0
end

function server.init()
	server.time = 0
	server.step = 0
	server.explosionLog = {}
	server.shotLog = {}
	server.shotShape = FindShape("rb_shot", true)
end

-- A85, A86, A87 and A80: readings after everything has settled.
local function readSettled()
	-- A80
	local playerPos = GetPlayerTransform(0).pos
	local column = zone("rb_player")
	local inside = IsPointInTrigger(column, VecAdd(playerPos, Vec(0, 1, 0)))
	local plainText, plain = plainTop(column, false)
	local filterText = plainTop(column, true)
	ProbeLog.result("rubble", "A80", inside and plain == nil,
		string.format("player at %s, inside %s; plain %s, filter %s", fmt(playerPos), tostring(inside), plainText, filterText))

	-- A85
	local function block(tag)
		local shape = FindShape(tag, true)
		local counted = not IsTriggerEmpty(zone(tag .. "_zone"), true)
		local body = shape ~= 0 and GetShapeBody(shape) or 0
		return counted, string.format("%s: filter %s, mass %.0f, voxels %d, dynamic %s", tag,
			counted and "counted" or "ignored", body ~= 0 and GetBodyMass(body) or -1,
			shape ~= 0 and GetShapeVoxelCount(shape) or -1, tostring(body ~= 0 and IsBodyDynamic(body)))
	end
	local woodCounted, woodText = block("rb_wood")
	local steelCounted, steelText = block("rb_steel")
	local _, bigText = block("rb_bigwood")
	ProbeLog.result("rubble", "A85", steelCounted and not woodCounted,
		woodText .. "; " .. steelText .. "; " .. bigText)

	-- A86
	local heapText, heap = plainTop(zone("rb_heap_zone"), false)
	local scatterText, scatter = plainTop(zone("rb_scatter_zone"), false)
	ProbeLog.result("rubble", "A86", heap ~= nil and heap > 0.8 and heap < 1.0 and scatter ~= nil and scatter < 0.2,
		string.format("heap plain %s (filter %s); scatter plain %s (filter %s)", heapText,
			plainTop(zone("rb_heap_zone"), true), scatterText, plainTop(zone("rb_scatter_zone"), true)))

	-- A87
	local vehicleZone = zone("rb_vehicle_zone")
	local lower, upper = GetTriggerBounds(vehicleZone)
	local vehicle = vehicleNear(VecAdd(lower, Vec(-1, -0.5, -1)), VecAdd(upper, Vec(1, 1, 1)))
	local origin, down = Vec(0, 4, 8), Vec(0, -1, 0)
	local hitPlain, distPlain = QueryRaycast(origin, down, 6)
	QueryRejectVehicle(vehicle)
	local hitReject, distReject = QueryRaycast(origin, down, 6)
	local zonePlainText = plainTop(vehicleZone, false)
	QueryRejectVehicle(vehicle)
	local zoneRejectText = plainTop(vehicleZone, false)
	ProbeLog.result("rubble", "A87", vehicle ~= 0 and hitPlain and distPlain < 3.8 and hitReject and distReject > 3.9,
		string.format("vehicle %d; ray down from y 4: plain hit %s at %.2f, with QueryRejectVehicle hit %s at %.2f; "
			.. "zone plain %s, after QueryRejectVehicle %s", vehicle, tostring(hitPlain), distPlain or -1,
			tostring(hitReject), distReject or -1, zonePlainText, zoneRejectText))
end

function server.tick(dt)
	server.time = server.time + dt
	local t = server.time

	-- A82 and A83: log events on every tick after they are set off.
	if server.step >= 2 and server.step < 4 then
		local count, values, text = events("explosion")
		if count > 0 then
			server.explosionLog[#server.explosionLog + 1] = string.format("tick %.2f: %d (%s)", t, count, text)
			for _, v in ipairs(values) do
				if type(v[1]) == "table" and VecLength(VecSub(v[1], Vec(12, 0.5, 10))) < 0.5 then
					server.explosionSeen = true
				end
			end
		end
		local shots, shotValues, shotText = events("projectilehit")
		if shots > 0 then
			server.shotLog[#server.shotLog + 1] = string.format("tick %.2f: %d (%s)", t, shots, shotText)
			for _, v in ipairs(shotValues) do
				if v[1] == server.shotShape then
					server.shotSeen = true
				end
			end
		end
	end

	if server.step == 0 and t > 0.3 then
		server.step = 1
		SetPlayerTransform(Transform(Vec(0, 0.05, 0)), 0)
	elseif server.step == 1 and t > 1.5 then
		server.step = 2
		readSettled()

		-- A84: cut the static column's top and read in the same tick.
		local staticZone = zone("rb_static_zone")
		local staticShape = FindShape("rb_static", true)
		local beforeText = plainTop(staticZone, false)
		local beforeVoxels = GetShapeVoxelCount(staticShape)
		local removed = MakeHole(Vec(8, 2.0, 0), 0.5, 0, 0, true)
		local sameText, same = plainTop(staticZone, false)
		local sameVoxels = GetShapeVoxelCount(staticShape)
		server.static = { zone = staticZone, shape = staticShape, before = beforeText, beforeVoxels = beforeVoxels,
			removed = removed, sameText = sameText, same = same, sameVoxels = sameVoxels }

		-- A81: cut clean through the tagged prop column.
		local _, _, sever = dynamicShapesNear(Vec(3.3, -0.1, -0.7), Vec(4.7, 2.3, 0.7))
		server.severBefore = sever
		MakeHole(Vec(4.0, 1.0, 0.0), 0.45, 0, 0, true)

		-- A82, A83: set them off; the events are read from this tick on.
		local sameTickBefore = GetEventCount("explosion")
		Explosion(Vec(12, 0.5, 10), 0.5)
		server.explosionSameTick = string.format("same tick: %d before, %d after", sameTickBefore, GetEventCount("explosion"))
		Shoot(Vec(12, 1, -6), Vec(0, 0, 1), "bullet", 1, 10)
		server.shotSameTick = string.format("same tick: %d", GetEventCount("projectilehit"))
	elseif server.step == 2 then
		server.step = 3
		local s = server.static
		local nextText = plainTop(s.zone, false)
		ProbeLog.result("rubble", "A84", s.removed > 0 and s.same ~= nil and s.same < 1.75 and s.sameVoxels < s.beforeVoxels,
			string.format("plain %s, voxels %d; MakeHole removed %d; same tick: plain %s, voxels %d; next tick: plain %s, voxels %d",
				s.before, s.beforeVoxels, s.removed, s.sameText, s.sameVoxels, nextText, GetShapeVoxelCount(s.shape)))
	elseif server.step == 3 and t > 4.0 then
		server.step = 4
		local tagged, untagged, after = dynamicShapesNear(Vec(3.0, -0.1, -1.5), Vec(5.0, 2.3, 1.5))
		ProbeLog.result("rubble", "A81", tagged >= 2,
			string.format("before: %s; after: %d tagged, %d untagged dynamic shapes (%s)", server.severBefore, tagged, untagged, after))
		ProbeLog.result("rubble", "A82", server.explosionSeen == true,
			string.format("%s; ticks with events: %s", server.explosionSameTick,
				#server.explosionLog > 0 and table.concat(server.explosionLog, " | ") or "none"))
		ProbeLog.result("rubble", "A83", server.shotSeen == true,
			string.format("shot shape %d; %s; ticks with events: %s", server.shotShape, server.shotSameTick,
				#server.shotLog > 0 and table.concat(server.shotLog, " | ") or "none"))
	end
end
