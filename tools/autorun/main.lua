-- Demolition Career Autorun: unattended in-game test runner and debug collector.
--
-- A global mod, so this script runs in every level, but not in the main menu
-- (M1 is false). tools/run_ingame.py writes plan.lua and starts the game; once
-- any level is started by hand, this script takes over and follows its plan. The runner reads the results from this
-- mod's save data after the game quits.
--
-- Plan = { runId = "...", steps = { step, ... } }
--   { kind = "boot" }  passes once this script runs in the first level
--   { kind = "play", mod = "<mod id>", path = "MOD/x.xml", layers = "",
--     wait = 8, actions = { ... }, checks = { ... } }
--     mod (optional): the step needs this mod's level to have been started by
--       hand, since nothing can switch mods from a level (M2 is false).
--     path (optional): loads this autorun mod's own scene with StartLevel; MOD/
--       is this mod's folder (M9). Without a path the checks run in place.
--     Then waits `wait` seconds and runs the checks.
--   { kind = "launch", mod = "<career mod id>", contract = "<id>", scene = "<scene id>",
--     wait = 8, checks = { ... } }
--     Drives the career's real launch path from its HQ: focuses the dispatch
--     terminal, writes read:<id> and launch:<id> to the office request key (as
--     the terminal screen does), checks the job scene the career starts, then
--     writes "abort" to the job request key and continues once back in the HQ.
--     Several launch steps run in one game launch.
--
-- Output lines go to savegame.mod.dcautorun.out (count, n1..nN). Lines
-- starting with PASS or FAIL are check results; lines starting with "| " are
-- debug lines collected from the level's scripts (level.dcdebug).

#include "plan.lua"

local root = "savegame.mod.dcautorun."
local debugRoot = "level.dcdebug."
local outMax = 2000
local launchTimeout = 20
local officeRequestKey = "level.democareer.office.request"
local jobRequestKey = "level.democareer.job.request"
local hqLevel = "demolitioncareerhq"

local state = { lines = {}, collected = 0, time = 0 }

local function out(text)
	local count = GetInt(root .. "out.count")
	if count >= outMax then
		return
	end
	count = count + 1
	SetInt(root .. "out.count", count)
	SetString(root .. "out.n" .. count, text)
	if state.active then
		DebugPrint("DC autorun: " .. text)
	end
end

local function collect()
	local count = GetInt(debugRoot .. "count")
	for index = state.collected + 1, count do
		local text = GetString(debugRoot .. "n" .. index)
		state.lines[#state.lines + 1] = text
		out("| " .. text)
	end
	state.collected = count
end

local function anyLine(fragment)
	for _, text in ipairs(state.lines) do
		if string.find(text, fragment, 1, true) then
			return true
		end
	end
	return false
end

------------------------------------------------------------------------------
-- Actions and checks run inside a level
------------------------------------------------------------------------------

local actions = {}

function actions.focus(action)
	local screen = FindScreen(action.screen, true)
	SetPlayerScreen(screen)
	return "focus screen " .. action.screen .. " (" .. screen .. ")"
end

local checks = {}

function checks.line(check)
	return anyLine(check.contains), "a debug line contains '" .. check.contains .. "'"
end

function checks.noerror()
	return not anyLine(": ERROR "), "no script reported an error"
end

function checks.nofail()
	return not anyLine("FAIL"), "no probe line reported FAIL"
end

function checks.body(check)
	return FindBody(check.tag, true) ~= 0, "a body tagged " .. check.tag .. " exists"
end

function checks.screen(check)
	return FindScreen(check.tag, true) ~= 0, "a screen tagged " .. check.tag .. " exists"
end

function checks.bodytag(check)
	local body = FindBody(check.tag, true)
	return body ~= 0 and HasTag(body, check.has), "body " .. check.tag .. " has tag " .. check.has
end

function checks.registry(check)
	local value = GetInt(check.key)
	return value >= check.min, check.key .. " >= " .. check.min .. " (is " .. value .. ")"
end

function checks.focused(check)
	local screen = FindScreen(check.screen, true)
	return screen ~= 0 and GetPlayerScreen() == screen, "the player is focused on screen " .. check.screen
end

------------------------------------------------------------------------------
-- Plan execution
------------------------------------------------------------------------------

local function finish()
	SetString(root .. "done", Plan.runId)
	out("run " .. Plan.runId .. " complete")
	state.active = false
	Command("game.quit")
end

local function advance()
	local index = GetInt(root .. "step") + 1
	SetInt(root .. "step", index)
	SetString(root .. "phase", "")
	state.time = 0
	state.acted = false
	state.focused, state.read, state.requestedHere, state.abortTime = nil, nil, nil, nil
	if not Plan.steps[index] then
		finish()
	end
end

local steps = {}

function steps.boot(step, index)
	out(string.format("PASS step %d boot: the autorun script took over in level '%s' of mod '%s'",
		index, GetString("game.levelid"), GetString("game.mod")))
	advance()
end

function steps.play(step, index)
	local phase = GetString(root .. "phase")
	local levelId = "dcautorun" .. index
	if phase == "" then
		if step.mod and GetString("game.mod") ~= step.mod then
			out(string.format("FAIL step %d play: needs mod %s started by hand, but this is mod '%s'",
				index, step.mod, GetString("game.mod")))
			advance()
			return
		end
		if not step.path then
			SetString(root .. "phase", "running")
			out(string.format("step %d play: checking in place, level '%s', mod '%s'",
				index, GetString("game.levelid"), GetString("game.mod")))
			state.time = 0
			return
		end
		SetString(root .. "phase", "launching")
		out(string.format("step %d play: StartLevel %s %s layers '%s' from level '%s'",
			index, levelId, step.path, step.layers or "", GetString("game.levelid")))
		state.launchedHere = true
		StartLevel(levelId, step.path, step.layers or "")
		return
	end
	if state.launchedHere then
		if state.time > launchTimeout then
			out("FAIL step " .. index .. " play: no level change " .. launchTimeout .. " s after StartLevel")
			advance()
		end
		return
	end
	if phase == "launching" then
		-- Only a level loaded under this step's own ID counts as arrival.
		if GetString("game.levelid") ~= levelId then
			out(string.format("FAIL step %d play: landed in level '%s' of mod '%s', expected '%s'",
				index, GetString("game.levelid"), GetString("game.mod"), levelId))
			advance()
			return
		end
		SetString(root .. "phase", "running")
		out(string.format("step %d play: arrived in level '%s', mod '%s'",
			index, GetString("game.levelid"), GetString("game.mod")))
	end
	if not state.acted and state.time >= (step.actAfter or 2) then
		state.acted = true
		for _, action in ipairs(step.actions or {}) do
			out("step " .. index .. " action: " .. actions[action.kind](action))
		end
	end
	if state.time >= (step.wait or 8) then
		for _, check in ipairs(step.checks or {}) do
			local ok, label = checks[check.kind](check)
			out((ok and "PASS" or "FAIL") .. " step " .. index .. " " .. label)
		end
		advance()
	end
end

-- Phases (kept in save data across level loads): "" in the HQ, "launching"
-- after the launch request, "running" in the job scene, "returning" after the
-- abort request. state.requestedHere marks that the current level made the
-- request, so a new level (where state is fresh) means the change happened.
function steps.launch(step, index)
	local phase = GetString(root .. "phase")
	local actAfter = step.actAfter or 2
	if phase == "" then
		if step.mod and GetString("game.mod") ~= step.mod then
			out(string.format("FAIL step %d launch: needs mod %s started by hand, but this is mod '%s'",
				index, step.mod, GetString("game.mod")))
			advance()
			return
		end
		local screen = FindScreen("career_terminal", true)
		if screen == 0 then
			out(string.format("FAIL step %d launch: no dispatch terminal in level '%s'", index, GetString("game.levelid")))
			advance()
			return
		end
		if state.time >= actAfter and not state.focused then
			state.focused = true
			SetPlayerScreen(screen)
			out(string.format("step %d launch: focused the terminal in level '%s'", index, GetString("game.levelid")))
		elseif state.time >= actAfter + 0.5 and not state.read then
			state.read = true
			SetString(officeRequestKey, "read:" .. step.contract)
		elseif state.time >= actAfter + 1 then
			SetString(officeRequestKey, "launch:" .. step.contract)
			SetString(root .. "phase", "launching")
			state.requestedHere = true
			out(string.format("step %d launch: requested launch:%s", index, step.contract))
		end
	elseif phase == "launching" then
		if state.requestedHere then
			if state.time > actAfter + 1 + launchTimeout then
				out(string.format("FAIL step %d launch: the career did not start %s within %d s (request '%s')",
					index, step.scene, launchTimeout, GetString(officeRequestKey)))
				advance()
			end
		elseif GetString("game.levelid") == step.scene then
			SetString(root .. "phase", "running")
			out(string.format("step %d launch: arrived in level '%s'", index, step.scene))
		else
			out(string.format("FAIL step %d launch: landed in level '%s', expected '%s'",
				index, GetString("game.levelid"), step.scene))
			advance()
		end
	elseif phase == "running" then
		if state.time >= (step.wait or 8) then
			for _, check in ipairs(step.checks or {}) do
				local ok, label = checks[check.kind](check)
				out((ok and "PASS" or "FAIL") .. " step " .. index .. " " .. label)
			end
			SetString(jobRequestKey, "abort")
			SetString(root .. "phase", "returning")
			state.requestedHere = true
			state.abortTime = state.time
		end
	elseif phase == "returning" then
		if state.requestedHere then
			if state.time > state.abortTime + launchTimeout then
				out(string.format("FAIL step %d launch: the abort request did not return to the HQ within %d s",
					index, launchTimeout))
				advance()
			end
		elseif GetString("game.levelid") == hqLevel then
			out(string.format("step %d launch: back in the HQ", index))
			advance()
		else
			out(string.format("FAIL step %d launch: after the abort, landed in level '%s'", index, GetString("game.levelid")))
			advance()
		end
	end
end

------------------------------------------------------------------------------
-- Engine callbacks
------------------------------------------------------------------------------

function init()
	SetBool(debugRoot .. "echo", true)
	if Plan and Plan.runId and GetString(root .. "done") ~= Plan.runId then
		state.active = true
		if GetString(root .. "run") ~= Plan.runId then
			ClearKey(root .. "out")
			SetString(root .. "run", Plan.runId)
			SetInt(root .. "step", 1)
			SetString(root .. "phase", "")
			out("run " .. Plan.runId .. " started")
		end
	else
		-- No plan: keep the debug lines of the latest level played by hand.
		ClearKey(root .. "out")
		SetString(root .. "run", "")
	end
	out(string.format("init state %s, level '%s', mod '%s'",
		GetString("game.state"), GetString("game.levelid"), GetString("game.mod")))
end

function tick(dt)
	collect()
	if not state.active then
		return
	end
	state.time = state.time + dt
	local index = GetInt(root .. "step")
	local step = Plan.steps[index]
	if not step then
		finish()
	elseif not steps[step.kind] then
		out("FAIL step " .. index .. ": unknown step kind " .. tostring(step.kind))
		advance()
	else
		steps[step.kind](step, index)
	end
end
