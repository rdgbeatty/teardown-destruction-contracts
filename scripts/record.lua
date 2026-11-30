-- Career record persistence. Requires contracts.lua to be included first.
assert(Contracts, "record.lua: include contracts.lua first")
local contractOrder = Contracts.order
local contractIndex = Contracts.index
local previousContract = Contracts.previous

local careerRecordKey = "savegame.mod.demolitioncareer.record"
local recordVersion = "1"

local function readCareerRecord()
	local raw = GetString(careerRecordKey)
	if raw == "" then
		return {}
	end

	local version, entries = raw:match("^(%d+)(.*)$")
	if version ~= recordVersion then
		return nil, "This career record uses an unsupported version."
	end

	local record = {}
	local rest = entries:gsub(";([a-z0-9_.]+)=(%d+)", function(key, value)
		record[key] = tonumber(value)
		return ""
	end)
	if rest ~= "" then
		return nil, "The career record could not be read."
	end
	return record
end

local function writeCareerRecord(record)
	local entries = {}
	for key, value in pairs(record) do
		entries[#entries + 1] = key .. "=" .. value
	end
	table.sort(entries)
	table.insert(entries, 1, recordVersion)
	SetString(careerRecordKey, table.concat(entries, ";"))
end

local function careerScore(record)
	local score = 0
	for _, id in ipairs(contractOrder) do
		score = score + (record["best." .. id] or 0)
	end
	return score
end

-- A completed contract always has a positive best because it has required points.
local function contractUnlocked(record, id)
	local previous = previousContract(id)
	return contractIndex(id) ~= nil and (previous == nil or (record["best." .. previous] or 0) > 0)
end

local function valuableRecordKey(valuableId)
	local encodedId = valuableId:gsub(".", function(character)
		return string.format("%02x", string.byte(character))
	end)
	return "valuable." .. encodedId
end

-- Public interface (see contracts.lua for why this is a global table).
CareerRecord = {
	read = readCareerRecord,
	write = writeCareerRecord,
	score = careerScore,
	unlocked = contractUnlocked,
	valuableKey = valuableRecordKey,
}
