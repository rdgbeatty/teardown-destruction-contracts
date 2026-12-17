#version 2
#include "../probelog.lua"

-- The seal needs exactly one shape. The stock wall's support is checked on site.
function server.init()
	local shapes = FindShapes("dc_market_window", true)
	local voxels = #shapes == 1 and GetShapeVoxelCount(shapes[1]) or 0
	local fixed = #shapes == 1 and not IsBodyDynamic(GetShapeBody(shapes[1]))
	ProbeLog.result("frustmarket", "A223", fixed and voxels > 0,
		string.format("window shapes %d, fixed %s, voxels %d", #shapes, tostring(fixed), voxels))
end
