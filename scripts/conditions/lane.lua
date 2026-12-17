-- lane: a continuous clearance gauge tiled with adjacent box triggers.
--   cells     trigger tag; cells are ordered by tag value (tag=1, tag=2 ...)
--   width, headroom   metres, for the briefing (the cells carry the geometry)
--   rubble    optional: metres above a cell's bottom that loose material may
--             reach (default defaultRubble)
--
-- A cell is blocked when either
--   - the stock demolition filter, IsTriggerEmpty(cell, true), sees standing
--     structure or a heavy piece (A18, A85) anywhere in it, as before; or
--   - anything else, light props and rubble included, stands higher than the
--     rubble allowance above the cell's bottom (pile height, measure.lua).
-- So a gauge never gets easier than the filter alone made it, standing props
-- block it, and a scatter of scraps on the gauge floor does not.

-- A proposal awaiting playtest (docs/HANDOFF.md), not a rule.
local defaultRubble = 0.3

local function load(condition)
	local cells = Objectives.taggedTriggers(condition.cells)
	if #cells == 0 then
		return nil, "Missing the lane gauge for " .. condition.name .. "."
	end
	local lower, upper = GetTriggerBounds(cells[1])
	for _, cell in ipairs(cells) do
		local low, high = GetTriggerBounds(cell)
		for axis = 1, 3 do
			lower[axis] = math.min(lower[axis], low[axis])
			upper[axis] = math.max(upper[axis], high[axis])
		end
	end
	return { cells = cells, lower = lower, upper = upper }
end

-- Whether a cell is blocked, and the point to mark when it is.
local function cellBlocked(condition, cell, nearby)
	local filterEmpty, filterHigh = IsTriggerEmpty(cell, true)
	if not filterEmpty then
		return true, filterHigh
	end
	local top = Measure.top(cell, nearby)
	local lower = GetTriggerBounds(cell)
	if top and top[2] > lower[2] + (condition.rubble or defaultRubble) then
		return true, top
	end
	return false
end

local function evaluate(condition, target)
	local nearby = target.lower and Measure.vehicles(target.lower, target.upper) or nil
	local blocked = 0
	local firstBlocked, firstPoint
	for _, cell in ipairs(target.cells) do
		local isBlocked, point = cellBlocked(condition, cell, nearby)
		if isBlocked then
			blocked = blocked + 1
			if not firstBlocked then
				firstBlocked, firstPoint = cell, point
			end
		end
	end
	local clear = blocked == 0
	local text = clear and "Open" or string.format("%d of %d sections blocked", blocked, #target.cells)
	local pos
	if firstBlocked then
		-- Over the highest point in the first blocked cell, inside the cell.
		local center = Objectives.triggerCenter(firstBlocked)
		pos = Vec(firstPoint[1], math.max(center[2], firstPoint[2] + 0.3), firstPoint[3])
	else
		pos = Objectives.triggerCenter(target.cells[math.ceil(#target.cells / 2)])
	end
	local marker = { pos = pos, text = clear and condition.name or (condition.name .. " blocked"), pass = clear }
	return clear, text, { marker }
end

local function summary(condition)
	return string.format("Open %s %s × %s m", condition.name, Measure.metres(condition.width), Measure.metres(condition.headroom))
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.lane = {
	load = load,
	evaluate = evaluate,
	summary = summary,
}
