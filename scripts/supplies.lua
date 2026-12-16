-- Crew kit and shared stock: the career tool kit, the crew-wide starting stock
-- (the locker), and on-site supply cabinets. Server only.
--
-- Server state: server.kit (enabled tools), server.capacity (finite tools and
-- their ammo capacity), server.locker (crew stock), server.lockerBody,
-- server.cabinets. Shared: shared.supplies (HUD lines).
assert(Contracts and CareerRecord and Economy, "supplies.lua: include contracts.lua, record.lua and economy.lua first")
local starterKit = Contracts.starterKit
local careerScore = CareerRecord.score
local effectiveCapacity = Economy.capacity

local stockNames = {
	blowtorch = "fuel", shotgun = "shells", plank = "planks", pipebomb = "pipe bombs", gun = "rounds",
	bomb = "bombs", wire = "wires", rocket = "rockets", booster = "boosters", turbo = "thrusters",
	explosive = "nitro", rifle = "rifle rounds", steroid = "bottles",
}

-- Starter kit everywhere. Contracts with earnedTools add every rank tool the
-- host career has reached, at stock levels except for the capacity steps the
-- career bought (Economy.capacity), with one crew-wide starting stock per
-- finite tool.
local function prepareKit(record, contract)
	server.kit = {}
	server.capacity = {}
	server.locker = {}
	server.lockerBody = 0
	server.cabinets = {}
	for toolId in pairs(starterKit) do
		server.kit[toolId] = true
	end
	if not (contract and contract.earnedTools and record) then
		return
	end
	local score = careerScore(record)
	for _, rank in ipairs(gRanks) do
		if rank.tool and gTools[rank.tool] and rank.score <= score then
			server.kit[rank.tool] = true
		end
	end
	for toolId in pairs(server.kit) do
		for _, upgrade in ipairs(gTools[toolId].upgrades) do
			SetInt("game.tool." .. toolId .. "." .. upgrade.id, upgrade.default, true)
		end
		local capacity = effectiveCapacity(record, toolId)
		if capacity then
			SetInt("game.tool." .. toolId .. ".ammo", capacity, true)
			SetInt("game.tool." .. toolId .. ".ammo.max", capacity, true)
			server.capacity[toolId] = capacity
			server.locker[toolId] = capacity
		end
	end
end

local function setCareerKit(player)
	for toolId in pairs(gTools) do
		SetToolEnabled(toolId, server.kit[toolId] == true, player)
	end
	for toolId in pairs(server.capacity) do
		SetToolAmmo(toolId, 0, player)
	end
	SetPlayerTool("sledge", player)
end

-- Moves as much of a pool as the player can carry. Returns the amount moved.
local function giveStock(pool, player)
	local given = 0
	for toolId, amount in pairs(pool) do
		local capacity = server.capacity[toolId]
		if amount > 0 and capacity then
			local carried = GetToolAmmo(toolId, player)
			local transfer = math.min(amount, capacity - carried)
			if transfer > 0 then
				SetToolAmmo(toolId, carried + transfer, player)
				pool[toolId] = amount - transfer
				given = given + transfer
			end
		end
	end
	return given
end

-- Unspent ammo goes back to the locker when a crew member dies or leaves.
local function returnCarriedStock(state)
	for toolId, amount in pairs(state.ammo or {}) do
		server.locker[toolId] = (server.locker[toolId] or 0) + amount
	end
	state.ammo = {}
end

local function trackCarriedStock(player, state)
	state.ammo = state.ammo or {}
	for toolId in pairs(server.capacity) do
		state.ammo[toolId] = GetToolAmmo(toolId, player)
	end
end

local function publishSupplies()
	local supplies = {}
	local function describe(name, pool)
		local items = {}
		for toolId, amount in pairs(pool) do
			if amount > 0 and server.capacity[toolId] then
				items[#items + 1] = amount .. " " .. (stockNames[toolId] or toolId)
			end
		end
		if #items > 0 then
			table.sort(items)
			supplies[#supplies + 1] = name .. ": " .. table.concat(items, ", ")
		end
	end
	if server.lockerBody ~= 0 then
		describe("Crew locker", server.locker)
	end
	for _, cabinet in ipairs(server.cabinets) do
		describe(cabinet.name, cabinet.stock)
	end
	shared.supplies = supplies
end

-- Finds the crew locker (co-op only) and the contract's supply cabinets.
local function loadSupplies(contract)
	server.lockerBody = IsMultiplayer() and FindBody("dc_locker", true) or 0
	if server.lockerBody ~= 0 then
		SetTag(server.lockerBody, "interact", "Take crew stock")
	end
	server.cabinets = {}
	for _, supply in ipairs(contract.supplies or {}) do
		local body = FindBody(supply.tag, true)
		if body ~= 0 then
			local stock = {}
			for toolId, amount in pairs(supply.items) do
				if server.capacity[toolId] then
					stock[toolId] = amount
				end
			end
			server.cabinets[#server.cabinets + 1] = { body = body, name = supply.name, stock = stock }
			SetTag(body, "interact", "Take supplies")
		end
	end
	publishSupplies()
end

-- Handles an interact press on a locker or cabinet. Returns true if the body
-- was one. `state` is the player's crew state (see crew.lua).
local function useSupply(player, body, state)
	if body == 0 then
		return false
	end
	local pool
	if body == server.lockerBody then
		pool = server.locker
	else
		for _, cabinet in ipairs(server.cabinets) do
			if cabinet.body == body then
				pool = cabinet.stock
			end
		end
	end
	if not pool then
		return false
	end
	if giveStock(pool, player) > 0 then
		trackCarriedStock(player, state)
		publishSupplies()
	end
	return true
end

-- Without a crew locker in the scene, the crew stock goes straight to whoever
-- arrives first. Solo play always works this way.
local function equip(player)
	setCareerKit(player)
	if server.lockerBody == 0 then
		giveStock(server.locker, player)
	end
end

-- Public interface (module pattern: see contracts.lua).
Supplies = {
	prepareKit = prepareKit,
	load = loadSupplies,
	equip = equip,
	use = useSupply,
	returnCarried = returnCarriedStock,
	trackCarried = trackCarriedStock,
	publish = publishSupplies,
}
