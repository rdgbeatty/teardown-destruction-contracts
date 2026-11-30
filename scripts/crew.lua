-- Crew upkeep: players joining, dying, respawning and leaving. Server only.
--
-- Server state: server.players[player] = { alive, deadTime, ammo, slot },
-- server.spawnPoints, server.spawnUsers. Shared: shared.respawnIn[player].
assert(Supplies, "crew.lua: include supplies.lua first")

local respawnDelay = 3

local function init()
	server.players = {}
	server.spawnPoints = {}
	server.spawnUsers = {}
	shared.respawnIn = {}
	if IsMultiplayer() then
		for _, location in ipairs(FindLocations("dc_spawn", true)) do
			server.spawnPoints[#server.spawnPoints + 1] = GetLocationTransform(location)
		end
	end
end

local function canInteract(player)
	return GetPlayerHealth(player) > 0 and GetPlayerVehicle(player) == 0
end

local function releasePlayer(player)
	local state = server.players[player]
	if state then
		Supplies.returnCarried(state)
		if state.slot then
			server.spawnUsers[state.slot] = nil
		end
	end
	server.players[player] = nil
	shared.respawnIn[player] = nil
end

local function respawnCrewMember(player, state)
	local transform = server.spawnPoints[state.slot]
	if transform then
		RespawnPlayerAtTransform(transform, player)
	else
		RespawnPlayer(player)
	end
	Supplies.equip(player)
	state.alive = true
	state.deadTime = 0
	shared.respawnIn[player] = nil
end

-- Runs every server tick. `released(player)` is called for each player who left.
local function maintain(dt, released)
	for player in PlayersRemoved() do
		releasePlayer(player)
		if released then
			released(player)
		end
	end
	for player in Players() do
		local state = server.players[player]
		if not state then
			state = { deadTime = 0, ammo = {} }
			server.players[player] = state
			if IsMultiplayer() then
				for slot in ipairs(server.spawnPoints) do
					if server.spawnUsers[slot] == nil then
						server.spawnUsers[slot] = player
						state.slot = slot
						break
					end
				end
				respawnCrewMember(player, state)
			end
		end
		local alive = GetPlayerHealth(player) > 0
		if alive then
			if not state.alive then
				Supplies.equip(player)
			end
			Supplies.trackCarried(player, state)
			state.deadTime = 0
			shared.respawnIn[player] = nil
		else
			if state.alive then
				Supplies.returnCarried(state)
			end
			if IsMultiplayer() then
				state.deadTime = state.deadTime + dt
				if state.deadTime >= respawnDelay then
					respawnCrewMember(player, state)
					alive = true
				else
					shared.respawnIn[player] = math.ceil(respawnDelay - state.deadTime)
				end
			end
		end
		state.alive = alive
	end
end

local function member(player)
	return server.players[player]
end

-- Public interface (module pattern: see contracts.lua).
Crew = {
	init = init,
	maintain = maintain,
	member = member,
	canInteract = canInteract,
}
