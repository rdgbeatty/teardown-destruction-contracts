-- deliver: park a named, tagged item inside a destination and leave it there.
--   item         body tag. Exactly one body carries it; only that body scores.
--   destination  tag of an axis-aligned box trigger (the parking outline)
--   points       the item's marked extremities, two or more body-local points
--                { { x, y, z }, ... } in the frame of the item's <body> element
--   dwell        seconds every extremity must stay inside, at rest, before the
--                item counts as parked (default 2)
--   core         optional shape tag on the item: the cargo is intact while
--                that shape is valid, still part of the item and keeps 95% of
--                its starting voxels
--   trim         optional shape tag on the item: every trim shape must also
--                stay within 0.25 m and 10 degrees of its starting pose
--                relative to the item
--   tilt         optional maximum tilt from upright in degrees (pose check)
--   place        optional briefing name of the destination
-- The condition is live: a fresh evaluation (also the one at the finish) needs the
-- item inside, at rest and intact now, and the dwell timer (tick) full.
-- Engine behaviour this relies on: A50 to A54 in docs/assumptions/job-mallaisle.md.

local defaultDwell = 2
local restSpeed = 0.1 -- m/s
local restSpin = 0.2 -- rad/s
local intactShare = 0.95
local trimMaxOffset = 0.25
local trimMaxAngle = 10

local function itemShapes(tag, body)
	local shapes = {}
	for _, shape in ipairs(FindShapes(tag, true)) do
		local voxels = GetShapeVoxelCount(shape)
		if voxels > 0 and GetShapeBody(shape) == body then
			shapes[#shapes + 1] = { shape = shape, voxels = voxels }
		end
	end
	return shapes
end

-- A shape's pose in the item's frame.
local function poseOnItem(shape, body)
	return TransformToLocalTransform(GetBodyTransform(body), GetShapeWorldTransform(shape))
end

local function load(condition)
	local bodies = FindBodies(condition.item, true)
	local destination = FindTrigger(condition.destination, true)
	if #bodies ~= 1 or destination == 0 then
		return nil, "Check the item and destination tags for " .. condition.name .. "."
	end
	if type(condition.points) ~= "table" or #condition.points < 2 then
		return nil, "Mark two or more extremities for " .. condition.name .. "."
	end
	local body = bodies[1]
	local lower, upper = GetTriggerBounds(destination)
	local target = { body = body, lower = lower, upper = upper, dwell = 0, trims = {} }
	if condition.core then
		local cores = itemShapes(condition.core, body)
		if #cores ~= 1 then
			return nil, "Expected one core seal on " .. condition.name .. " but found " .. #cores .. "."
		end
		target.core = cores[1]
	end
	if condition.trim then
		target.trims = itemShapes(condition.trim, body)
		if #target.trims == 0 then
			return nil, "Missing the trim seals on " .. condition.name .. "."
		end
		for _, trim in ipairs(target.trims) do
			trim.pose = poseOnItem(trim.shape, body)
		end
	end
	return target
end

local function shapeIntact(entry, body)
	return IsHandleValid(entry.shape) and GetShapeBody(entry.shape) == body
		and GetShapeVoxelCount(entry.shape) >= entry.voxels * intactShare
end

local function trimInPlace(trim, body)
	local pose = poseOnItem(trim.shape, body)
	return VecLength(VecSub(pose.pos, trim.pose.pos)) <= trimMaxOffset
		and Objectives.quatAngle(pose.rot, trim.pose.rot) <= trimMaxAngle
end

local function intact(target)
	if not IsHandleValid(target.body) then
		return false
	end
	if target.core and not shapeIntact(target.core, target.body) then
		return false
	end
	for _, trim in ipairs(target.trims) do
		if not (shapeIntact(trim, target.body) and trimInPlace(trim, target.body)) then
			return false
		end
	end
	return true
end

local function inside(point, lower, upper)
	for axis = 1, 3 do
		if point[axis] < lower[axis] or point[axis] > upper[axis] then
			return false
		end
	end
	return true
end

-- Where the item is now: extremities inside, at rest, upright. Assumes a valid body.
local function placement(condition, target)
	local transform = GetBodyTransform(target.body)
	local outside = 0
	for _, point in ipairs(condition.points) do
		if not inside(TransformToParentPoint(transform, Vec(point[1], point[2], point[3])), target.lower, target.upper) then
			outside = outside + 1
		end
	end
	local resting = VecLength(GetBodyVelocity(target.body)) <= restSpeed
		and VecLength(GetBodyAngularVelocity(target.body)) <= restSpin
	local upright = true
	if condition.tilt then
		local up = QuatRotateVec(transform.rot, Vec(0, 1, 0))
		upright = up[2] >= math.cos(math.rad(condition.tilt))
	end
	return { pos = transform.pos, outside = outside, resting = resting, upright = upright }
end

local function tick(condition, target, dt)
	if not IsHandleValid(target.body) then
		target.dwell = 0
		return
	end
	local where = placement(condition, target)
	if where.outside == 0 and where.resting and where.upright then
		target.dwell = target.dwell + dt
	else
		target.dwell = 0
	end
end

local function evaluate(condition, target)
	local center = VecLerp(target.lower, target.upper, 0.5)
	local bay = { pos = Vec(center[1], target.upper[2] + 0.3, center[3]), text = condition.place or condition.name, pass = false }
	if not IsHandleValid(target.body) then
		return false, "Lost", { bay }
	end
	local where = placement(condition, target)
	local whole = intact(target)
	local needed = condition.dwell or defaultDwell
	local parked = whole and where.outside == 0 and where.resting and where.upright and target.dwell >= needed
	local text
	if not whole then
		text = "Damaged"
	elseif where.outside == #condition.points then
		local offset = VecSub(center, where.pos)
		text = string.format("%.1f m from %s", VecLength(Vec(offset[1], 0, offset[3])), condition.place or "the bay")
	elseif where.outside > 0 then
		text = string.format("%d of %d marks outside", where.outside, #condition.points)
	elseif not where.upright then
		text = "Not upright"
	elseif not parked then
		text = "Settling"
	else
		text = "Parked"
	end
	bay.pass = parked
	local markers = { bay }
	if not parked then
		markers[2] = { pos = VecAdd(where.pos, Vec(0, 1.6, 0)), text = condition.name, pass = false }
	end
	return parked, text, markers
end

local function summary(condition)
	return string.format("Park %s in %s", condition.name, condition.place or "the marked bay")
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.deliver = {
	load = load,
	evaluate = evaluate,
	summary = summary,
	tick = tick,
}
