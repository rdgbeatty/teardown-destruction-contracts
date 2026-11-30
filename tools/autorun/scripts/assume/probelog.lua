-- Probe result lines, in the same level.dcdebug format as the career's
-- debuglog.lua, so the autorun mod collects them.
local function line(source, text)
	local count = GetInt("level.dcdebug.count") + 1
	SetInt("level.dcdebug.count", count)
	SetString("level.dcdebug.n" .. count, source .. ": " .. text)
end

local function result(source, id, passed, detail)
	line(source, (passed and "PASS " or "FAIL ") .. id .. " " .. detail)
end

ProbeLog = { line = line, result = result }
