#version 2
#include "../probelog.lua"

function server.init()
	local returns = FindShapes("office_return", true)
	ProbeLog.result("leeoffice", "A181", #returns == 2,
		string.format("found %d of 2 adjacent green walls", #returns))
	local liner = FindShape("office_liner", true)
	if liner == 0 then
		ProbeLog.result("leeoffice", "A180", false, "missing stock security liner")
		return
	end
	local before = GetShapeVoxelCount(liner)
	local lo, hi = GetShapeBounds(liner)
	-- Cover the entire 13 m sheet. All 1032 voxels share one palette index.
	MakeHole(VecLerp(lo, hi, 0.5), 7, 7, 0, true)
	local left = IsHandleValid(liner) and GetShapeVoxelCount(liner) or 0
	ProbeLog.result("leeoffice", "A180", before == 1032 and left == 0,
		string.format("liner after medium cut: %d of %d voxels remain", left, before))
end
