-- circuit: drive a tagged vehicle through numbered gates in order, then park it.
--   vehicle  vehicle tag. Exactly one vehicle carries it at load.
--   gates    trigger tag with values 1..n (tag=1, tag=2 ...): the checkpoints
--   park     tag of the parking box trigger
--   place    optional briefing name of the parking box
-- A gate counts when the vehicle enters it while a player drives it and it is
-- the next gate. Entering a later gate early does nothing. The completed drive
-- latches; the park does not: at a fresh evaluation (and the finish) the vehicle
-- must be in the box and at rest. If the tagged vehicle is replaced (its handle
-- becomes invalid and another vehicle carries the tag), the drive starts over.
-- Engine behaviour this relies on: A112 to A114 in
-- docs/assumptions/kinds-fire-circuit.md (unverified).

local restSpeed = 0.5 -- m/s: a parked vehicle settles on its suspension

local function findVehicle(tag)
	local vehicles = FindVehicles(tag, true)
	if #vehicles ~= 1 then
		return nil
	end
	return vehicles[1]
end

local function load(condition)
	local vehicle = findVehicle(condition.vehicle)
	local gates = Objectives.taggedTriggers(condition.gates)
	local park = FindTrigger(condition.park, true)
	if not vehicle then
		return nil, "Expected one vehicle tagged for " .. condition.name .. "."
	end
	if #gates == 0 or park == 0 then
		return nil, "Check the gate and parking tags for " .. condition.name .. "."
	end
	for index, gate in ipairs(gates) do
		if tonumber(GetTagValue(gate, condition.gates)) ~= index then
			return nil, "Number the gates of " .. condition.name .. " 1 to " .. #gates .. "."
		end
	end
	return { vehicle = vehicle, gates = gates, park = park, passed = 0 }
end

local function driven(vehicle)
	for player in Players() do
		if GetPlayerVehicle(player) == vehicle then
			return true
		end
	end
	return false
end

local function tick(condition, target)
	if not IsHandleValid(target.vehicle) then
		local replacement = findVehicle(condition.vehicle)
		target.passed = 0
		if not replacement then
			return
		end
		target.vehicle = replacement
	end
	local nextGate = target.gates[target.passed + 1]
	if nextGate and driven(target.vehicle) and IsVehicleInTrigger(nextGate, target.vehicle) then
		target.passed = target.passed + 1
	end
end

local function parked(target)
	if not IsHandleValid(target.vehicle) or not IsVehicleInTrigger(target.park, target.vehicle) then
		return false
	end
	return VecLength(GetBodyVelocity(GetVehicleBody(target.vehicle))) <= restSpeed
end

local function evaluate(condition, target)
	local count = #target.gates
	local markers = {}
	if target.passed < count then
		local gate = target.gates[target.passed + 1]
		markers[1] = { pos = Objectives.triggerCenter(gate), text = "Gate " .. (target.passed + 1), pass = false }
		return false, string.format("Gate %d of %d", target.passed, count), markers
	end
	if not parked(target) then
		markers[1] = { pos = Objectives.triggerCenter(target.park), text = "Park here", pass = false }
		return false, "Drive done, park " .. (condition.place or "in the box"), markers
	end
	return true, "Parked", markers
end

local function summary(condition)
	return "Drive " .. condition.name .. " through every gate in order and park "
		.. (condition.place or "in the box")
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.circuit = {
	load = load,
	evaluate = evaluate,
	summary = summary,
	tick = tick,
}
