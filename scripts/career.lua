#version 2

#include "game.lua"
#include "script/include/player.lua"
#include "contracts.lua"
#include "record.lua"
#include "office-ui.lua"
#include "debuglog.lua"

local officeSceneId = Contracts.officeSceneId
local officeFile = Contracts.officeFile
local officeKey = Contracts.officeKey
local starterKit = Contracts.starterKit
local contractOrder = Contracts.order
local contracts = Contracts.catalog
local contractPlayable = Contracts.playable
local contractBudget = Contracts.budget
local readCareerRecord = CareerRecord.read
local writeCareerRecord = CareerRecord.write
local careerScore = CareerRecord.score
local contractUnlocked = CareerRecord.unlocked
local valuableRecordKey = CareerRecord.valuableKey
local inboxPageSize = OfficeUi.pageSize
local officeText = OfficeUi.text
local officeButton = OfficeUi.button
local inboxMail = OfficeUi.inboxMail
local newestMail = OfficeUi.newestMail
local drawInbox = OfficeUi.drawInbox

local contractId = GetStringParam("scene", "")
local contract = contracts[contractId]
DebugLog.line("career", "loaded, scene " .. (contractId ~= "" and contractId or "hq"))
local sampleInterval = 5
local respawnDelay = 3
local coopLayer = "careercoop"
local sealVoxelShare = 0.95
local sealMaxOffset = 0.25
local sealMaxAngle = 10
local stockNames = {
	blowtorch = "fuel", shotgun = "shells", plank = "planks", pipebomb = "pipe bombs", gun = "rounds",
	bomb = "bombs", wire = "wires", rocket = "rockets", booster = "boosters", turbo = "thrusters",
	explosive = "nitro", rifle = "rifle rounds", steroid = "bottles",
}

local function changeScene(sceneId, file)
	server.transitioning = true
	StartLevel(sceneId, file, IsMultiplayer() and coopLayer or "")
end

------------------------------------------------------------------------------
-- Headquarters
------------------------------------------------------------------------------

local function publishOffice()
	local record, errorMessage = readCareerRecord()
	SetString(officeKey .. "error", errorMessage or "", true)
	if not record then
		return
	end

	local score = careerScore(record)
	local rank = gRanks[1]
	local nextRank
	for _, candidate in ipairs(gRanks) do
		if candidate.score > score then
			nextRank = candidate
			break
		end
		rank = candidate
	end
	SetInt(officeKey .. "score", score, true)
	SetInt(officeKey .. "cash", record.cash or 0, true)
	SetString(officeKey .. "rank", rank.name, true)
	SetInt(officeKey .. "nextRank", nextRank and nextRank.score or 0, true)
	SetString(officeKey .. "nextTool", nextRank and nextRank.tool and gTools[nextRank.tool].name or "", true)

	-- Unlocking is sequential, so the unlocked mail is always a prefix of the order.
	local count = 0
	for index, id in ipairs(contractOrder) do
		if not contractUnlocked(record, id) then
			break
		end
		count = index
		local prefix = officeKey .. "c." .. id .. "."
		SetString(officeKey .. "mail." .. index, id, true)
		SetBool(prefix .. "read", record["mail." .. id] == 1, true)
		SetInt(prefix .. "best", record["best." .. id] or 0, true)
		SetInt(prefix .. "latest", record["latest." .. id] or 0, true)
		SetInt(prefix .. "gained", record["gained." .. id] or 0, true)
	end
	SetInt(officeKey .. "mail.count", count, true)
end

local function applyOfficeAction(action, id)
	local job = type(id) == "string" and contracts[id]
	if contract or server.transitioning or not job then
		return
	end
	local record = readCareerRecord()
	if not record then
		publishOffice()
		return
	end
	if not contractUnlocked(record, id) then
		return
	end

	local mailKey = "mail." .. id
	if action == "read" and record[mailKey] ~= 1 then
		record[mailKey] = 1
		writeCareerRecord(record)
		publishOffice()
	elseif action == "launch" and record[mailKey] == 1 and contractPlayable(job) then
		changeScene(job.sceneId, job.file)
	end
end

-- The pause-menu inbox has its own client view and uses the same server action.
function server.officeAction(action, id)
	if not IsMultiplayer() and GetPlayerScreen() == 0 then
		applyOfficeAction(action, id)
	end
end

local function canInteract(player)
	return GetPlayerHealth(player) > 0 and GetPlayerVehicle(player) == 0
end

local function unlockedMail()
	local mail = {}
	for index = 1, GetInt(officeKey .. "mail.count") do
		mail[index] = GetString(officeKey .. "mail." .. index)
	end
	return mail
end

-- Each viewer browses their own selection with the menu keys. The server reads
-- the input, so a guest can browse but only the host's view marks mail read or
-- launches.
local function stepInboxSelection(player)
	local step = 0
	if InputPressed("menu_up", player) or InputPressed("menu_left", player) then
		step = 1
	elseif InputPressed("menu_down", player) or InputPressed("menu_right", player) then
		step = -1
	end
	if step == 0 then
		return
	end
	local mail = unlockedMail()
	local current = #mail
	for index, id in ipairs(mail) do
		if id == shared.inboxViewers[player] then
			current = index
		end
	end
	local selected = mail[math.max(1, math.min(#mail, current + step))]
	if selected and selected ~= shared.inboxViewers[player] then
		shared.inboxViewers[player] = selected
		if IsPlayerHost(player) then
			applyOfficeAction("read", selected)
		end
	end
end

local function updateCoopInbox()
	if server.computer == 0 then
		return
	end
	for player in Players() do
		local canBrowse = canInteract(player)
			and VecLength(VecSub(GetPlayerTransform(player).pos, server.computerPosition)) <= 4
		if not canBrowse then
			shared.inboxViewers[player] = nil
		elseif shared.inboxViewers[player] then
			stepInboxSelection(player)
		end
		if canBrowse and InputPressed("interact", player) and GetPlayerInteractBody(player) == server.computer then
			local selected = shared.inboxViewers[player]
			if IsPlayerHost(player) then
				if selected then
					applyOfficeAction("launch", selected)
				else
					applyOfficeAction("read", GetString(officeKey .. "mail." .. GetInt(officeKey .. "mail.count")))
				end
			end
			if not selected then
				shared.inboxViewers[player] = GetString(officeKey .. "mail." .. GetInt(officeKey .. "mail.count"))
			end
		end
	end
end

local function updateSoloInbox()
	local focused = server.screen ~= 0 and GetPlayerScreen() == server.screen
	local request = GetString(officeKey .. "request")
	if request ~= "" then
		SetString(officeKey .. "request", "")
		local action, id = request:match("^(%a+):([a-z0-9_]+)$")
		if focused and action then
			applyOfficeAction(action, id)
		end
	end
	if focused or server.computer == 0 or server.screen == 0 then
		return
	end
	if not HasTag(server.computer, "interact") then
		SetTag(server.computer, "interact", "loc@OPERATE")
	end
	if canInteract(0) and GetPlayerScreen() == 0 and GetPlayerInteractBody() == server.computer
			and InputPressed("interact") then
		SetPlayerScreen(server.screen)
		RemoveTag(server.computer, "interact")
		DebugLog.line("career", "computer operated, terminal focused")
	end
end

------------------------------------------------------------------------------
-- Crew kit and shared stock
------------------------------------------------------------------------------

local function ammoCapacity(toolId)
	for _, upgrade in ipairs(gTools[toolId].upgrades) do
		if upgrade.id == "ammo" then
			return upgrade.default
		end
	end
end

-- Starter kit everywhere. Contracts with earnedTools add every rank tool the
-- host career has reached at stock upgrade levels, with one crew-wide starting
-- stock per finite tool.
local function prepareKit(record)
	server.kit = {}
	server.capacity = {}
	server.locker = {}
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
		local capacity = ammoCapacity(toolId)
		if capacity then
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

------------------------------------------------------------------------------
-- Players
------------------------------------------------------------------------------

local function releasePlayer(player)
	local state = server.players[player]
	if state then
		returnCarriedStock(state)
		if state.slot then
			server.spawnUsers[state.slot] = nil
		end
	end
	server.players[player] = nil
	shared.respawnIn[player] = nil
	shared.inboxViewers[player] = nil
end

local function equipCrewMember(player)
	setCareerKit(player)
	-- Without a crew locker in the scene, the crew stock goes straight to whoever
	-- arrives first. Solo play always works this way.
	if server.lockerBody == 0 then
		giveStock(server.locker, player)
	end
end

local function respawnCrewMember(player, state)
	local transform = server.spawnPoints[state.slot]
	if transform then
		RespawnPlayerAtTransform(transform, player)
	else
		RespawnPlayer(player)
	end
	equipCrewMember(player)
	state.alive = true
	state.deadTime = 0
	shared.respawnIn[player] = nil
end

local function maintainPlayers(dt)
	for player in PlayersRemoved() do
		releasePlayer(player)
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
				equipCrewMember(player)
			end
			trackCarriedStock(player, state)
			state.deadTime = 0
			shared.respawnIn[player] = nil
		else
			if state.alive then
				returnCarriedStock(state)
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

------------------------------------------------------------------------------
-- Objective conditions
------------------------------------------------------------------------------

local function measureHeight(zone, groundY)
	-- Use the same engine filter as demolish.lua for small debris and vehicles.
	local empty, highest = IsTriggerEmpty(zone, true)
	if empty then
		return 0
	end
	return math.max(0, highest[2] - groundY)
end

local function heightIsClear(height, limit)
	-- A voxel face at the authored limit can differ by a float rounding step.
	return height <= limit + 0.0001
end

local function triggerCenter(trigger)
	local lower, upper = GetTriggerBounds(trigger)
	return VecLerp(lower, upper, 0.5)
end

local function taggedTriggers(tag)
	local triggers = FindTriggers(tag, true)
	table.sort(triggers, function(a, b)
		return (tonumber(GetTagValue(a, tag)) or 0) < (tonumber(GetTagValue(b, tag)) or 0)
	end)
	return triggers
end

local function quatAngle(a, b)
	local dot = math.abs(a[1] * b[1] + a[2] * b[2] + a[3] * b[3] + a[4] * b[4])
	return math.deg(2 * math.acos(math.min(1, dot)))
end

local loaders = {}
local evaluators = {}

function loaders.height(condition)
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
	if heightIsClear(measureHeight(zone, origin[2]), condition.limit) then
		return nil, "No material above the starting limit for " .. condition.name .. "."
	end
	return { zone = zone, origin = origin }
end

function evaluators.height(condition, target)
	local height = measureHeight(target.zone, target.origin[2])
	local clear = heightIsClear(height, condition.limit)
	local shown = math.ceil(height * 10 - 0.0001) / 10
	local text = string.format("%s / %.1f m limit", clear and "Clear" or string.format("%.1f m high", shown), condition.limit)
	local marker = { pos = VecAdd(target.origin, Vec(0, math.max(height, condition.limit) + 0.55, 0)),
		text = condition.name, pass = clear }
	return clear, text, { marker }
end

function loaders.lane(condition)
	local cells = taggedTriggers(condition.cells)
	if #cells == 0 then
		return nil, "Missing the lane gauge for " .. condition.name .. "."
	end
	return { cells = cells }
end

function evaluators.lane(condition, target)
	local blocked = 0
	local firstBlocked
	for _, cell in ipairs(target.cells) do
		if not IsTriggerEmpty(cell, true) then
			blocked = blocked + 1
			firstBlocked = firstBlocked or cell
		end
	end
	local clear = blocked == 0
	local text = clear and "Open" or string.format("%d of %d sections blocked", blocked, #target.cells)
	local cell = firstBlocked or target.cells[math.ceil(#target.cells / 2)]
	local marker = { pos = triggerCenter(cell), text = clear and condition.name or (condition.name .. " blocked"), pass = clear }
	return clear, text, { marker }
end

function loaders.seal(condition)
	local seals = {}
	for _, shape in ipairs(FindShapes(condition.seals, true)) do
		local voxels = GetShapeVoxelCount(shape)
		if voxels > 0 then
			seals[#seals + 1] = { shape = shape, voxels = voxels, transform = GetShapeWorldTransform(shape) }
		end
	end
	if #seals ~= condition.count or condition.keep > condition.count then
		return nil, string.format("Expected %d seals for %s but found %d.", condition.count, condition.name, #seals)
	end
	return { seals = seals }
end

local function sealIntact(seal)
	if not IsHandleValid(seal.shape) or GetShapeVoxelCount(seal.shape) < seal.voxels * sealVoxelShare then
		return false
	end
	local transform = GetShapeWorldTransform(seal.shape)
	return VecLength(VecSub(transform.pos, seal.transform.pos)) <= sealMaxOffset
		and quatAngle(transform.rot, seal.transform.rot) <= sealMaxAngle
end

function evaluators.seal(condition, target)
	local intact = 0
	local markers = {}
	for _, seal in ipairs(target.seals) do
		local ok = sealIntact(seal)
		if ok then
			intact = intact + 1
		end
		markers[#markers + 1] = { pos = VecAdd(seal.transform.pos, Vec(0, 0.6, 0)),
			text = ok and "Seal" or "Seal lost", pass = ok }
	end
	return intact >= condition.keep, string.format("%d / %d intact", intact, #target.seals), markers
end

function loaders.fire(condition)
	local boxes = {}
	for _, trigger in ipairs(taggedTriggers(condition.zones)) do
		local lower, upper = GetTriggerBounds(trigger)
		boxes[#boxes + 1] = { lower = lower, upper = upper }
	end
	if #boxes == 0 then
		return nil, "Missing the fire inspection zone for " .. condition.name .. "."
	end
	return { boxes = boxes }
end

function evaluators.fire(condition, target)
	local fires = 0
	local burning
	for _, box in ipairs(target.boxes) do
		local count = QueryAabbFireCount(box.lower, box.upper)
		if count > 0 then
			fires = fires + count
			burning = burning or box
		end
	end
	local markers = {}
	if burning then
		markers[1] = { pos = VecLerp(burning.lower, burning.upper, 0.5), text = "Fire", pass = false }
	end
	return fires == 0, fires == 0 and "No fire" or (fires .. " burning"), markers
end

-- Measure every condition now and publish the complete snapshot.
local function sampleObjectives()
	local results = {}
	local markers = {}
	local points = 0
	local requirementsMet = true
	local sealLost = false
	for awardIndex, award in ipairs(contract.awards) do
		local awardPass = true
		local rows = {}
		for conditionIndex, condition in ipairs(award.conditions) do
			local pass, text, conditionMarkers = evaluators[condition.kind](condition, server.targets[awardIndex][conditionIndex])
			rows[conditionIndex] = { pass = pass, text = text }
			awardPass = awardPass and pass
			for _, marker in ipairs(conditionMarkers) do
				markers[#markers + 1] = marker
			end
			if award.required and condition.kind == "seal" and not pass then
				sealLost = true
			end
		end
		results[awardIndex] = { pass = awardPass, conditions = rows }
		if awardPass then
			points = points + award.points
		elseif award.required then
			requirementsMet = false
		end
	end
	shared.awards = results
	shared.markers = markers
	shared.requirementsMet = requirementsMet
	shared.sealLost = sealLost
	return points, requirementsMet
end

local function loadYard()
	server.handoff = FindBody("dc_handoff", true)
	local handoffMarker = FindLocation("dc_handoff_marker", true)
	if server.handoff == 0 or handoffMarker == 0 then
		return "Missing contract handoff post."
	end
	shared.handoffMarker = GetLocationTransform(handoffMarker).pos

	server.targets = {}
	for awardIndex, award in ipairs(contract.awards) do
		server.targets[awardIndex] = {}
		for conditionIndex, condition in ipairs(award.conditions) do
			local load = loaders[condition.kind]
			if not load then
				return "Unknown objective type for " .. condition.name .. "."
			end
			local target, errorMessage = load(condition)
			if not target then
				return errorMessage
			end
			server.targets[awardIndex][conditionIndex] = target
		end
	end
	sampleObjectives()
	SetTag(server.handoff, "interact", "Submit contract")
end

local function loadSupplies()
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

------------------------------------------------------------------------------
-- Valuables
------------------------------------------------------------------------------

local function loadValuables()
	server.valuables = {}
	local record = readCareerRecord()
	if not record then
		return
	end
	for _, body in ipairs(FindBodies("valuable", true)) do
		local id = GetTagValue(body, "valuable")
		local value = tonumber(GetTagValue(body, "value"))
		if id ~= "" and value and value > 0 and value % 1 == 0 then
			local key = valuableRecordKey(id)
			if record[key] == 1 then
				Delete(body)
			else
				server.valuables[body] = { key = key, value = value }
				SetTag(body, "interact", "loc@GRAB_VALUABLE")
			end
		end
	end
end

local function takeValuable(body, valuable, player)
	local record = readCareerRecord()
	if not record then
		return
	end
	if record[valuable.key] ~= 1 then
		record[valuable.key] = 1
		record.cash = (record.cash or 0) + valuable.value
		writeCareerRecord(record)
		ClientCall(0, "client.valuablePickup", GetDescription(body), valuable.value, player)
	end
	Delete(body)
	server.valuables[body] = nil
end

------------------------------------------------------------------------------
-- Contract flow
------------------------------------------------------------------------------

local function returnToOffice()
	changeScene(officeSceneId, officeFile)
end

local function finishContract()
	if shared.jobError or shared.result or server.transitioning then
		return
	end

	local points, requirementsMet = sampleObjectives()
	server.sampleElapsed = 0
	if not requirementsMet then
		shared.jobHint = "Complete every required item before submitting."
		server.hintTime = 4
		return
	end
	local record, errorMessage = readCareerRecord()
	if not record then
		shared.jobError = errorMessage
		return
	end

	local bestKey = "best." .. contractId
	local previousBest = record[bestKey] or 0
	local best = math.max(previousBest, points)
	local gained = best - previousBest
	record[bestKey] = best
	record["latest." .. contractId] = points
	record["gained." .. contractId] = gained
	writeCareerRecord(record)
	shared.result = { points = points, best = best, gained = gained }
	server.returnTime = 4
	RemoveTag(server.handoff, "interact")
	if server.abortPost ~= 0 then
		RemoveTag(server.abortPost, "interact")
	end
end

local function abortJob()
	if contract and not server.transitioning and not shared.result then
		returnToOffice()
	end
end

function server.abortJob()
	if not IsMultiplayer() then
		abortJob()
	end
end

function server.init()
	SetBool("level.disablequicksave", true, true)
	if not IsMultiplayer() then
		SetString("game.quicksavename", contract and contract.sceneId or officeSceneId)
	end
	server.players = {}
	server.spawnPoints = {}
	server.spawnUsers = {}
	server.transitioning = false
	server.lockerBody = 0
	server.cabinets = {}
	shared.respawnIn = {}
	shared.inboxViewers = {}
	if IsMultiplayer() then
		for _, location in ipairs(FindLocations("dc_spawn", true)) do
			server.spawnPoints[#server.spawnPoints + 1] = GetLocationTransform(location)
		end
	end
	local record, recordError = readCareerRecord()
	prepareKit(record)
	if contract then
		server.abortPost = FindBody("dc_abort", true)
		if server.abortPost ~= 0 then
			SetTag(server.abortPost, "interact", "Abandon contract (host)")
		end
		server.sampleElapsed = 0
		server.hintTime = 0
		if not contractPlayable(contract) then
			shared.jobError = "This contract has no job site yet."
		else
			shared.jobError = loadYard() or recordError
		end
		if not shared.jobError then
			loadSupplies()
		end
		loadValuables()
		if shared.jobError then
			DebugPrint("Demolition Career: " .. shared.jobError)
		end
		DebugLog.line("career", "job init, error " .. tostring(shared.jobError))
	else
		server.screen = FindScreen("career_terminal", true)
		server.computer = FindBody("dc_computer", true)
		if server.computer ~= 0 then
			server.computerPosition = GetBodyTransform(server.computer).pos
			SetTag(server.computer, "interact", IsMultiplayer() and "Read dispatch inbox" or "loc@OPERATE")
		end
		SetString(officeKey .. "request", "")
		publishOffice()
		DebugLog.line("career", string.format("hq init, computer %d, screen %d, mail %d, error '%s'",
			server.computer, server.screen, GetInt(officeKey .. "mail.count"), GetString(officeKey .. "error")))
	end
end

function server.handleCommand(command)
	if command == "quickload" and not IsMultiplayer() then
		if contract then
			loadValuables()
		else
			publishOffice()
		end
	end
end

local function useSupply(player, body)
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
		trackCarriedStock(player, server.players[player])
		publishSupplies()
	end
	return true
end

function server.tick(dt)
	if server.transitioning then
		return
	end
	maintainPlayers(dt)
	if not contract then
		if IsMultiplayer() then
			updateCoopInbox()
		else
			updateSoloInbox()
		end
		return
	end
	if shared.result then
		server.returnTime = server.returnTime - dt
		if server.returnTime <= 0 then
			returnToOffice()
		end
		return
	end

	if not shared.jobError then
		server.sampleElapsed = server.sampleElapsed + dt
		if server.sampleElapsed >= sampleInterval then
			server.sampleElapsed = server.sampleElapsed % sampleInterval
			sampleObjectives()
		end
	end
	if server.hintTime > 0 then
		server.hintTime = server.hintTime - dt
		if server.hintTime <= 0 then
			shared.jobHint = nil
		end
	end

	for body in pairs(server.valuables) do
		if not IsHandleValid(body) then
			server.valuables[body] = nil
		elseif IsBodyBroken(body) then
			RemoveTag(body, "valuable")
			RemoveTag(body, "interact")
			server.valuables[body] = nil
		end
	end
	local submitRequested = false
	local abortRequested = false
	for player in Players() do
		if canInteract(player) and InputPressed("interact", player) and server.players[player] then
			local body = GetPlayerInteractBody(player)
			if body ~= 0 and body == server.handoff then
				submitRequested = true
			elseif body ~= 0 and body == server.abortPost and IsPlayerHost(player) then
				abortRequested = true
			elseif server.valuables[body] then
				takeValuable(body, server.valuables[body], player)
			else
				useSupply(player, body)
			end
		end
	end
	if submitRequested then
		finishContract()
	end
	if abortRequested then
		abortJob()
	end
end

------------------------------------------------------------------------------
-- Client
------------------------------------------------------------------------------

function client.init()
	client.page = 0
	if contract then
		client.valuableSound = LoadSound("valuable.ogg")
		client.valuables = FindBodies("valuable", true)
		client.highlight = {}
	end
end

function client.valuablePickup(description, value, player)
	local message = GetTranslatedStringByKey("UI_HUD_NOTE_PICKED_UP," .. description .. "," .. value)
	if not IsPlayerLocal(player) then
		message = GetPlayerName(player) .. " " .. message
	end
	SetString("hud.notification", message)
	PlaySound(client.valuableSound, GetCameraTransform().pos, 1, false)
end

function client.tick(dt)
	if not contract then
		if not IsMultiplayer() and PauseMenuButton("Open contract inbox", "main_top") then
			client.inbox = true
			client.selected = newestMail()
			client.page = 0
			SetPaused(false)
		end
		return
	end
	if not IsMultiplayer() and not shared.result
			and PauseMenuButton("Abandon job and return to HQ", "main_top") then
		ServerCall("server.abortJob")
	end

	for _, body in ipairs(client.valuables) do
		if IsHandleValid(body) and HasTag(body, "valuable") and IsBodyVisible(body, 6) then
			local alpha = (client.highlight[body] or 1) - dt * 2
			client.highlight[body] = alpha
			if alpha > 0 then
				DrawBodyHighlight(body, alpha)
			end
		else
			client.highlight[body] = nil
		end
	end
end

local function drawYardMarker(position, text, complete)
	local x, y, depth = UiWorldToPixel(position)
	if depth <= 0 or depth > 70 or x < 80 or x > UiWidth() - 80 or y < 25 or y > UiHeight() - 70 then
		return
	end
	UiPush()
	UiTranslate(x, y)
	UiAlign("center middle")
	UiFont("bold.ttf", 19)
	local width = UiGetTextSize(text)
	UiColor(0.07, 0.12, 0.13, 0.9)
	UiRoundedRect(width + 23, 31, 5)
	if complete then
		UiColor(0.60, 0.90, 0.71)
	else
		UiColor(1, 0.83, 0.54)
	end
	UiText(text)
	UiPop()
end

-- One row per award, or a header plus one row per condition when an award
-- bundles several conditions.
local function yardRows()
	local rows = {}
	for awardIndex, award in ipairs(contract.awards) do
		local status = shared.awards[awardIndex]
		local suffix = award.required and "" or " (bonus)"
		if #award.conditions == 1 then
			rows[#rows + 1] = { text = award.name .. suffix .. "  •  " .. status.conditions[1].text, pass = status.pass }
		else
			local kind = award.required and "Required" or "Bonus"
			rows[#rows + 1] = { text = string.format("%s +%d  %s", kind, award.points, award.name), pass = status.pass, bold = true }
			for conditionIndex, condition in ipairs(award.conditions) do
				local conditionStatus = status.conditions[conditionIndex]
				rows[#rows + 1] = { text = condition.name .. "  •  " .. conditionStatus.text, pass = conditionStatus.pass, indent = 16 }
			end
		end
	end
	return rows
end

local function drawYard()
	if shared.result then
		local result = shared.result
		local budget = contractBudget(contract)
		UiPush()
		UiTranslate(UiCenter(), UiMiddle())
		UiAlign("center middle")
		UiColor(0.07, 0.12, 0.13, 0.96)
		UiRoundedRect(480, 178, 9)
		UiTranslate(0, -46)
		UiColor(0.60, 0.90, 0.71)
		UiFont("bold.ttf", 30)
		UiText("Contract complete")
		UiTranslate(0, 41)
		UiColor(0.94, 0.96, 0.92)
		UiFont("regular.ttf", 22)
		UiText(string.format("Run %d/%d   |   Best %d/%d   |   +%d career points",
			result.points, budget, result.best, budget, result.gained))
		UiTranslate(0, 46)
		UiText("Returning to headquarters")
		UiPop()
		return
	end

	local rows = shared.awards and not shared.jobError and yardRows() or {}
	local supplies = shared.supplies or {}
	local height = shared.jobError and 172 or (88 + #rows * 26 + #supplies * 22)
	UiPush()
	UiTranslate(27, 28)
	UiAlign("left top")
	UiColor(0.07, 0.12, 0.13, 0.91)
	UiRoundedRect(470, height, 7)
	officeText(17, 13, 25, contract.title .. "  •  " .. contract.subject, true)
	if shared.jobError then
		UiWordWrap(430)
		officeText(17, 52, 18, shared.jobError, false, true)
	elseif shared.awards then
		local y = 49
		for _, row in ipairs(rows) do
			officeText(17 + (row.indent or 0), y, 18, row.text, row.bold, row.pass)
			y = y + 26
		end
		for _, line in ipairs(supplies) do
			officeText(17, y, 16, line, false, true)
			y = y + 22
		end
		local hint = shared.jobHint
		if not hint and shared.sealLost then
			hint = "A required seal was lost. The host can abandon and retry."
		elseif not hint then
			hint = shared.requirementsMet and "Submit the job at the green handoff post."
				or "Complete the required work, then submit the job."
		end
		officeText(17, y + 6, 17, hint, true, true)
	end
	UiPop()

	if shared.markers and shared.handoffMarker and not shared.jobError then
		for _, marker in ipairs(shared.markers) do
			drawYardMarker(marker.pos, marker.text, marker.pass)
		end
		drawYardMarker(shared.handoffMarker, "Contract handoff", shared.requirementsMet)
	end
end

local function drawCoopInbox(player)
	local selected = shared.inboxViewers[player]
	local page = 0
	local mail = inboxMail()
	for index, id in ipairs(mail) do
		if id == selected then
			page = math.floor((index - 1) / inboxPageSize)
		end
	end
	local hint = IsPlayerHost(player) and "Arrow keys choose. Interact again to launch."
		or "Arrow keys choose. The host launches the contract."
	UiPush()
	UiTranslate(27, 28)
	UiScale(math.min((UiWidth() * 0.48 - 27) / 960, UiHeight() * 0.7 / 540, 0.9))
	drawInbox(selected, false, hint, page)
	UiPop()
end

function client.draw()
	if GetPlayerScreen() ~= 0 or GetBool("game.map.enabled") then
		return
	end
	local player = GetLocalPlayer()
	local respawnIn = shared.respawnIn and shared.respawnIn[player]
	if contract then
		drawYard()
	elseif IsMultiplayer() then
		if shared.inboxViewers and shared.inboxViewers[player] then
			drawCoopInbox(player)
		else
			officeText(27, 28, 23, "Operate the dispatch computer to read the briefing.", true)
		end
	elseif client.inbox then
		UiMakeInteractive()
		UiPush()
		UiColor(0, 0, 0, 0.67)
		UiRect(UiWidth(), UiHeight())
		UiTranslate(UiCenter(), UiMiddle())
		UiScale(math.min(UiWidth() / 1000, UiHeight() / 620, 1.2))
		UiTranslate(-480, -292)
		local action, argument = drawInbox(client.selected, true, nil, client.page)
		if action == "page" then
			client.page = argument
		elseif action then
			if action == "read" then
				client.selected = argument
			end
			ServerCall("server.officeAction", action, argument)
		end
		if officeButton(796, 550, 164, 39, "Close inbox") then
			client.inbox = false
		end
		UiPop()
	else
		officeText(27, 28, 23, "Operate the dispatch computer to view contracts.", true)
	end
	if respawnIn then
		UiPush()
		UiTranslate(UiCenter(), UiHeight() - 100)
		UiAlign("center middle")
		UiFont("bold.ttf", 24)
		UiText("Respawning in " .. respawnIn)
		UiPop()
	end
end

-- Record the exact text of any error raised by an engine callback.
DebugLog.wrap("career.server", server)
DebugLog.wrap("career.client", client)
