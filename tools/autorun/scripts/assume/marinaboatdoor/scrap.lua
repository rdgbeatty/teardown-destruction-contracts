#version 2
#include "../probelog.lua"

local function top(tag)
	local empty, high = IsTriggerEmpty(FindTrigger(tag, true), false)
	return empty and 0 or high[2]
end

function server.tick()
	if server.reported then return end
	server.reported = true
	local loaded = top("mbd_loaded")
	local cleared = top("mbd_cleared")
	ProbeLog.result("marinaboatdoor", "A320", math.abs(loaded - 1.4) < 0.05 and math.abs(cleared - 0.5) < 0.0001,
		string.format("apron next to wall: loaded %.4f m, cleared %.4f m", loaded, cleared))
end
