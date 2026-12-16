-- Contract flow on a job site: load the objectives, sample them (every
-- second, and sooner after a hit), finish the contract, handle abort and interactions, and record the
-- result.
--
-- Finishing: when every award passes (bonuses included) a countdown starts and
-- the contract completes if a fresh measurement at its end still passes them
-- all. Once the required work is done, any crew member can also finish early by
-- holding interact while not aiming at anything usable.
--
-- Server state: server.contract, server.contractId, server.targets,
-- server.abortPost, server.sampleElapsed, server.sampleSoon, server.hintTime, server.returnTime,
-- server.autoTime, server.holdTime.
-- Shared: shared.jobError, shared.jobHint, shared.result, shared.autoFinishIn,
-- shared.finishHold, and the objective snapshot (shared.awards, shared.markers,
-- shared.requirementsMet, shared.allPass, shared.requiredLost).
assert(Contracts and CareerRecord and Economy and Finds and Objectives and Supplies and Crew and Valuables and Transition and DebugLog,
	"job.lua: include contracts, record, economy, finds, objectives, supplies, crew, valuables, transition and debuglog first")
local contractPlayable = Contracts.playable
local readCareerRecord = CareerRecord.read
local writeCareerRecord = CareerRecord.write
local canInteract = Crew.canInteract

-- Destruction feedback (a first step; the user revisits it after playtesting,
-- docs/HANDOFF.md). A full sample every second, and a quicker one after an
-- explosion or a shot lands (events arrive the tick after, A82/A83) or while a
-- crew member holds the tool button (no engine event for the sledge or torch).
-- Measurements see damage in the tick it happens (A84).
local sampleInterval = 1
local quickInterval = 0.25
local hintDuration = 4
local returnDelay = 4
-- Seconds between every award passing and the contract completing: gives
-- falling debris time to settle; the measurement at the end must still pass.
local autoFinishDelay = 5
-- Seconds of holding interact to finish early.
local holdDuration = 1.5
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
	shared.allPass = snapshot.allPass
	shared.requiredLost = snapshot.requiredLost
	shared.lostName = snapshot.lostName
	return snapshot
end

local function setAutoTime(seconds)
	server.autoTime = seconds
	local shown = seconds and math.max(1, math.ceil(seconds - 1e-6)) or nil
	if shared.autoFinishIn ~= shown then
		shared.autoFinishIn = shown
	end
end

local function loadYard()
	local targets, errorMessage = Objectives.load(server.contract)
	if not targets then
		return errorMessage
	end
	server.targets = targets
	if sampleObjectives().allPass then
		setAutoTime(autoFinishDelay)
	end
end

-- `early` is the player who held interact to finish, or nil when the countdown
-- after every award passing ran out. Takes a fresh measurement first.
local function finish(early)
	if shared.jobError or shared.result or Transition.pending() then
		return
	end

	local snapshot = sampleObjectives()
	server.sampleElapsed = 0
	if not early and not snapshot.allPass then
		setAutoTime(nil)
		return
	end
	if not snapshot.requirementsMet then
		setAutoTime(nil)
		shared.jobHint = "Complete every required item before finishing."
		server.hintTime = hintDuration
		return
	end
	local points = snapshot.points
	local record, errorMessage = readCareerRecord()
	errorMessage = errorMessage or (record and Economy.check(record))
	if errorMessage then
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
	-- Contract fees, bonus and rank cash, credited once each, in the same write.
	local receipt = Economy.settle(record, contractId)
	writeCareerRecord(record)
	-- Rank names are loc@ keys, which do not translate inside a longer string.
	local rankScores = {}
	for _, rank in ipairs(receipt.ranks) do
		rankScores[#rankScores + 1] = tostring(rank.score)
	end
	shared.result = { points = points, best = best, gained = gained, allPass = snapshot.allPass,
		finishedBy = early and IsMultiplayer() and GetPlayerName(early) or nil,
		fee = receipt.fee, bonusCash = receipt.bonus, rankCash = receipt.rank, arrears = receipt.arrears,
		rankScores = table.concat(rankScores, ", "), cash = record.cash or 0 }
	setAutoTime(nil)
	shared.finishHold = nil
	server.returnTime = returnDelay
	if server.abortPost ~= 0 then
		RemoveTag(server.abortPost, "interact")
	end
end

-- The HUD's find count for this map (shared.finds = { left, total }).
local function publishFinds()
	local record = readCareerRecord()
	local left, total = 0, 0
	if record then
		left, total = Finds.remaining(record, server.contractId)
	end
	shared.finds = total > 0 and { left = left, total = total } or nil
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
	server.holdTime = {}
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
	publishFinds()
	if shared.jobError then
		DebugPrint("Demolition Career: " .. shared.jobError)
	end
	DebugLog.line("career", "job init, error " .. tostring(shared.jobError))
end

local function handleInteractions(dt)
	local abortRequested = false
	local finishedBy = nil
	local longestHold = 0
	for player in Players() do
		local state = Crew.member(player)
		local body = state and canInteract(player) and GetPlayerInteractBody(player) or 0
		if state and canInteract(player) and InputPressed("interact", player) then
			if body ~= 0 and body == server.abortPost and IsPlayerHost(player) then
				abortRequested = true
			elseif Valuables.take(player, body) then
				publishFinds()
			else
				Supplies.use(player, body, state)
			end
		end
		-- Hold to finish early: only once the required work is done, and only
		-- while aiming at nothing usable, so it never fights a cabinet or post.
		local holding = state and canInteract(player) and shared.requirementsMet and body == 0
			and InputDown("interact", player)
		local held = holding and (server.holdTime[player] or 0) + dt or nil
		server.holdTime[player] = held
		if held then
			longestHold = math.max(longestHold, held)
			if held >= holdDuration then
				finishedBy = finishedBy or player
			end
		end
	end
	local shownHold = longestHold > 0 and math.floor(math.min(1, longestHold / holdDuration) * 10 + 0.5) / 10 or nil
	if shared.finishHold ~= shownHold then
		shared.finishHold = shownHold
	end
	if finishedBy then
		server.holdTime = {}
		finish(finishedBy)
	end
	if abortRequested then
		abort()
	end
end

-- Something that may have changed the site this tick: a blast, a shot, or a
-- crew member using a tool.
local function destructionActivity()
	if GetEventCount("explosion") > 0 or GetEventCount("projectilehit") > 0 then
		return true
	end
	for player in Players() do
		if Crew.member(player) and InputDown("usetool", player) then
			return true
		end
	end
	return false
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
		server.sampleSoon = server.sampleSoon or destructionActivity()
		if server.sampleElapsed >= sampleInterval or (server.sampleSoon and server.sampleElapsed >= quickInterval) then
			server.sampleElapsed = 0
			server.sampleSoon = false
			if not sampleObjectives().allPass then
				setAutoTime(nil)
			elseif not server.autoTime then
				setAutoTime(autoFinishDelay)
				dt = 0  -- the countdown runs from the next tick
			end
		end
		if server.autoTime then
			setAutoTime(server.autoTime - dt)
			if server.autoTime <= 0 then
				finish(nil)
			end
		end
	end
	if server.hintTime > 0 then
		server.hintTime = server.hintTime - dt
		if server.hintTime <= 0 then
			shared.jobHint = nil
		end
	end

	Valuables.prune()
	handleInteractions(dt)
end

-- Public interface (module pattern: see contracts.lua).
Job = {
	init = init,
	tick = tick,
	abort = abort,
}
