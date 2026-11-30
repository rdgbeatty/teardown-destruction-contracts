-- Valuables: the stock collectibles of official maps (tag valuable=<id>,
-- value=<cash>), collected once per career.
--
-- Server state: server.valuables[body] = { key, value }.
-- Client state: client.valuables, client.highlight, client.valuableSound.
assert(CareerRecord, "valuables.lua: include record.lua first")
local readCareerRecord = CareerRecord.read
local writeCareerRecord = CareerRecord.write
local valuableRecordKey = CareerRecord.valuableKey

-- Hides valuables the career already collected and arms the rest.
local function load()
	server.valuables = {}
	local record = readCareerRecord()
	if not record then
		return
	end
	for _, body in ipairs(FindBodies("valuable", true)) do
		local id = GetTagValue(body, "valuable")
		local value = tonumber(GetTagValue(body, "value"))
		if id ~= "" and value and value > 0 and value % 1 == 0 then
			local key = valuableRecordKey(id)
			if record[key] == 1 then
				Delete(body)
			else
				server.valuables[body] = { key = key, value = value }
				SetTag(body, "interact", "loc@GRAB_VALUABLE")
			end
		end
	end
end

-- Drops valuables that were deleted or broken.
local function prune()
	for body in pairs(server.valuables) do
		if not IsHandleValid(body) then
			server.valuables[body] = nil
		elseif IsBodyBroken(body) then
			RemoveTag(body, "valuable")
			RemoveTag(body, "interact")
			server.valuables[body] = nil
		end
	end
end

-- Handles an interact press. Returns true if the body was a valuable.
local function take(player, body)
	local valuable = server.valuables[body]
	if not valuable then
		return false
	end
	local record = readCareerRecord()
	if not record then
		return true
	end
	if record[valuable.key] ~= 1 then
		record[valuable.key] = 1
		record.cash = (record.cash or 0) + valuable.value
		writeCareerRecord(record)
		ClientCall(0, "client.valuablePickup", GetDescription(body), valuable.value, player)
	end
	Delete(body)
	server.valuables[body] = nil
	return true
end

local function clientInit()
	client.valuableSound = LoadSound("valuable.ogg")
	client.valuables = FindBodies("valuable", true)
	client.highlight = {}
end

local function pickupNotice(description, value, player)
	local message = GetTranslatedStringByKey("UI_HUD_NOTE_PICKED_UP," .. description .. "," .. value)
	if not IsPlayerLocal(player) then
		message = GetPlayerName(player) .. " " .. message
	end
	SetString("hud.notification", message)
	PlaySound(client.valuableSound, GetCameraTransform().pos, 1, false)
end

-- Briefly highlights valuables as they come into view.
local function highlight(dt)
	for _, body in ipairs(client.valuables) do
		if IsHandleValid(body) and HasTag(body, "valuable") and IsBodyVisible(body, 6) then
			local alpha = (client.highlight[body] or 1) - dt * 2
			client.highlight[body] = alpha
			if alpha > 0 then
				DrawBodyHighlight(body, alpha)
			end
		else
			client.highlight[body] = nil
		end
	end
end

-- Public interface (module pattern: see contracts.lua).
Valuables = {
	load = load,
	prune = prune,
	take = take,
	clientInit = clientInit,
	pickupNotice = pickupNotice,
	highlight = highlight,
}
