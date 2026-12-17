-- Shared zone measurement: how high material stands in a trigger (pile height).
-- Used by the height, lane and footprint kinds (bays measures through lane).
--
-- What counts: everything inside the trigger except players and vehicles, that
-- is standing structure, standing props (official landmarks are often props,
-- A70 to A72) and loose rubble of any mass. Small scattered pieces are forgiven
-- by height, not by size: each kind compares the top with its own allowance
-- (the height limit, the footprint cutoff, the lane's rubble allowance), so a
-- heap must be blasted down and a scatter of scraps is fine.
--
-- How (docs/assumptions/rubble-height.md):
--   - The plain test IsTriggerEmpty(t, false) returns the highest point of
--     everything in the trigger and ignores players (A80, A86). Damage shows in
--     the same tick (A84).
--   - It also sees vehicles and cannot be told to skip them (A87). When a
--     vehicle's bounds reach the trigger and the highest point is no higher
--     than the vehicle, the top is found again with downward rays that reject
--     the vehicle (A87), so a crashed or stuck vehicle never blocks a job.
--     The rays start just above the plain test's highest point, so they never
--     start inside material in the trigger. Rejecting two vehicles in one
--     query is A88 (unverified).
--   - The low share for the tallest-piece pointer uses a coarse ray grid from
--     the trigger's top. Whether a ray that starts inside material reports it
--     is A89 (unverified); the share only decides when the pointer shows.
--
-- Turned triggers: grids span the trigger's world bounds (A77) and keep only
-- points inside the turned box (IsPointInTrigger, A75).

-- Pitch of the ray grid that replaces the plain test when a vehicle is in the way.
local vehicleRayPitch = 0.2
local maxVehicleRays = 40  -- per axis
-- Pitch of the coarse grid that estimates how much of a zone's floor is low.
local shareRayPitch = 0.5
local maxShareRays = 32  -- per axis
-- A ray hit is a top surface: test a point just under it.
local surfaceStep = 0.005
-- Rays start this far above the plain test's highest point.
local rayLift = 0.05

local function overlaps(lowerA, upperA, lowerB, upperB)
	return lowerA[1] <= upperB[1] and upperA[1] >= lowerB[1]
		and lowerA[2] <= upperB[2] and upperA[2] >= lowerB[2]
		and lowerA[3] <= upperB[3] and upperA[3] >= lowerB[3]
end

-- Vehicles with a body in a box: { { vehicle, lower, upper } }, the bounds
-- covering all of the vehicle's bodies found there. A kind that measures many
-- triggers asks once for its whole area and passes the list to top().
local function vehicles(lower, upper)
	local byVehicle, list = {}, {}
	for _, body in ipairs(QueryAabbBodies(lower, upper) or {}) do
		local vehicle = GetBodyVehicle(body)
		if vehicle ~= 0 then
			local low, high = GetBodyBounds(body)
			local entry = byVehicle[vehicle]
			if entry then
				for axis = 1, 3 do
					entry.lower[axis] = math.min(entry.lower[axis], low[axis])
					entry.upper[axis] = math.max(entry.upper[axis], high[axis])
				end
			else
				entry = { vehicle = vehicle, lower = low, upper = high }
				byVehicle[vehicle] = entry
				list[#list + 1] = entry
			end
		end
	end
	return list
end

local function reaching(list, lower, upper)
	local found = {}
	for _, entry in ipairs(list) do
		if overlaps(entry.lower, entry.upper, lower, upper) then
			found[#found + 1] = entry
		end
	end
	return found
end

local function rejectAll(list)
	for _, entry in ipairs(list) do
		QueryRejectVehicle(entry.vehicle)
	end
end

-- Grid points over a trigger's world bounds: calls visit(x, z) for each.
local function grid(lower, upper, pitch, maxPerAxis, visit)
	local nx = math.max(1, math.min(maxPerAxis, math.ceil((upper[1] - lower[1]) / pitch - 1e-6)))
	local nz = math.max(1, math.min(maxPerAxis, math.ceil((upper[3] - lower[3]) / pitch - 1e-6)))
	local stepX = (upper[1] - lower[1]) / nx
	local stepZ = (upper[3] - lower[3]) / nz
	for i = 1, nx do
		for k = 1, nz do
			visit(lower[1] + (i - 0.5) * stepX, lower[3] + (k - 0.5) * stepZ)
		end
	end
end

-- Highest non-vehicle point in the trigger by downward rays from startY.
local function rayTop(trigger, lower, upper, startY, blocking)
	local best
	local down = Vec(0, -1, 0)
	grid(lower, upper, vehicleRayPitch, maxVehicleRays, function(x, z)
		rejectAll(blocking)
		local hit, distance = QueryRaycast(Vec(x, startY, z), down, startY - lower[2])
		if hit then
			local y = startY - distance
			if (not best or y > best[2]) and IsPointInTrigger(trigger, Vec(x, y - surfaceStep, z)) then
				best = Vec(x, y, z)
			end
		end
	end)
	return best
end

-- The highest point of material in a trigger, players and vehicles left out,
-- or nil when nothing is there. `nearby` is an optional vehicles() list that
-- covers the trigger; without it the trigger's own bounds are searched.
local function top(trigger, nearby)
	local empty, highest = IsTriggerEmpty(trigger, false)
	if empty then
		return nil
	end
	local lower, upper = GetTriggerBounds(trigger)
	local blocking = {}
	for _, entry in ipairs(reaching(nearby or vehicles(lower, upper), lower, upper)) do
		-- A point higher than the vehicle is not the vehicle.
		if highest[2] <= entry.upper[2] + rayLift then
			blocking[#blocking + 1] = entry
		end
	end
	if #blocking == 0 then
		return highest
	end
	return rayTop(trigger, lower, upper, math.min(upper[2], highest[2] + rayLift), blocking)
end

-- Share (0 to 1) of a trigger's floor where nothing but vehicles stands above
-- heightY, from a coarse grid of downward rays. An estimate: it decides when
-- the tallest-piece pointer shows, never whether a condition passes.
local function lowShare(trigger, heightY)
	local lower, upper = GetTriggerBounds(trigger)
	if heightY >= upper[2] then
		return 1
	end
	local blocking = reaching(vehicles(lower, upper), lower, upper)
	local startY = upper[2] - surfaceStep
	local down = Vec(0, -1, 0)
	local total, low = 0, 0
	grid(lower, upper, shareRayPitch, maxShareRays, function(x, z)
		if IsPointInTrigger(trigger, Vec(x, startY - surfaceStep, z)) then
			total = total + 1
			rejectAll(blocking)
			if not QueryRaycast(Vec(x, startY, z), down, startY - heightY) then
				low = low + 1
			end
		end
	end)
	return total > 0 and low / total or 1
end

-- Preserve centimetre limits (e.g. 0.45 m) and show at least one decimal.
local function metres(value)
	local text = string.format("%.2f", value):gsub("0$", "")
	return text
end

-- Public interface (module pattern: see contracts.lua).
Measure = {
	metres = metres,
	vehicles = vehicles,
	top = top,
	lowShare = lowShare,
}
