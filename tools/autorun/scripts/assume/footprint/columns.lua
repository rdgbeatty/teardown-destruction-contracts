#version 2

#include "../probelog.lua"

-- Footprint kind probes A40 to A46 (probes/footprint_columns.xml). The kind
-- tests thin column triggers with IsTriggerEmpty(column, true); each check
-- below prints what it measured so a failure can be read from the log.

local source = "footprint"

local function tagged(tag)
	local list = FindTriggers(tag, true)
	table.sort(list, function(a, b)
		return (tonumber(GetTagValue(a, tag)) or 0) < (tonumber(GetTagValue(b, tag)) or 0)
	end)
	return list
end

-- "occ@1.50" or "empty" for the demolition filter, with the plain test after a slash.
local function probe(trigger)
	local empty, top = IsTriggerEmpty(trigger, true)
	local plainEmpty, plainTop = IsTriggerEmpty(trigger, false)
	local text = (empty and "empty" or string.format("occ@%.2f", top[2]))
		.. "/" .. (plainEmpty and "empty" or string.format("occ@%.2f", plainTop[2]))
	return not empty, text, not plainEmpty
end

local function row(triggers)
	local states, texts = {}, {}
	for index, trigger in ipairs(triggers) do
		local occupied, text = probe(trigger)
		states[index] = occupied
		texts[index] = index .. ":" .. text
	end
	return states, table.concat(texts, " ")
end

function server.init()
	server.time = 0
	server.step = 0
	server.wall = tagged("fp_wall")
	server.fall = tagged("fp_fall")
end

local function damage()
	-- A40: a slot through wall column 4 (x 0.75 to 1.0), stacked small holes from
	-- y 0.4 to 1.6 centred on the column.
	server.wallBefore, server.wallBeforeText = row(server.wall)
	local removed = 0
	for y = 0.4, 1.61, 0.1 do
		removed = removed + MakeHole(Vec(0.875, y, -3.9), 0.2, 0.2, 0.2, true)
	end
	server.wallRemoved = removed
	-- A45: cut the four table legs at y 0.3 so the 0.6 m top falls.
	server.fallBefore, server.fallBeforeText = row(server.fall)
	local cut = 0
	for _, leg in ipairs({ { 30.05, -3.95 }, { 30.95, -3.95 }, { 30.05, -3.05 }, { 30.95, -3.05 } }) do
		cut = cut + MakeHole(Vec(leg[1], 0.3, leg[2]), 0.15, 0.15, 0.15, true)
	end
	server.legsRemoved = cut
	-- A44: put the host inside its column.
	SetPlayerTransform(Transform(Vec(24, 0.05, -10)), 0)
end

local function measure()
	-- A40
	local after, afterText = row(server.wall)
	local glass, glassText = probe(FindTrigger("fp_glass", true))
	local beside, besideText = probe(FindTrigger("fp_beside", true))
	local allBefore = true
	for _, occupied in ipairs(server.wallBefore) do
		allBefore = allBefore and occupied
	end
	ProbeLog.result(source, "A40", allBefore and server.wallRemoved > 0 and not after[4]
		and after[3] and after[5] and after[1] and glass and not beside,
		string.format("thin columns are voxel-exact: before [%s]; MakeHole removed %d; after [%s]; "
			.. "glass pane column %s, column 0.1 m beside it %s (want all occupied before, then 4 empty "
			.. "and 1, 3, 5 occupied; glass occupied, beside empty)",
			server.wallBeforeText, server.wallRemoved, afterText, glassText, besideText))

	-- A41
	local deck, deckText = probe(FindTrigger("fp_deck", true))
	local solid, solidText = probe(FindTrigger("fp_solid", true))
	ProbeLog.result(source, "A41", not deck and solid,
		"column 0.05 m above the floor " .. deckText .. " (want empty); column inside a solid block "
			.. solidText .. " (want occupied)")

	-- A42
	local debris, debrisText = row(tagged("fp_debris"))
	local plank, plankText = probe(FindTrigger("fp_plank", true))
	local sizes = { 1, 2, 3, 4, 6 }
	local smallest = {}
	for index, occupied in ipairs(debris) do
		smallest[#smallest + 1] = sizes[index] .. " vox " .. (occupied and "counted" or "ignored")
	end
	ProbeLog.result(source, "A42", not debris[1] and debris[5] and plank,
		"loose cubes [" .. debrisText .. "] = " .. table.concat(smallest, ", ") .. "; 1 m plank " .. plankText
			.. " (want the 1-voxel cube ignored, the 6-voxel cube and the plank counted)")

	-- A43
	local vehicle, vehicleText, vehiclePlain = probe(FindTrigger("fp_vehicle", true))
	ProbeLog.result(source, "A43", vehiclePlain and not vehicle,
		"forklift box " .. vehicleText .. ", vehicles " .. #FindVehicles("", true)
			.. " (want demolition filter empty, plain test occupied)")

	-- A44
	local column = FindTrigger("fp_player", true)
	local playerPos = GetPlayerTransform(0).pos
	local inside = IsPointInTrigger(column, VecAdd(playerPos, Vec(0, 1, 0)))
	local player, playerText = probe(column)
	ProbeLog.result(source, "A44", inside and not player,
		string.format("player at %.2f %.2f %.2f, inside column %s, column %s (want inside, demolition filter empty)",
			playerPos[1], playerPos[2], playerPos[3], tostring(inside), playerText))

	-- A45
	local fall, fallText = row(server.fall)
	local lowest = math.huge
	local stillHigh = false
	for _, trigger in ipairs(server.fall) do
		local empty, top = IsTriggerEmpty(trigger, true)
		if not empty then
			lowest = math.min(lowest, top[2])
			stillHigh = stillHigh or top[2] > 1.0
		end
	end
	local allFallen = fall[1] and fall[2] and fall[3] and fall[4]
	ProbeLog.result(source, "A45", server.legsRemoved > 0 and server.fallBefore[1] and allFallen and not stillHigh,
		string.format("table top before [%s]; legs MakeHole removed %d; after [%s] (want occupied before and "
			.. "after, every top below 1.0 after the 0.6 m drop)", server.fallBeforeText, server.legsRemoved, fallText))

	-- A46
	local grid = FindTriggers("fp_grid", true)
	local occupied = 0
	for _, trigger in ipairs(grid) do
		if not IsTriggerEmpty(trigger, true) then
			occupied = occupied + 1
		end
	end
	ProbeLog.result(source, "A46", #grid == 1100 and occupied >= 264 and occupied <= 299,
		string.format("%d grid columns found, %d occupied in one sweep (want 1100; 264 under the slab, up to 299 "
			.. "if columns touching its faces count)", #grid, occupied))
end

function server.tick(dt)
	server.time = server.time + dt
	if server.step == 0 and server.time > 0.5 then
		server.step = 1
		damage()
	elseif server.step == 1 and server.time > 3.0 then
		server.step = 2
		measure()
	end
end
