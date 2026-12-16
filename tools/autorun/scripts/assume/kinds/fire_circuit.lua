#version 2

#include "../probelog.lua"

-- seededfire and circuit kinds: A110 to A114 (docs/assumptions/kinds-fire-circuit.md).
function server.init()
	server.time = 0
	server.step = 0
	local seed = GetLocationTransform(FindLocation("probe_fire_seed", true)).pos
	server.firePoint = seed
	SpawnFire(seed)

	local all = FindVehicles(nil, true) or {}
	server.vehicle = all[1] or 0
	ProbeLog.line("kinds", "A112 info: FindVehicles(nil, true) found " .. #all)
	if server.vehicle ~= 0 then
		SetTag(server.vehicle, "probe_forklift")
	end
	local tagged = FindVehicles("probe_forklift", true) or {}
	ProbeLog.result("kinds", "A112a", #tagged == 1 and tagged[1] == server.vehicle,
		"SetTag on a stock vehicle, then FindVehicles(tag, true) finds exactly it: " .. #tagged)
	local park = FindTrigger("probe_park", true)
	local gate = FindTrigger("probe_gate", true)
	ProbeLog.result("kinds", "A112b", server.vehicle ~= 0 and IsVehicleInTrigger(park, server.vehicle)
		and not IsVehicleInTrigger(gate, server.vehicle),
		"IsVehicleInTrigger: in the park box, not in the gate")
	server.gate = gate
end

function server.tick(dt)
	server.time = server.time + dt
	if server.step == 0 and server.time > 2 then
		server.step = 1
		local lower = VecAdd(server.firePoint, Vec(-1.5, -0.5, -1.5))
		local upper = VecAdd(server.firePoint, Vec(1.5, 2, 1.5))
		local count = QueryAabbFireCount(lower, upper)
		ProbeLog.result("kinds", "A110", count > 0,
			"SpawnFire on wood then QueryAabbFireCount around it after 2 s: " .. count)
		local driving = false
		for _, player in ipairs(GetAllPlayers()) do
			driving = driving or GetPlayerVehicle(player) == server.vehicle
		end
		ProbeLog.result("kinds", "A112c", not driving, "GetPlayerVehicle is not the forklift while nobody drives it")
		local body = server.vehicle ~= 0 and GetVehicleBody(server.vehicle) or 0
		local speed = body ~= 0 and VecLength(GetBodyVelocity(body)) or -1
		ProbeLog.result("kinds", "A113", body ~= 0 and speed >= 0 and speed <= 0.5,
			string.format("GetVehicleBody %d, resting speed %.3f m/s", body, speed))
	end
	if server.step >= 1 and server.vehicle ~= 0 then
		local inGate = IsVehicleInTrigger(server.gate, server.vehicle)
		if inGate ~= server.inGate then
			server.inGate = inGate
			local driver = "none"
			for _, player in ipairs(GetAllPlayers()) do
				if GetPlayerVehicle(player) == server.vehicle then
					driver = tostring(player)
				end
			end
			ProbeLog.line("kinds", "A114 info: in gate " .. tostring(inGate) .. ", driver " .. driver)
		end
	end
end
