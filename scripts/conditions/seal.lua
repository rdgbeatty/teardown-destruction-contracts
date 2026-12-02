-- seal: visible, individually tagged protected pieces that must stay intact
-- and in place.
--   seals   shape tag on each seal
--   count   number of seals authored in the scene (checked at load)
--   keep    minimum number intact
-- A seal is intact while its shape is valid, keeps 95% of its voxels, and stays
-- within 0.25 m and 10 degrees of its starting pose.

local sealVoxelShare = 0.95
local sealMaxOffset = 0.25
local sealMaxAngle = 10

local function load(condition)
	local seals = {}
	for _, shape in ipairs(FindShapes(condition.seals, true)) do
		local voxels = GetShapeVoxelCount(shape)
		if voxels > 0 then
			seals[#seals + 1] = { shape = shape, voxels = voxels, transform = GetShapeWorldTransform(shape) }
		end
	end
	if #seals ~= condition.count or condition.keep > condition.count then
		return nil, string.format("Expected %d seals for %s but found %d.", condition.count, condition.name, #seals)
	end
	return { seals = seals }
end

local function sealIntact(seal)
	if not IsHandleValid(seal.shape) or GetShapeVoxelCount(seal.shape) < seal.voxels * sealVoxelShare then
		return false
	end
	local transform = GetShapeWorldTransform(seal.shape)
	return VecLength(VecSub(transform.pos, seal.transform.pos)) <= sealMaxOffset
		and Objectives.quatAngle(transform.rot, seal.transform.rot) <= sealMaxAngle
end

local function evaluate(condition, target)
	local intact = 0
	local markers = {}
	for _, seal in ipairs(target.seals) do
		local ok = sealIntact(seal)
		if ok then
			intact = intact + 1
		end
		markers[#markers + 1] = { pos = VecAdd(seal.transform.pos, Vec(0, 0.6, 0)),
			text = ok and "Seal" or "Seal lost", pass = ok }
	end
	return intact >= condition.keep, string.format("%d / %d intact", intact, #target.seals), markers
end

local function summary(condition)
	if condition.keep < condition.count then
		return string.format("Keep %d of %d %s", condition.keep, condition.count, condition.name)
	end
	if condition.count == 1 then
		return "Keep the " .. condition.name .. " intact"
	end
	return string.format("Keep all %d %s intact", condition.count, condition.name)
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.seal = {
	load = load,
	evaluate = evaluate,
	summary = summary,
	permanentLoss = true,
}
