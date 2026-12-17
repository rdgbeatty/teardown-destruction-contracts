#version 2

#include "../probelog.lua"

-- Job 10, docs/assumptions/job-islatents.md.
-- A151: a static explosive-tagged shape (strength 10) beside a deck fire keeps >= 95% of its voxels.
-- A152: deck fires count in a box that starts 0.5 m below the deck top, and a box
--       starting at the deck top provides a comparison (why the fire box reaches down).
function server.init()
	server.time = 0
	server.done = false
	server.refiner = FindShape("probe_refiner", true)
	server.before = server.refiner ~= 0 and GetShapeVoxelCount(server.refiner) or 0
	server.seed = GetLocationTransform(FindLocation("probe_fire_seed", true)).pos
	SpawnFire(server.seed)
end

function server.tick(dt)
	server.time = server.time + dt
	if server.done or server.time < 4 then
		return
	end
	server.done = true
	local deckTop = 0.4
	local wide = Vec(6, 0, 3)
	local below = QueryAabbFireCount(VecAdd(Vec(-1.5, deckTop - 0.5, 0), VecScale(wide, -1)), VecAdd(Vec(-1.5, 4.4, 0), wide))
	local above = QueryAabbFireCount(VecAdd(Vec(-1.5, deckTop, 0), VecScale(wide, -1)), VecAdd(Vec(-1.5, 4.4, 0), wide))
	ProbeLog.result("islatents", "A152", below > 0 and below >= above,
		string.format("after 4 s: %d fires from 0.5 m below the deck top, %d from the deck top", below, above))
	local left = (server.refiner ~= 0 and IsHandleValid(server.refiner)) and GetShapeVoxelCount(server.refiner) or 0
	ProbeLog.result("islatents", "A151", below > 0 and server.before > 0 and left >= 0.95 * server.before,
		string.format("explosive stand-in %d of %d voxels after 4 s beside the fire", left, server.before))
end
