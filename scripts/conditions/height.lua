-- height: lower everything in a zone to a limit above a marked ground point.
--   zone    trigger tag; keep retained scenery and seals outside it
--   ground  location tag inside the zone's footprint, at the local floor
--   limit   metres above ground; the zone must reach above the limit
--
-- Measured as pile height (measure.lua): the highest point of anything in the
-- zone, structure, props or rubble, players and vehicles left out. A heap
-- standing above the limit holds the zone; scattered scraps lower than the
-- limit do not.
--
-- Tallest-piece pointer: once most of the zone's floor is down to the limit
-- (pointerShare, a proposal awaiting playtest: docs/HANDOFF.md), the marker
-- moves from the zone to the tallest remaining piece.

local pointerShare = 0.85

local function measureTop(zone, groundY)
	local top = Measure.top(zone)
	if not top then
		return 0
	end
	return math.max(0, top[2] - groundY), top
end

local function heightIsClear(height, limit)
	-- A voxel face at the authored limit can differ by a float rounding step.
	return height <= limit + 0.0001
end

local function load(condition)
	local zone = FindTrigger(condition.zone, true)
	local ground = FindLocation(condition.ground, true)
	if zone == 0 or ground == 0 or condition.limit <= 0 then
		return nil, "Check the trigger, ground marker, and height limit for " .. condition.name .. "."
	end
	local origin = GetLocationTransform(ground).pos
	local lower, upper = GetTriggerBounds(zone)
	local limitY = origin[2] + condition.limit
	if origin[1] < lower[1] or origin[1] > upper[1]
			or origin[3] < lower[3] or origin[3] > upper[3]
			or limitY < lower[2] or limitY >= upper[2] then
		return nil, "The clearance limit is outside the zone for " .. condition.name .. "."
	end
	if heightIsClear(measureTop(zone, origin[2]), condition.limit) then
		return nil, "No material above the starting limit for " .. condition.name .. "."
	end
	return { zone = zone, origin = origin }
end

-- Preserve centimetre limits (e.g. 0.45 m) and show at least one decimal.
local function metres(value)
	local text = string.format("%.2f", value):gsub("0$", "")
	return text
end

local function evaluate(condition, target)
	local height, top = measureTop(target.zone, target.origin[2])
	local clear = heightIsClear(height, condition.limit)
	local shown = math.ceil(height * 100 - 0.0001) / 100
	local text = string.format("%s / %s m limit", clear and "Clear" or metres(shown) .. " m high", metres(condition.limit))
	local marker = { pos = VecAdd(target.origin, Vec(0, math.max(height, condition.limit) + 0.55, 0)),
		text = condition.name, pass = clear }
	if not clear and Measure.lowShare(target.zone, target.origin[2] + condition.limit) >= pointerShare then
		marker.pos = VecAdd(top, Vec(0, 0.55, 0))
		marker.text = condition.name .. ": tallest piece"
	end
	return clear, text, { marker }
end

local function summary(condition)
	return string.format("Lower %s to %s m", condition.name, metres(condition.limit))
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.height = {
	load = load,
	evaluate = evaluate,
	summary = summary,
}
