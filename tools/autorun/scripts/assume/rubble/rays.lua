#version 2

#include "../probelog.lua"

-- Rays for the pile-height measure, scene probes/measure_rays.xml.
-- docs/assumptions/rubble-height.md A88 and A89. Every reading is logged.

local function vehicleAt(x, z)
	local bodies = QueryAabbBodies(Vec(x - 1, -0.5, z - 1.5), Vec(x + 1, 3, z + 1.5)) or {}
	for i = 1, #bodies do
		local vehicle = GetBodyVehicle(bodies[i])
		if vehicle ~= 0 then
			return vehicle
		end
	end
	return 0
end

-- A ray down from 4 m over (x, z) after rejecting the listed vehicles.
local function rayDown(x, z, rejects)
	for _, vehicle in ipairs(rejects) do
		QueryRejectVehicle(vehicle)
	end
	local hit, distance = QueryRaycast(Vec(x, 4, z), Vec(0, -1, 0), 6)
	return hit, distance
end

local function text(hit, distance)
	return hit and string.format("hit at %.2f", distance) or "miss"
end

function server.init()
	server.time = 0
	server.done = false
end

function server.tick(dt)
	server.time = server.time + dt
	if server.done or server.time < 1.5 then
		return
	end
	server.done = true

	-- A88
	local a, b = vehicleAt(0, 6), vehicleAt(4, 6)
	local _, plainA = rayDown(0, 6, {})
	local _, plainB = rayDown(4, 6, {})
	local hitA, distA = rayDown(0, 6, { a, b })  -- a rejected first, then b
	local hitB, distB = rayDown(4, 6, { a, b })
	ProbeLog.result("rubble", "A88", a ~= 0 and b ~= 0 and a ~= b and plainA < 3.8 and plainB < 3.8
			and hitA and distA > 3.9 and hitB and distB > 3.9,
		string.format("vehicles %d and %d; plain rays: A at %.2f, B at %.2f; after rejecting both: A %s, B %s",
			a, b, plainA, plainB, text(hitA, distA), text(hitB, distB)))

	-- A89
	local inside, insideDistance = QueryRaycast(Vec(8, 1.5, 0), Vec(0, -1, 0), 3)
	local above, aboveDistance = QueryRaycast(Vec(8, 2.5, 0), Vec(0, -1, 0), 3)
	ProbeLog.result("rubble", "A89", inside and insideDistance < 0.1,
		string.format("ray from y 1.5 inside the column: %s; control from y 2.5: %s",
			text(inside, insideDistance), text(above, aboveDistance)))
end
