#version 2
#include "../probelog.lua"

local function top(trigger)
	local empty, point = IsTriggerEmpty(trigger, false)
	return empty and 0 or point[2]
end

function server.init()
	local marble = FindTrigger("mr_marble", true)
	local parquet = FindTrigger("mr_parquet", true)
	server.window = FindTrigger("mr_window", true)
	server.startHeight = top(server.window)
	local upper, middle = top(marble), top(parquet)
	-- The probe tests the material tiers only. It does not measure blast size or cost.
	MakeHole(Vec(0, 8.45, 0), 1.1, 1.1, 0, true)
	MakeHole(Vec(0, 4.15, 0), 1.1, 1.1, 0, true)
	local afterUpper, afterMiddle = top(marble), top(parquet)
	ProbeLog.result("mallreopen", "A240", upper > 8 and middle > 4 and afterUpper == 0 and afterMiddle == 0,
		string.format("marble %.2f to %.2f, showroom %.2f to %.2f", upper, afterUpper, middle, afterMiddle))
	server.elapsed = 0
end

function server.tick(dt)
	if server.reported then return end
	server.elapsed = server.elapsed + dt
	if server.elapsed < 3 then return end
	server.reported = true
	local height = top(server.window)
	local y = GetBodyTransform(FindBody("mr_drop", true)).pos[2]
	ProbeLog.result("mallreopen", "A241", server.startHeight == 0 and height > 0.3 and math.abs(y) < 0.1,
		string.format("window height %.2f to %.2f, dropped body y %.2f", server.startHeight, height, y))
end
