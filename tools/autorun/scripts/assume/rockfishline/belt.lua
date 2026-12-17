#version 2

#include "../probelog.lua"

-- Test every material in one repeat. A single soft/medium hole centred on
-- the sample must remove the whole brush. This does not measure tool economy.
function server.init()
	local shape = FindShape("fish_sample", true)
	if shape == 0 then
		ProbeLog.result("rockfishline", "A130", false, "Missing conveyor sample")
		return
	end
	local before = GetShapeVoxelCount(shape)
	-- Source XYZI (4,7,2), palette 159, centred across the brush width.
	local material = GetShapeMaterialAtIndex(shape, 4, 2, 7)
	local low, high = GetShapeBounds(shape)
	MakeHole(VecLerp(low, high, 0.5), 1.5, 1.5, 0, true)
	local left = IsHandleValid(shape) and GetShapeVoxelCount(shape) or 0
	ProbeLog.result("rockfishline", "A130", before > 0 and material ~= nil and material ~= "" and left == 0,
		string.format("belt sample %s, %d of %d voxels remain", tostring(material), left, before))
end
