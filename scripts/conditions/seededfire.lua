-- seededfire: the job starts a fire at each marked seed, once per run at
-- dispatch, and passes when its inspection boxes hold no active fire. Write one
-- condition per yard so the HUD shows which yard still has flame.
--   zones   trigger tag on each non-overlapping inspection box (as the fire kind)
--   seeds   location tag; each location starts one fire (SpawnFire) at load.
--           Every seed must lie inside one of this condition's boxes.
-- A fire can spread out of its box or die on its own; only the boxes count.
-- Engine behaviour this relies on: A110 and A111 in
-- docs/assumptions/kinds-fire-circuit.md (unverified).

local function inside(point, box)
	for axis = 1, 3 do
		if point[axis] < box.lower[axis] or point[axis] > box.upper[axis] then
			return false
		end
	end
	return true
end

local function load(condition)
	local target, message = Objectives.kind("fire").load(condition)
	if not target then
		return nil, message
	end
	local seeds = FindLocations(condition.seeds, true)
	if #seeds == 0 then
		return nil, "Missing the fire seeds for " .. condition.name .. "."
	end
	local points = {}
	for _, seed in ipairs(seeds) do
		local point = GetLocationTransform(seed).pos
		local covered = false
		for _, box in ipairs(target.boxes) do
			covered = covered or inside(point, box)
		end
		if not covered then
			return nil, "A fire seed for " .. condition.name .. " is outside its inspection zone."
		end
		points[#points + 1] = point
	end
	for _, point in ipairs(points) do
		SpawnFire(point)
	end
	target.seeded = #points
	return target
end

local function evaluate(condition, target)
	return Objectives.kind("fire").evaluate(condition, target)
end

local function summary(condition)
	return "Put out the fire: " .. condition.name
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.seededfire = {
	load = load,
	evaluate = evaluate,
	summary = summary,
}
