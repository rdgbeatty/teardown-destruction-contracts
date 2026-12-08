-- footprint: clear a share of a marked floor area's originally occupied columns.
--   zone     trigger tag; every box trigger with it together forms the marked
--            area (X/Z extent), and their top is the survey ceiling
--   ground   location tag at the local floor
--   cutoff   metres above ground; each column is surveyed from here up to the ceiling
--   share    fraction of the columns occupied at load that must be clear
--   cell     grid pitch in metres (default 0.25)
--   columns  optional: trigger tag of the column grid (default zone .. "_column")
--
-- Measurement (A40 to A45): the area is tiled with thin column triggers, one per
-- grid cell, written into the job layer by tools/footprint_grid.py. Each column
-- reaches from ground + cutoff + half a voxel up to the ceiling, so the cutoff
-- is the pile-height allowance: a column is occupied while anything but players
-- and vehicles stands in it (Measure.top, measure.lua), standing props and
-- rubble heaps included, and the permanent deck stays below it. At load the
-- kind records which columns are occupied; a sample counts how many of those
-- are clear, so one sample costs one plain IsTriggerEmpty call per baseline
-- column, plus rays for the few columns a vehicle reaches into.

local defaultCell = 0.25
-- Columns start half a voxel above the cutoff, so a voxel face lying exactly at
-- the cutoff never counts (see tools/footprint_grid.py, which uses the same value).
local cutoffClearance = 0.05
local boundsTolerance = 0.02
-- Upper bound on the columns of one condition: one sample makes at most this
-- many IsTriggerEmpty calls.
local maxColumns = 2048
-- Size of the blocks used to find the most occupied part for the marker.
local markerBlock = 1
-- Degrees within which zone triggers and columns count as turned alike.
local turnTolerance = 0.5

local function cellSize(condition)
	return condition.cell or defaultCell
end

local function columnTag(condition)
	return condition.columns or (condition.zone .. "_column")
end

local function percentText(value)
	return string.format("%d%%", math.floor(value * 100 + 0.5))
end

-- Metres for the briefing: 0.4, 0.25, 1.
local function metres(value)
	local text = string.format("%.2f", value):gsub("0+$", ""):gsub("%.$", "")
	return text
end

local function insideArea(area, x, z)
	for _, box in ipairs(area) do
		if x >= box.lower[1] - boundsTolerance and x <= box.upper[1] + boundsTolerance
				and z >= box.lower[3] - boundsTolerance and z <= box.upper[3] + boundsTolerance then
			return true
		end
	end
	return false
end

-- The grid rule shared with tools/footprint_grid.py: cells of the given pitch
-- from the area's lower X/Z corner, kept when their centre lies in a zone box.
local function expectedColumns(area, minX, minZ, maxX, maxZ, cell)
	local nx = math.ceil((maxX - minX) / cell - 1e-6)
	local nz = math.ceil((maxZ - minZ) / cell - 1e-6)
	local count = 0
	for i = 0, nx - 1 do
		for k = 0, nz - 1 do
			if insideArea(area, minX + (i + 0.5) * cell, minZ + (k + 0.5) * cell) then
				count = count + 1
			end
		end
	end
	return count
end

local function columnFits(column, area, bottom, ceiling, cell)
	local lower, upper = GetTriggerBounds(column)
	local center = VecLerp(lower, upper, 0.5)
	return math.abs(lower[2] - bottom) <= boundsTolerance
		and math.abs(upper[2] - ceiling) <= boundsTolerance
		and math.abs(upper[1] - lower[1] - cell) <= boundsTolerance
		and math.abs(upper[3] - lower[3] - cell) <= boundsTolerance
		and insideArea(area, center[1], center[3])
end

-- A turned grid (a landmark at an odd angle: tools/footprint_grid.py lays the
-- grid out in the zone's frame). No engine call returns a trigger's own size
-- and GetTriggerBounds gives the world box around a turned one (A77), so the
-- columns are checked for their turn, their height and lying inside the zone
-- (IsPointInTrigger tests the turned box, A75); the column count is left to
-- the offline grid check (tools/core_tests, every footprint grid).
local function turnedColumnFits(column, zones, frame, bottom, ceiling)
	local lower, upper = GetTriggerBounds(column)
	if math.abs(lower[2] - bottom) > boundsTolerance or math.abs(upper[2] - ceiling) > boundsTolerance
			or Objectives.quatAngle(GetTriggerTransform(column).rot, frame) > turnTolerance then
		return false
	end
	local center = VecLerp(lower, upper, 0.5)
	for _, zone in ipairs(zones) do
		local zoneLower, zoneUpper = GetTriggerBounds(zone)
		local zoneCenter = VecLerp(zoneLower, zoneUpper, 0.5)
		-- Cell centres may lie up to boundsTolerance outside a zone edge.
		local toward = VecSub(Vec(zoneCenter[1], 0, zoneCenter[3]), Vec(center[1], 0, center[3]))
		local length = VecLength(toward)
		local nudge = length > boundsTolerance and VecScale(toward, boundsTolerance / length) or toward
		if IsPointInTrigger(zone, Vec(center[1] + nudge[1], zoneCenter[2], center[3] + nudge[3])) then
			return true
		end
	end
	return false
end

local function load(condition)
	local cell = cellSize(condition)
	local zones = FindTriggers(condition.zone, true)
	local ground = FindLocation(condition.ground, true)
	if #zones == 0 or ground == 0 or not condition.cutoff or not condition.share
			or condition.share <= 0 or condition.share > 1 or cell <= 0 then
		return nil, "Check the zone, ground marker, cutoff and share for " .. condition.name .. "."
	end
	local area = {}
	local minX, minZ, maxX, maxZ, ceiling = math.huge, math.huge, -math.huge, -math.huge, -math.huge
	for _, zone in ipairs(zones) do
		local lower, upper = GetTriggerBounds(zone)
		area[#area + 1] = { lower = lower, upper = upper }
		minX, minZ = math.min(minX, lower[1]), math.min(minZ, lower[3])
		maxX, maxZ = math.max(maxX, upper[1]), math.max(maxZ, upper[3])
		ceiling = math.max(ceiling, upper[2])
	end
	local frame = GetTriggerTransform(zones[1]).rot
	for _, zone in ipairs(zones) do
		if Objectives.quatAngle(GetTriggerTransform(zone).rot, frame) > turnTolerance then
			return nil, "The zone triggers of " .. condition.name .. " are turned by different angles."
		end
	end
	local turned = Objectives.quatAngle(frame, Quat()) > turnTolerance
	local origin = GetLocationTransform(ground).pos
	local bottom = origin[2] + condition.cutoff + cutoffClearance
	if ceiling <= bottom then
		return nil, "The cutoff is above the zone ceiling for " .. condition.name .. "."
	end

	local regenerate = " Run python3 tools/footprint_grid.py for " .. condition.name .. "."
	local columns = FindTriggers(columnTag(condition), true)
	if #columns == 0 then
		return nil, "Missing the footprint grid." .. regenerate
	end
	if #columns > maxColumns then
		return nil, string.format("%s has %d footprint columns; the limit is %d.", condition.name, #columns, maxColumns)
	end
	local expected = turned and #columns or expectedColumns(area, minX, minZ, maxX, maxZ, cell)
	if #columns ~= expected then
		return nil, string.format("The footprint grid is out of date (%d columns, expected %d).", #columns, expected) .. regenerate
	end

	local areaLower, areaUpper = Vec(minX, bottom, minZ), Vec(maxX, ceiling, maxZ)
	local nearby = Measure.vehicles(areaLower, areaUpper)
	local baseline = {}
	for _, column in ipairs(columns) do
		local fits
		if turned then
			fits = turnedColumnFits(column, zones, frame, bottom, ceiling)
		else
			fits = columnFits(column, area, bottom, ceiling, cell)
		end
		if not fits then
			return nil, "The footprint grid does not match the zone." .. regenerate
		end
		if Measure.top(column, nearby) then
			baseline[#baseline + 1] = { trigger = column, center = Objectives.triggerCenter(column) }
		end
	end
	local needed = math.ceil(condition.share * #baseline - 1e-6)
	-- For comparing with the demolition filter alone (the measure before
	-- 2026-12-06) and spotting vehicles that send columns to the ray path.
	local filtered = 0
	for _, column in ipairs(columns) do
		if not IsTriggerEmpty(column, true) then
			filtered = filtered + 1
		end
	end
	DebugLog.line("footprint", string.format("%s baseline %d of %d columns, %d to clear (filter alone %d, vehicles near %d)",
		condition.name, #baseline, #columns, needed, filtered, #nearby))
	if #baseline == 0 then
		return nil, "No material above the cutoff in " .. condition.name .. "."
	end
	return {
		baseline = baseline,
		needed = needed,
		ceiling = ceiling,
		lower = areaLower,
		upper = areaUpper,
		origin = Vec(minX, ceiling, minZ),
		middle = Vec((minX + maxX) / 2, ceiling, (minZ + maxZ) / 2),
	}
end

-- Mean position of the still-occupied columns in the fullest block.
local function fullestBlock(target, occupied)
	local blocks = {}
	local best
	for _, center in ipairs(occupied) do
		local key = math.floor((center[1] - target.origin[1]) / markerBlock) .. ":"
			.. math.floor((center[3] - target.origin[3]) / markerBlock)
		local block = blocks[key] or { count = 0, x = 0, z = 0 }
		blocks[key] = block
		block.count = block.count + 1
		block.x = block.x + center[1]
		block.z = block.z + center[3]
		if not best or block.count > best.count then
			best = block
		end
	end
	return best and Vec(best.x / best.count, target.ceiling, best.z / best.count) or target.middle
end

local function evaluate(condition, target)
	local occupied = {}
	local nearby = Measure.vehicles(target.lower, target.upper)
	for _, column in ipairs(target.baseline) do
		if Measure.top(column.trigger, nearby) then
			occupied[#occupied + 1] = column.center
		end
	end
	local cleared = #target.baseline - #occupied
	local pass = cleared >= target.needed
	local text = string.format("%d%% clear / %s", math.floor(cleared * 100 / #target.baseline), percentText(condition.share))
	local marker = { pos = VecAdd(fullestBlock(target, occupied), Vec(0, 0.4, 0)), text = condition.name, pass = pass }
	return pass, text, { marker }
end

local function summary(condition)
	return string.format("Clear %s of %s above %s m", percentText(condition.share), condition.name, metres(condition.cutoff))
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.footprint = {
	load = load,
	evaluate = evaluate,
	summary = summary,
}
