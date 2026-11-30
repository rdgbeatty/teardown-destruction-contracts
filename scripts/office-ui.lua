-- Dispatch inbox drawing, shared by the HQ HUD and the terminal screen.
-- Requires contracts.lua and objectives.lua to be included first.
assert(Contracts and Objectives, "office-ui.lua: include contracts.lua and objectives.lua first")
local officeKey = Contracts.officeKey
local contracts = Contracts.catalog
local contractPlayable = Contracts.playable
local contractPoints = Contracts.points
local contractBudget = Contracts.budget
local conditionSummary = Objectives.summary

local inboxPageSize = 6

local function officeText(x, y, size, message, bold, muted)
	UiPush()
	UiTranslate(x, y)
	UiAlign("left top")
	UiFont(bold and "bold.ttf" or "regular.ttf", size)
	if muted then
		UiColor(0.67, 0.75, 0.74)
	else
		UiColor(0.94, 0.96, 0.92)
	end
	local _, height = UiText(message)
	UiPop()
	return height or size
end

local function officeButton(x, y, width, height, label, size, active)
	UiPush()
	UiTranslate(x, y)
	UiAlign("left top")
	UiFont("bold.ttf", size or 22)
	UiColor(0.94, 0.96, 0.92)
	if active then
		UiButtonImageBox("ui/common/box-outline-fill-6.png", 6, 6, 0.55, 0.42, 0.20, 1)
	else
		UiButtonImageBox("ui/common/box-outline-fill-6.png", 6, 6, 0.22, 0.39, 0.36, 1)
	end
	UiButtonHoverColor(1, 0.86, 0.60, 1)
	local clicked = UiTextButton(label, width, height)
	UiPop()
	return clicked
end

-- Server-published mail state, newest first.
local function inboxMail()
	local mail = {}
	local count = GetInt(officeKey .. "mail.count")
	for index = count, 1, -1 do
		local id = GetString(officeKey .. "mail." .. index)
		if contracts[id] then
			mail[#mail + 1] = id
		end
	end
	return mail
end

local function mailState(id)
	local prefix = officeKey .. "c." .. id .. "."
	return {
		read = GetBool(prefix .. "read"),
		best = GetInt(prefix .. "best"),
		latest = GetInt(prefix .. "latest"),
		gained = GetInt(prefix .. "gained"),
	}
end

local function newestMail()
	return GetString(officeKey .. "mail." .. GetInt(officeKey .. "mail.count"))
end

local function drawBriefing(id, read, briefingHint)
	local contract = contracts[id]
	local state = mailState(id)
	local action
	local x = 330
	local y = 112
	y = y + officeText(x, y, 30, contract.title, true) + 2
	y = y + officeText(x, y, 18, contract.sender .. "  •  " .. contract.subject, false, true) + 12
	UiPush()
	UiWordWrap(600)
	y = y + officeText(x, y, 20, contract.message) + 12
	if contract.awards then
		for _, award in ipairs(contract.awards) do
			local label = string.format("%s  +%d   %s", award.required and "Required" or "Bonus", award.points, award.name)
			y = y + officeText(x, y, 19, label, true) + 1
			for _, condition in ipairs(award.conditions) do
				y = y + officeText(x + 18, y, 18, conditionSummary(condition), false, true) + 1
			end
			y = y + 5
		end
		if contract.instructions then
			y = y + officeText(x, y + 2, 17, contract.instructions, false, true) + 4
		end
	else
		local required, bonus = contractPoints(contract)
		y = y + officeText(x, y, 19, string.format("Required +%d   Bonus +%d", required, bonus), true) + 6
		y = y + officeText(x, y, 18, "The crew is still surveying this site. The contract opens in a later update.", false, true)
	end
	UiPop()

	local budget = contractBudget(contract)
	if state.best > 0 then
		officeText(x, 462, 18, string.format("Last run %d / %d   •   Best %d / %d   •   +%d points",
			state.latest, budget, state.best, budget, state.gained), false, true)
	end
	if briefingHint then
		officeText(x, 495, 19, briefingHint, true, true)
	elseif contractPlayable(contract) and read
			and officeButton(x, 488, 237, 44, state.best > 0 and "Replay contract" or "Accept contract") then
		action = "launch"
	end
	return action
end

-- Returns an action ("read", "launch" or "page") and its argument.
local function drawInbox(selectedId, interactive, briefingHint, page)
	local action, argument
	local mail = inboxMail()
	page = math.max(0, math.min(page or 0, math.floor(math.max(#mail - 1, 0) / inboxPageSize)))
	UiPush()
	UiWindow(960, 540, true, false)
	if not interactive then
		UiDisableInput()
	end
	UiColor(0.085, 0.13, 0.14)
	UiRect(960, 540)
	UiColor(0.88, 0.65, 0.29)
	UiRect(960, 5)
	UiPush()
	UiTranslate(0, 100)
	UiColor(0.115, 0.18, 0.18)
	UiRect(302, 440)
	UiPop()

	officeText(26, 21, 17, "DEMOLITION CAREER", true, true)
	officeText(26, 42, 32, "Dispatch", true)
	officeText(348, 28, 23, "Score  " .. GetInt(officeKey .. "score"), true)
	officeText(530, 28, 23, "Cash  $" .. GetInt(officeKey .. "cash"), true)
	officeText(715, 28, 23, GetString(officeKey .. "rank"), true)
	local nextRank = GetInt(officeKey .. "nextRank")
	if nextRank > 0 then
		local nextTool = GetString(officeKey .. "nextTool")
		if nextTool ~= "" then
			officeText(348, 62, 17, nextTool, true, true)
			officeText(530, 62, 17, "unlocks at " .. nextRank .. " points", false, true)
		else
			officeText(348, 62, 17, "Next rank at " .. nextRank .. " points", false, true)
		end
	end

	local unread = 0
	local listed = {}
	for _, id in ipairs(mail) do
		listed[id] = true
		if not mailState(id).read then
			unread = unread + 1
		end
	end
	officeText(26, 116, 20, unread > 0 and ("Inbox  •  " .. unread .. " unread") or "Inbox", true)
	local first = page * inboxPageSize + 1
	for index = first, math.min(#mail, first + inboxPageSize - 1) do
		local id = mail[index]
		local contract = contracts[id]
		local y = 148 + (index - first) * 58
		local label = (mailState(id).read and "" or "• ") .. contract.subject
		if officeButton(18, y, 266, 36, label, 18, id == selectedId) then
			action, argument = "read", id
		end
		officeText(26, y + 38, 15, contract.sender, false, true)
	end
	if #mail > inboxPageSize then
		local pages = math.floor((#mail - 1) / inboxPageSize) + 1
		officeText(124, 504, 16, (page + 1) .. " / " .. pages, false, true)
		if page > 0 and officeButton(18, 498, 92, 30, "Newer", 16) then
			action, argument = "page", page - 1
		end
		if page + 1 < pages and officeButton(192, 498, 92, 30, "Older", 16) then
			action, argument = "page", page + 1
		end
	end

	local errorMessage = GetString(officeKey .. "error")
	if errorMessage ~= "" then
		UiPush()
		UiWordWrap(600)
		officeText(330, 150, 23, errorMessage, true)
		UiPop()
	elseif selectedId and listed[selectedId] then
		local launch = drawBriefing(selectedId, mailState(selectedId).read, briefingHint)
		if launch then
			action, argument = launch, selectedId
		end
	else
		officeText(330, 150, 23, "Select an email to read the contract.")
	end
	UiPop()
	return action, argument
end

-- Public interface (module pattern: see contracts.lua).
OfficeUi = {
	pageSize = inboxPageSize,
	text = officeText,
	button = officeButton,
	inboxMail = inboxMail,
	newestMail = newestMail,
	drawInbox = drawInbox,
}
