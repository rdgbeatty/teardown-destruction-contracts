-- lane: a continuous clearance gauge tiled with adjacent box triggers.
--   cells     trigger tag; cells are ordered by tag value (tag=1, tag=2 ...)
--   width, headroom   metres, for the briefing (the cells carry the geometry)
-- Each cell must pass the stock demolition filter, IsTriggerEmpty(cell, true).

local triggerCenter = Objectives.triggerCenter
local taggedTriggers = Objectives.taggedTriggers

local function load(condition)
	local cells = taggedTriggers(condition.cells)
	if #cells == 0 then
		return nil, "Missing the lane gauge for " .. condition.name .. "."
	end
	return { cells = cells }
end

local function evaluate(condition, target)
	local blocked = 0
	local firstBlocked
	for _, cell in ipairs(target.cells) do
		if not IsTriggerEmpty(cell, true) then
			blocked = blocked + 1
			firstBlocked = firstBlocked or cell
		end
	end
	local clear = blocked == 0
	local text = clear and "Open" or string.format("%d of %d sections blocked", blocked, #target.cells)
	local cell = firstBlocked or target.cells[math.ceil(#target.cells / 2)]
	local marker = { pos = triggerCenter(cell), text = clear and condition.name or (condition.name .. " blocked"), pass = clear }
	return clear, text, { marker }
end

local function summary(condition)
	return string.format("Open %s %.1f × %.1f m", condition.name, condition.width, condition.headroom)
end

Objectives.register("lane", { load = load, evaluate = evaluate, summary = summary })
