#version 2
#include "../probelog.lua"

local function height(tag)
	local empty, high = IsTriggerEmpty(FindTrigger(tag, true), false)
	return empty and 0 or high[2]
end

function server.tick()
	if server.reported then return end
	server.reported = true
	local occupied = height("market_occupied")
	local cleared = height("market_cleared")
	ProbeLog.result("marinaclearance", "A260", math.abs(occupied - 0.9) < 0.06 and math.abs(cleared - 0.3) < 0.06,
		string.format("occupied %.3f m, cleared %.3f m", occupied, cleared))
end
