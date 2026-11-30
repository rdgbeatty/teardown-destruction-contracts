-- fire: no active fire in the marked inspection boxes.
--   zones   trigger tag on each non-overlapping inspection box

local taggedTriggers = Objectives.taggedTriggers

local function load(condition)
	local boxes = {}
	for _, trigger in ipairs(taggedTriggers(condition.zones)) do
		local lower, upper = GetTriggerBounds(trigger)
		boxes[#boxes + 1] = { lower = lower, upper = upper }
	end
	if #boxes == 0 then
		return nil, "Missing the fire inspection zone for " .. condition.name .. "."
	end
	return { boxes = boxes }
end

local function evaluate(condition, target)
	local fires = 0
	local burning
	for _, box in ipairs(target.boxes) do
		local count = QueryAabbFireCount(box.lower, box.upper)
		if count > 0 then
			fires = fires + count
			burning = burning or box
		end
	end
	local markers = {}
	if burning then
		markers[1] = { pos = VecLerp(burning.lower, burning.upper, 0.5), text = "Fire", pass = false }
	end
	return fires == 0, fires == 0 and "No fire" or (fires .. " burning"), markers
end

local function summary(condition)
	return "Put out all fires: " .. condition.name
end

Objectives.register("fire", { load = load, evaluate = evaluate, summary = summary })
