#version 2
#include "../probelog.lua"

-- A large soft/medium hole tests the complete mix of materials, not fuel use.
function server.init()
	local clear, results = true, {}
	for _, part in ipairs({"belt", "end", "corner", "glass", "control"}) do
		local shape = FindShape("qb_" .. part, true)
		local before, left = 0, 0
		if shape ~= 0 then
			before = GetShapeVoxelCount(shape)
			local low, high = GetShapeBounds(shape)
			MakeHole(VecLerp(low, high, 0.5), 3, 3, 0, true)
			if IsHandleValid(shape) then left = GetShapeVoxelCount(shape) end
		end
		clear = clear and before > 0 and left == 0
		results[#results + 1] = string.format("%s %d/%d", part, left, before)
	end
	ProbeLog.result("quilezbypass", "A160", clear, "remaining " .. table.concat(results, ", "))

	local presses = FindShapes("qb_press", true)
	local counts = {}
	for _, shape in ipairs(presses) do
		counts[#counts + 1] = GetShapeVoxelCount(shape)
	end
	table.sort(counts)
	ProbeLog.result("quilezbypass", "A161", #counts == 3 and counts[1] > 0,
		"press voxel counts " .. table.concat(counts, ", "))
end
