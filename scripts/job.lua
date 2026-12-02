-- Contract flow on a job site: load the objectives, sample them every few
-- seconds, handle handoff, abort and interactions, and record the result.
--
-- Server state: server.contract, server.contractId, server.targets,
-- server.handoff, server.abortPost, server.sampleElapsed, server.hintTime,
-- server.returnTime.
-- Shared: shared.jobError, shared.jobHint, shared.result, shared.handoffMarker,
-- and the objective snapshot (shared.awards, shared.markers,
-- shared.requirementsMet, shared.requiredLost).
assert(Contracts and CareerRecord and Objectives and Supplies and Crew and Valuables and Transition and DebugLog,
	"job.lua: include contracts, record, objectives, supplies, crew, valuables, transition and debuglog first")
local contractPlayable = Contracts.playable
local readCareerRecord = CareerRecord.read
local writeCareerRecord = CareerRecord.write
local canInteract = Crew.canInteract

local sampleInterval = 5
local hintDuration = 4
local returnDelay = 4
-- Solo requests from other scripts, like the terminal's office requests. The
-- in-game runner (tools/run_ingame.py) writes "abort" here to leave a job site
-- the way the pause menu's "Abandon job" does.
local requestKey = "level.democareer.job.request"

-- Measure every condition now and publish the complete snapshot.
local function sampleObjectives()
	local snapshot = Objectives.sample(server.contract, server.targets)
	shared.awards = snapshot.awards
	shared.markers = snapshot.markers
	shared.requirementsMet = snapshot.requirementsMet
	shared.requiredLost = snapshot.requiredLost
	shared.lostName = snapshot.lostName
	return snapshot.points, snapshot.requirementsMet
end

local function loadYard()
	server.handoff = FindBody("dc_handoff", true)
	local handoffMarker = FindLocation("dc_handoff_marker", true)
	if server.handoff == 0 or handoffMarker == 0 then
		return "Missing contract handoff post."
	end
	shared.handoffMarker = GetLocationTransform(handoffMarker).pos

	local targets, errorMessage = Objectives.load(server.contract)
	if not targets then
		return errorMessage
	end
	server.targets = targets
	sampleObjectives()
	SetTag(server.handoff, "interact", "Submit contract")
end

local function finish()
	if shared.jobError or shared.result or Transition.pending() then
		return
	end

	local points, requirementsMet = sampleObjectives()
	server.sampleElapsed = 0
	if not requirementsMet then
		shared.jobHint = "Complete every required item before submitting."
		server.hintTime = hintDuration
		return
	end
	local record, errorMessage = readCareerRecord()
	if not record then
		shared.jobError = errorMessage
		return
	end

	local contractId = server.contractId
	local bestKey = "best." .. contractId
	local previousBest = record[bestKey] or 0
	local best = math.max(previousBest, points)
	local gained = best - previousBest
	record[bestKey] = best
	record["latest." .. contractId] = points
	record["gained." .. contractId] = gained
	writeCareerRecord(record)
	shared.result = { points = points, best = best, gained = gained }
	server.returnTime = returnDelay
	RemoveTag(server.handoff, "interact")
	if server.abortPost ~= 0 then
		RemoveTag(server.abortPost, "interact")
	end
end

local function abort()
	if not Transition.pending() and not shared.result then
		Transition.toOffice()
	end
end

-- `recordError` is the career record's read error, if any.
local function init(contractId, contract, recordError)
	server.contractId = contractId
	server.contract = contract
	server.abortPost = FindBody("dc_abort", true)
	if server.abortPost ~= 0 then
		SetTag(server.abortPost, "interact", "Abandon contract (host)")
	end
	server.sampleElapsed = 0
	server.hintTime = 0
	SetString(requestKey, "")
	if not contractPlayable(contract) then
		shared.jobError = "This contract has no job site yet."
	else
		shared.jobError = loadYard() or recordError
	end
	if not shared.jobError then
		Supplies.load(contract)
	end
	Valuables.load()
	if shared.jobError then
		DebugPrint("Demolition Career: " .. shared.jobError)
	end
	DebugLog.line("career", "job init, error " .. tostring(shared.jobError))
end

local function handleInteractions()
	local submitRequested = false
	local abortRequested = false
	for player in Players() do
		local state = Crew.member(player)
		if canInteract(player) and InputPressed("interact", player) and state then
			local body = GetPlayerInteractBody(player)
			if body ~= 0 and body == server.handoff then
				submitRequested = true
			elseif body ~= 0 and body == server.abortPost and IsPlayerHost(player) then
				abortRequested = true
			elseif not Valuables.take(player, body) then
				Supplies.use(player, body, state)
			end
		end
	end
	if submitRequested then
		finish()
	end
	if abortRequested then
		abort()
	end
end

local function handleRequest()
	local request = GetString(requestKey)
	if request ~= "" then
		SetString(requestKey, "")
		if request == "abort" and not IsMultiplayer() then
			DebugLog.line("career", "job abort requested")
			abort()
		end
	end
end

local function tick(dt)
	handleRequest()
	if shared.result then
		server.returnTime = server.returnTime - dt
		if server.returnTime <= 0 then
			Transition.toOffice()
		end
		return
	end

	if not shared.jobError then
		Objectives.tick(server.contract, server.targets, dt)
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

	Valuables.prune()
	handleInteractions()
end

-- Public interface (module pattern: see contracts.lua).
Job = {
	init = init,
	tick = tick,
	abort = abort,
}
