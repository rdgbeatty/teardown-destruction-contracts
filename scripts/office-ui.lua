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
		fee = GetInt(prefix .. "fee"),
		bonusCash = GetInt(prefix .. "bonuscash"),
		finds = GetInt(prefix .. "finds"),
		findsTotal = GetInt(prefix .. "findstotal"),
		clue = GetString(prefix .. "clue"),
	}
end

local function newestMail()
	return GetString(officeKey .. "mail." .. GetInt(officeKey .. "mail.count"))
end

-- What a contract still pays: the fee and bonus not yet credited.
local function cashLine(state)
	if state.fee > 0 and state.bonusCash > 0 then
		return string.format("Pays $%d on completion  •  Full bonus +$%d", state.fee, state.bonusCash)
	elseif state.fee > 0 then
		return string.format("Pays $%d on completion", state.fee)
	elseif state.bonusCash > 0 then
		return string.format("Fee paid  •  Full bonus still pays $%d", state.bonusCash)
	end
	return "Fee and bonus paid. Replays earn points only."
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
	y = y + 4 + officeText(x, y + 4, 18, cashLine(state), true, true)
	if state.findsTotal > 0 then
		local finds = string.format("Finds on this site: %d of %d still to collect", state.finds, state.findsTotal)
		if state.clue ~= "" then
			finds = finds .. "  •  " .. state.clue
		end
		officeText(x, y + 2, 17, finds, false, true)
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

-- The window, header and tabs shared by the inbox and the equipment shop.
-- Call inside UiPush/UiPop. Returns "tab" and the tab clicked, if any.
local function drawFrame(interactive, tab)
	local action, argument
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
	officeText(26, 42, 32, tab == "equipment" and "Equipment" or "Dispatch", true)
	if interactive then
		if officeButton(190, 22, 56, 28, "Mail", 15, tab ~= "equipment") then
			action, argument = "tab", "mail"
		end
		if officeButton(190, 56, 112, 28, "Equipment", 15, tab == "equipment") then
			action, argument = "tab", "equipment"
		end
	end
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
	local catchUp = GetString(officeKey .. "catchup")
	if catchUp ~= "" then
		officeText(715, 62, 17, catchUp, true, true)
	end
	return action, argument
end

-- Returns an action ("read", "launch", "page" or "tab") and its argument.
local function drawInbox(selectedId, interactive, briefingHint, page)
	local mail = inboxMail()
	page = math.max(0, math.min(page or 0, math.floor(math.max(#mail - 1, 0) / inboxPageSize)))
	UiPush()
	local action, argument = drawFrame(interactive, "mail")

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

-- Equipment shop rows published by the server (office.lua), in row order.
local function shopRow(index)
	local prefix = officeKey .. "shop." .. index .. "."
	return {
		row = index,
		tool = GetString(prefix .. "tool"),
		name = GetString(prefix .. "name"),
		state = GetString(prefix .. "state"),
		value = GetInt(prefix .. "value"),
		nextValue = GetInt(prefix .. "next"),
		price = GetInt(prefix .. "price"),
		rank = GetInt(prefix .. "rank"),
	}
end

-- The rows worth listing: every unlocked tool's upgrades, and the next tool's
-- as a preview. Later locked tools stay hidden.
local function shopRows()
	local rows = {}
	local count = GetInt(officeKey .. "shop.count")
	local nextLocked
	for index = 1, count do
		local row = shopRow(index)
		if row.state == "locked" and (not nextLocked or row.rank < nextLocked) then
			nextLocked = row.rank
		end
		rows[index] = row
	end
	local shown = {}
	for _, row in ipairs(rows) do
		if row.state ~= "locked" or row.rank == nextLocked then
			shown[#shown + 1] = row
		end
	end
	return shown
end

local stateText = {
	locked = "Unlocks at %d points",
	unavailable = "Not available yet: the crew has not tested this upgrade",
	maxed = "Fully upgraded",
	unaffordable = "Not enough cash",
	available = "Available",
}

local function shopRevision()
	return GetInt(officeKey .. "shop.rev")
end

-- view = { row, page, confirm (shop revision quoted), pending }. Returns an
-- action and its argument: "tab", "select" row, "quote" row, "cancel",
-- "buy" "<row>_<revision>", or "page".
local function drawShop(view, interactive, hint)
	local rows = shopRows()
	local page = math.max(0, math.min(view.page or 0, math.floor(math.max(#rows - 1, 0) / inboxPageSize)))
	UiPush()
	local action, argument = drawFrame(interactive, "equipment")
	officeText(26, 116, 20, "Upgrades", true)
	local selected
	local first = page * inboxPageSize + 1
	for index = first, math.min(#rows, first + inboxPageSize - 1) do
		local row = rows[index]
		local y = 148 + (index - first) * 58
		if row.row == view.row then
			selected = row
		end
		if officeButton(18, y, 266, 36, row.tool, 18, row.row == view.row) then
			action, argument = "select", row.row
		end
		officeText(26, y + 38, 15, row.name, false, true)
		officeText(200, y + 38, 15, row.state == "locked" and "locked" or ("$" .. row.price), false, true)
	end
	if #rows > inboxPageSize then
		local pages = math.floor((#rows - 1) / inboxPageSize) + 1
		officeText(124, 504, 16, (page + 1) .. " / " .. pages, false, true)
		if page > 0 and officeButton(18, 498, 92, 30, "Back", 16) then
			action, argument = "page", page - 1
		end
		if page + 1 < pages and officeButton(192, 498, 92, 30, "More", 16) then
			action, argument = "page", page + 1
		end
	end

	local errorMessage = GetString(officeKey .. "error")
	local x = 330
	if errorMessage ~= "" then
		UiPush()
		UiWordWrap(600)
		officeText(x, 150, 23, errorMessage, true)
		UiPop()
	elseif not selected then
		officeText(x, 150, 23, "Select an upgrade. Purchases are permanent and")
		officeText(x, 180, 23, "the whole crew starts every job with them.")
	else
		local cash = GetInt(officeKey .. "cash")
		local y = 112
		y = y + officeText(x, y, 30, selected.tool, true) + 2
		y = y + officeText(x, y, 20, selected.name, false, true) + 14
		if selected.state == "maxed" then
			y = y + officeText(x, y, 22, "Owned  " .. selected.value, true) + 8
		else
			y = y + officeText(x, y, 22, string.format("Owned  %d   →   Next  %d", selected.value, selected.nextValue), true) + 8
			y = y + officeText(x, y, 22, "Price  $" .. selected.price, true) + 8
		end
		local status = stateText[selected.state] or ""
		y = y + officeText(x, y, 19, status:format(selected.rank), false, true) + 8
		if selected.state == "available" then
			y = y + officeText(x, y, 19, "Cash after purchase  $" .. (cash - selected.price), false, true) + 8
		end
		if hint then
			officeText(x, 495, 19, hint, true, true)
		elseif view.pending then
			officeText(x, 495, 19, "Purchasing...", true, true)
		elseif selected.state == "available" and view.confirm then
			officeText(x, 452, 18, string.format("Spend $%d of $%d?", selected.price, cash), true)
			if officeButton(x, 488, 200, 44, "Confirm purchase") then
				action, argument = "buy", selected.row .. "_" .. view.confirm
			end
			if officeButton(x + 216, 488, 120, 44, "Cancel") then
				action, argument = "cancel", selected.row
			end
		elseif selected.state == "available" and officeButton(x, 488, 237, 44, "Buy upgrade") then
			action, argument = "quote", selected.row
		end
	end
	local message = GetString(officeKey .. "shop.status")
	if message ~= "" then
		officeText(x, 420, 18, message, true, true)
	end
	UiPop()
	return action, argument
end

-- Applies a drawShop action to an interactive view's own state. Returns the
-- action the caller must still handle: "tab", or "buy" to send to the server
-- (the view then waits for the server's answer, shop.seq). Others return nil.
-- Call once per frame. A wait ends with the answer, or after pendingFrames
-- frames (a request the server dropped, for example after focus loss).
local pendingFrames = 180
local function shopAction(view, action, argument)
	if view.pending then
		view.waited = view.waited + 1
		if GetInt(officeKey .. "shop.seq") ~= view.pending or view.waited > pendingFrames then
			view.pending = nil
		end
	end
	if view.pending then
		return nil
	end
	if action == "select" then
		view.row = argument
		view.confirm = nil
	elseif action == "quote" then
		view.confirm = shopRevision()
	elseif action == "cancel" then
		view.confirm = nil
	elseif action == "page" then
		view.page = argument
	elseif action == "buy" then
		view.confirm = nil
		view.pending = GetInt(officeKey .. "shop.seq")
		view.waited = 0
		return action, argument
	elseif action == "tab" then
		return action, argument
	end
	return nil
end

-- Public interface (module pattern: see contracts.lua).
OfficeUi = {
	pageSize = inboxPageSize,
	text = officeText,
	button = officeButton,
	inboxMail = inboxMail,
	newestMail = newestMail,
	drawInbox = drawInbox,
	drawShop = drawShop,
	shopAction = shopAction,
	shopRows = shopRows,
	shopRevision = shopRevision,
}
