-- Debug lines for in-game smoke tests (see tools/run_ingame.py).
--
-- Lines go to the level registry under level.dcdebug, where the Demolition
-- Career Autorun mod collects them into its save data for the test runner.
-- Level keys reset on every level load, so this costs nothing between levels.
-- They are only echoed to the on-screen debug console while the autorun mod
-- is active (it sets level.dcdebug.echo), so normal play stays clean.

local prefix = "level.dcdebug."
local reported = {}

local function line(source, text)
	local count = GetInt(prefix .. "count") + 1
	SetInt(prefix .. "count", count)
	SetString(prefix .. "n" .. count, source .. ": " .. text)
	if GetBool(prefix .. "echo") then
		DebugPrint("DC " .. source .. ": " .. text)
	end
end

local function pack(...)
	return { n = select("#", ...), ... }
end

-- Calls fn(...). If it raises, the first occurrence of each distinct error is
-- recorded with its exact message, then the error is raised again unchanged.
local function guard(source, fn, ...)
	local results = pack(pcall(fn, ...))
	if not results[1] then
		local message = tostring(results[2])
		if not reported[source .. message] then
			reported[source .. message] = true
			line(source, "ERROR " .. message)
		end
		error(message, 0)
	end
	return unpack(results, 2, results.n)
end

-- Wraps every function in a callback table (server or client), including the
-- ones reached through ServerCall, so their errors are recorded.
local function wrap(source, callbacks)
	for name, fn in pairs(callbacks) do
		if type(fn) == "function" then
			local label = source .. "." .. name
			callbacks[name] = function(...)
				return guard(label, fn, ...)
			end
		end
	end
end

-- Public interface (see contracts.lua for why this is a global table).
DebugLog = {
	line = line,
	guard = guard,
	wrap = wrap,
}
