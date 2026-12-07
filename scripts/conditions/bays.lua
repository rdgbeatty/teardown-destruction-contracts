-- bays: the crew chooses which of several marked bays to open. Job 3
-- (leeboatslot) uses it; any "open one of these, keep the others" job can.
--   bays      list of { name = "Red bay", short = "Red", lane = cell tag, frames = seal tag }
--             (the same list in every condition of a contract)
--   mode      "open": passes while at least one bay's lane gauge is clear
--             "spare": passes while the spare bay keeps every frame seal
--   frames    number of frame seals authored in each bay (checked at load)
--   width, headroom, length   metres, for the briefing (the cells carry the geometry)
--   rubble    optional: the lane kind's rubble allowance for every bay's gauge
--
-- The core ANDs the conditions of an award, so the OR between bays lives here.
-- Measurement is delegated to the lane and seal kinds at call time: each bay's
-- gauge is a lane (one trigger per cell, stock demolition filter) and each
-- bay's frames are seals (voxel share and pose).
--
-- Which bay is counted. A bay is open when every cell of its gauge is clear.
-- The spare bay is chosen among the bays that are not open, or among all bays
-- when every bay is open: it is the one with the most intact frames (first in
-- the list on a tie). So
--   one bay open      the other bay is the spare, its frames must all survive;
--   no bay open yet   the bonus shows every bay and stays achievable while any
--                     bay keeps all its frames;
--   both bays open    the brief allows it ("the adjacent bay can stand", not
--                     must), so opening a second bay does not by itself cost the
--                     bonus: the bay with the more damaged frames counts as the
--                     boat opening and the other as the spare.
-- Everything is measured fresh at each sample (no latching), so the result at
-- finish is the live state, as for every other kind.

local function laneCondition(condition, bay)
	return { name = bay.name, cells = bay.lane, width = condition.width, headroom = condition.headroom,
		rubble = condition.rubble }
end

local function sealCondition(condition, bay)
	return { name = bay.name .. " window frames", seals = bay.frames, count = condition.frames, keep = condition.frames }
end

-- Blocked cells of one bay, measured cell by cell through the lane kind so its
-- filter stays the single definition of "clear". Returns blocked, total and
-- the first blocked cell's marker position.
local function laneState(entry)
	local lane = ObjectiveKinds.lane
	local blocked = 0
	local firstBlocked
	for _, cell in ipairs(entry.lane.cells) do
		local clear, _, markers = lane.evaluate(entry.laneCondition, { cells = { cell } })
		if not clear then
			blocked = blocked + 1
			firstBlocked = firstBlocked or markers[1].pos
		end
	end
	return blocked, #entry.lane.cells, firstBlocked
end

-- Frame seals of one bay through the seal kind: intact count, total, markers.
local function frameState(entry)
	local _, _, markers = ObjectiveKinds.seal.evaluate(entry.sealCondition, entry.seals)
	local intact = 0
	for _, marker in ipairs(markers) do
		if marker.pass then
			intact = intact + 1
		end
	end
	return intact, #markers, markers
end

local function load(condition)
	if type(condition.bays) ~= "table" or #condition.bays < 2 then
		return nil, "List at least two bays for " .. condition.name .. "."
	end
	if condition.mode ~= "open" and condition.mode ~= "spare" then
		return nil, "Unknown bay mode for " .. condition.name .. "."
	end
	local entries = {}
	local baseline = {}
	for index, bay in ipairs(condition.bays) do
		local entry = { bay = bay, laneCondition = laneCondition(condition, bay), sealCondition = sealCondition(condition, bay) }
		local errorMessage
		entry.lane, errorMessage = ObjectiveKinds.lane.load(entry.laneCondition)
		if not entry.lane then
			return nil, errorMessage
		end
		entry.seals, errorMessage = ObjectiveKinds.seal.load(entry.sealCondition)
		if not entry.seals then
			return nil, errorMessage
		end
		local blocked, total = laneState(entry)
		if blocked == 0 then
			return nil, bay.name .. " is already open at the start of " .. condition.name .. "."
		end
		entries[index] = entry
		baseline[#baseline + 1] = string.format("%s %d/%d blocked", bay.short, blocked, total)
	end
	if DebugLog and condition.mode == "open" then
		DebugLog.line("bays", condition.name .. " baseline: " .. table.concat(baseline, ", "))
	end
	return { bays = entries }
end

-- Lane state of every bay, plus the list of open bays.
local function survey(target)
	local states = {}
	local open = {}
	for index, entry in ipairs(target.bays) do
		local blocked, total, firstBlocked = laneState(entry)
		states[index] = { entry = entry, blocked = blocked, total = total, firstBlocked = firstBlocked }
		if blocked == 0 then
			open[#open + 1] = states[index]
		end
	end
	return states, open
end

local function names(states)
	local list = {}
	for _, state in ipairs(states) do
		list[#list + 1] = state.entry.bay.short
	end
	return table.concat(list, " and ")
end

local function evaluateOpen(condition, target)
	local states, open = survey(target)
	local markers = {}
	if #open == 0 then
		local parts = {}
		for _, state in ipairs(states) do
			parts[#parts + 1] = string.format("%s %d/%d", state.entry.bay.short, state.blocked, state.total)
			markers[#markers + 1] = { pos = state.firstBlocked, text = state.entry.bay.name .. " blocked", pass = false }
		end
		return false, table.concat(parts, ", ") .. " blocked", markers
	end
	for _, state in ipairs(open) do
		local cells = state.entry.lane.cells
		markers[#markers + 1] = { pos = Objectives.triggerCenter(cells[math.ceil(#cells / 2)]),
			text = state.entry.bay.name .. " open", pass = true }
	end
	if #open == 1 then
		return true, open[1].entry.bay.name .. " open", markers
	end
	return true, names(open) .. " bays open", markers
end

local function evaluateSpare(condition, target)
	local states, open = survey(target)
	local candidates = {}
	for _, state in ipairs(states) do
		if state.blocked > 0 then
			candidates[#candidates + 1] = state
		end
	end
	if #candidates == 0 then
		candidates = states
	end
	local spare
	for _, state in ipairs(candidates) do
		state.intact, state.frames, state.frameMarkers = frameState(state.entry)
		if not spare or state.intact > spare.intact then
			spare = state
		end
	end
	-- Before the crew opens a bay every bay is a candidate: show them all.
	local shown = #open == 0 and candidates or { spare }
	local markers = {}
	local parts = {}
	for _, state in ipairs(shown) do
		local short = state.entry.bay.short
		parts[#parts + 1] = string.format("%s %d/%d", short, state.intact, state.frames)
		for _, marker in ipairs(state.frameMarkers) do
			markers[#markers + 1] = { pos = marker.pos, text = short .. (marker.pass and " frame" or " frame lost"), pass = marker.pass }
		end
	end
	return spare.intact == spare.frames, table.concat(parts, ", ") .. " intact", markers
end

local function evaluate(condition, target)
	if condition.mode == "open" then
		return evaluateOpen(condition, target)
	end
	return evaluateSpare(condition, target)
end

local function summary(condition)
	local list = {}
	for _, bay in ipairs(condition.bays or {}) do
		list[#list + 1] = bay.short
	end
	if condition.mode == "open" then
		return string.format("Open the %s bay %.1f × %.1f m with its %.0f m approach",
			table.concat(list, " or "), condition.width, condition.headroom, condition.length)
	end
	return string.format("Keep all %d window frames of the bay you leave standing", condition.frames)
end

ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.bays = {
	load = load,
	evaluate = evaluate,
	summary = summary,
}
