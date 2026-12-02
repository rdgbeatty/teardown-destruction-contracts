#version 2

#include "../probelog.lua"

-- A55: a job layer instanced under a rotated <scene> lands in the same frame
-- as the map's own top-level elements.
local function v(p)
	return string.format("(%.2f %.2f %.2f)", p[1], p[2], p[3])
end

function server.init()
	server.done = false
end

function server.tick()
	if server.done then
		return
	end
	server.done = true
	local direct = GetLocationTransform(FindLocation("probe_direct", true)).pos
	local layered = GetLocationTransform(FindLocation("probe_layered", true)).pos
	local lower, upper = GetTriggerBounds(FindTrigger("probe_layered_box", true))
	local size = VecSub(upper, lower)
	local applied = math.abs(direct[1] + 3) < 0.05 and math.abs(direct[3] + 5) < 0.05
	ProbeLog.line("rootrot", "scene root rotation " .. (applied and "applies" or "does not apply")
		.. ": direct location at " .. v(direct) .. ", authored (3 1 5)")
	ProbeLog.result("rootrot", "A55", VecLength(VecSub(direct, layered)) < 0.05
		and math.abs(size[1] - 2) < 0.05 and math.abs(size[3] - 4) < 0.05,
		"layer location " .. v(layered) .. " vs direct " .. v(direct) .. ", layer trigger size " .. v(size)
		.. " (authored 2 1 4)")
end
