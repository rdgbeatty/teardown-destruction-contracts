-- Objective registry and contract inspection.
--
-- Each condition kind lives in its own file under scripts/conditions/, so
-- adding a kind means adding a file and one include line in
-- scripts/condition-files.lua. This core never names a kind.
--
-- A kind file stands alone: it adds itself to the ObjectiveKinds registry
-- global, created by whichever file runs first, and reads Objectives.* helpers
-- only inside its functions, never at its top level (check_globals.py
-- enforces this for manifest members):
--
--   ObjectiveKinds = ObjectiveKinds or {}
--   ObjectiveKinds.<kind> = {
--     load = function(condition) -> target | nil, error message
--       Runs at job start, before players act. Find the tagged scene entities,
--       record baselines, and validate the authored data. Return nil and a
--       message naming condition.name if anything is missing.
--     evaluate = function(condition, target) -> pass, status text, markers
--       A fresh measurement. Markers are { pos = Vec, text = string, pass = bool }.
--     summary = function(condition) -> briefing line (inbox and terminal)
--     tick = function(condition, target, dt)   optional, runs every server tick
--     permanentLoss = true   optional: a failed required condition of this kind
--       cannot recover (a lost seal or destroyed cargo), so the HUD offers a retry
--   }
--
-- Kinds are also loaded in the terminal screen script for their summaries, so
-- a kind file must not touch server, client or shared at its top level.

local kinds = ObjectiveKinds or {}
ObjectiveKinds = kinds

-- Problems with the registered kinds, for the offline tests.
local function validate()
	local problems = {}
	for kind, definition in pairs(kinds) do
		for _, field in ipairs({ "load", "evaluate", "summary" }) do
			if type(definition[field]) ~= "function" then
				problems[#problems + 1] = kind .. " has no " .. field .. " function"
			end
		end
	end
	table.sort(problems)
	return problems
end

local function summary(condition)
	local kind = kinds[condition.kind]
	return kind and kind.summary(condition) or condition.name
end

-- Targets for every condition of a contract, indexed [award][condition].
local function loadTargets(contract)
	local targets = {}
	for awardIndex, award in ipairs(contract.awards) do
		targets[awardIndex] = {}
		for conditionIndex, condition in ipairs(award.conditions) do
			local kind = kinds[condition.kind]
			if not kind then
				return nil, "Unknown objective type for " .. condition.name .. "."
			end
			local target, errorMessage = kind.load(condition)
			if not target then
				return nil, errorMessage
			end
			targets[awardIndex][conditionIndex] = target
		end
	end
	return targets
end

local function tickTargets(contract, targets, dt)
	for awardIndex, award in ipairs(contract.awards) do
		for conditionIndex, condition in ipairs(award.conditions) do
			local tick = kinds[condition.kind].tick
			if tick then
				tick(condition, targets[awardIndex][conditionIndex], dt)
			end
		end
	end
end

-- Measure every condition now. Returns a complete snapshot:
--   awards          { { pass, conditions = { { pass, text } } } } per award
--   markers         world markers for the HUD
--   points          points of every passing award
--   requirementsMet every required award passes
--   allPass         every award passes, bonuses included
--   requiredLost    a required condition of a permanentLoss kind failed
--   lostName        the name of the first such condition, for the HUD
local function sample(contract, targets)
	local snapshot = { awards = {}, markers = {}, points = 0, requirementsMet = true, allPass = true, requiredLost = false }
	for awardIndex, award in ipairs(contract.awards) do
		local awardPass = true
		local rows = {}
		for conditionIndex, condition in ipairs(award.conditions) do
			local kind = kinds[condition.kind]
			local pass, text, markers = kind.evaluate(condition, targets[awardIndex][conditionIndex])
			rows[conditionIndex] = { pass = pass, text = text }
			awardPass = awardPass and pass
			for _, marker in ipairs(markers or {}) do
				snapshot.markers[#snapshot.markers + 1] = marker
			end
			if award.required and kind.permanentLoss and not pass then
				snapshot.lostName = snapshot.lostName or condition.name
				snapshot.requiredLost = true
			end
		end
		snapshot.awards[awardIndex] = { pass = awardPass, conditions = rows }
		if awardPass then
			snapshot.points = snapshot.points + award.points
		else
			snapshot.allPass = false
			if award.required then
				snapshot.requirementsMet = false
			end
		end
	end
	return snapshot
end

------------------------------------------------------------------------------
-- Helpers shared by condition kinds
------------------------------------------------------------------------------

-- Triggers carrying a tag, ordered by the tag's numeric value (tag=1, tag=2 ...).
local function taggedTriggers(tag)
	local triggers = FindTriggers(tag, true)
	table.sort(triggers, function(a, b)
		return (tonumber(GetTagValue(a, tag)) or 0) < (tonumber(GetTagValue(b, tag)) or 0)
	end)
	return triggers
end

local function triggerCenter(trigger)
	local lower, upper = GetTriggerBounds(trigger)
	return VecLerp(lower, upper, 0.5)
end

-- Angle in degrees between two rotations.
local function quatAngle(a, b)
	local dot = math.abs(a[1] * b[1] + a[2] * b[2] + a[3] * b[3] + a[4] * b[4])
	return math.deg(2 * math.acos(math.min(1, dot)))
end

-- Public interface.
Objectives = {
	validate = validate,
	kind = function(kind) return kinds[kind] end,
	summary = summary,
	load = loadTargets,
	tick = tickTargets,
	sample = sample,
	taggedTriggers = taggedTriggers,
	triggerCenter = triggerCenter,
	quatAngle = quatAngle,
}
