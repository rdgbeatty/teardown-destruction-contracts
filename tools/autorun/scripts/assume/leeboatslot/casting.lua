#version 2
#include "../probelog.lua"

local function height(tag)
	local empty, high = IsTriggerEmpty(FindTrigger(tag, true), false)
	return empty and 0 or high[2]
end

function server.tick()
	if server.reported then return end
	server.reported = true
	local occupied = height("casting_occupied")
	local cleared = height("casting_cleared")
	ProbeLog.result("leeboatslot", "A280", math.abs(occupied - 2.2) < 0.06 and math.abs(cleared - 0) < 0.06,
		string.format("occupied %.3f m, cleared %.3f m", occupied, cleared))
end
