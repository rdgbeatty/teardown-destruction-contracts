-- Headquarters: the dispatch inbox and the equipment shop. The server publishes the career's mail to
-- level.democareer.office.* and applies read/launch actions from three views:
-- the solo terminal screen (through the registry, terminal.lua), the solo
-- pause-menu inbox (ServerCall), and the co-op inbox, which the server drives
-- from each player's input.
--
-- Purchases (docs/ECONOMY.md) are one more action, "buy" with "<row>_<shop
-- revision>", validated by Economy.purchase against the latest record and
-- applied in one write. The host buys; guests browse.
--
-- Server state: server.screen, server.computer, server.computerPosition.
-- Shared: shared.inboxViewers[player] = selected contract ID (co-op),
-- shared.shopViewers[player] = { row, quote } while on the Equipment tab (co-op).
-- Client state: client.inbox, client.selected, client.page, client.tab,
-- client.shop (solo pause inbox).
assert(Contracts and CareerRecord and Economy and Finds and OfficeUi and Transition and Crew and DebugLog,
	"office.lua: include contracts, record, economy, finds, office-ui, transition, crew and debuglog first")
local officeKey = Contracts.officeKey
local contractOrder = Contracts.order
local contracts = Contracts.catalog
local contractPlayable = Contracts.playable
local readCareerRecord = CareerRecord.read
local writeCareerRecord = CareerRecord.write
local careerScore = CareerRecord.score
local contractUnlocked = CareerRecord.unlocked
local inboxPageSize = OfficeUi.pageSize
local officeText = OfficeUi.text
local officeButton = OfficeUi.button
local inboxMail = OfficeUi.inboxMail
local newestMail = OfficeUi.newestMail
local drawInbox = OfficeUi.drawInbox
local drawShop = OfficeUi.drawShop
local shopRows = OfficeUi.shopRows
local shopRevision = OfficeUi.shopRevision
local canInteract = Crew.canInteract

------------------------------------------------------------------------------
-- Server
------------------------------------------------------------------------------

local function readChecked()
	local record, errorMessage = readCareerRecord()
	errorMessage = errorMessage or Economy.check(record)
	if errorMessage then
		return nil, errorMessage
	end
	return record
end

local function publishShop(record)
	local offers = Economy.offers(record)
	for index, offer in ipairs(offers) do
		local prefix = officeKey .. "shop." .. index .. "."
		SetString(prefix .. "tool", offer.toolName, true)
		SetString(prefix .. "name", offer.name, true)
		SetString(prefix .. "state", offer.state, true)
		SetInt(prefix .. "value", offer.value, true)
		SetInt(prefix .. "next", offer.nextValue or offer.value, true)
		SetInt(prefix .. "price", offer.price, true)
		SetInt(prefix .. "rank", offer.rankScore, true)
	end
	SetInt(officeKey .. "shop.count", #offers, true)
	SetInt(officeKey .. "shop.rev", record.shoprev or 0, true)
end

local function publish()
	local record, errorMessage = readChecked()
	SetString(officeKey .. "error", errorMessage or "", true)
	if not record then
		return
	end
	publishShop(record)

	local score = careerScore(record)
	local rank = gRanks[1]
	local nextRank
	for _, candidate in ipairs(gRanks) do
		if candidate.score > score then
			nextRank = candidate
			break
		end
		rank = candidate
	end
	SetInt(officeKey .. "score", score, true)
	SetInt(officeKey .. "cash", record.cash or 0, true)
	SetString(officeKey .. "rank", rank.name, true)
	SetInt(officeKey .. "nextRank", nextRank and nextRank.score or 0, true)
	SetString(officeKey .. "nextTool", nextRank and nextRank.tool and gTools[nextRank.tool].name or "", true)

	-- Unlocking is sequential, so the unlocked mail is always a prefix of the order.
	local count = 0
	for index, id in ipairs(contractOrder) do
		if not contractUnlocked(record, id) then
			break
		end
		count = index
		local prefix = officeKey .. "c." .. id .. "."
		SetString(officeKey .. "mail." .. index, id, true)
		SetBool(prefix .. "read", record["mail." .. id] == 1, true)
		SetInt(prefix .. "best", record["best." .. id] or 0, true)
		SetInt(prefix .. "latest", record["latest." .. id] or 0, true)
		SetInt(prefix .. "gained", record["gained." .. id] or 0, true)
		local fee, bonus = Economy.outstanding(record, id)
		SetInt(prefix .. "fee", fee, true)
		SetInt(prefix .. "bonuscash", bonus, true)
		local left, total, clue = Finds.remaining(record, id)
		SetInt(prefix .. "finds", left, true)
		SetInt(prefix .. "findstotal", total, true)
		SetString(prefix .. "clue", clue or "", true)
	end
	SetInt(officeKey .. "mail.count", count, true)
end

-- The answer to a purchase attempt, shown on every view. shop.seq changes on
-- every answer, so a view waiting on its request knows it was handled.
local function answerPurchase(message)
	SetString(officeKey .. "shop.status", message, true)
	SetInt(officeKey .. "shop.seq", GetInt(officeKey .. "shop.seq") + 1, true)
end

-- Buys one step of a shop row quoted at a shop revision: "<row>_<revision>".
local function applyPurchase(quote)
	local row, revision = tostring(quote):match("^(%d+)_(%d+)$")
	if Transition.pending() then
		return
	end
	if not row or #row > 3 or #revision > 6 then
		answerPurchase("That purchase request could not be read.")
		return
	end
	local record, errorMessage = readChecked()
	if not record then
		answerPurchase(errorMessage)
		publish()
		return
	end
	local offer, refusal = Economy.purchase(record, tonumber(row), tonumber(revision))
	if not offer then
		answerPurchase(refusal)
		DebugLog.line("career", "purchase refused " .. quote .. ": " .. refusal)
		publish()
		return
	end
	writeCareerRecord(record)
	answerPurchase(string.format("Bought for $%d. Cash left $%d.", offer.price, record.cash))
	DebugLog.line("career", string.format("purchase %s.%s step %d for %d", offer.tool, offer.property,
		offer.steps + 1, offer.price))
	publish()
end

-- Validates and applies a "read" or "launch" action on an unlocked contract,
-- or a "buy" action.
local function applyAction(action, id)
	if action == "buy" then
		applyPurchase(id)
		return
	end
	local job = type(id) == "string" and contracts[id]
	if Transition.pending() or not job then
		return
	end
	local record = readChecked()
	if not record then
		publish()
		return
	end
	if not contractUnlocked(record, id) then
		return
	end

	local mailKey = "mail." .. id
	if action == "read" and record[mailKey] ~= 1 then
		record[mailKey] = 1
		writeCareerRecord(record)
		publish()
	elseif action == "launch" and record[mailKey] == 1 and contractPlayable(job) then
		Transition.go(job.sceneId, job.file)
	end
end

local function unlockedMail()
	local mail = {}
	for index = 1, GetInt(officeKey .. "mail.count") do
		mail[index] = GetString(officeKey .. "mail." .. index)
	end
	return mail
end

-- Each viewer browses their own selection with the menu keys. The server reads
-- the input, so a guest can browse but only the host's view marks mail read,
-- launches or buys. Up and down choose; left and right switch between Mail and
-- Equipment.
local function stepInboxSelection(player)
	local step = 0
	if InputPressed("menu_up", player) then
		step = 1
	elseif InputPressed("menu_down", player) then
		step = -1
	end
	if step == 0 then
		return
	end
	local mail = unlockedMail()
	local current = #mail
	for index, id in ipairs(mail) do
		if id == shared.inboxViewers[player] then
			current = index
		end
	end
	local selected = mail[math.max(1, math.min(#mail, current + step))]
	if selected and selected ~= shared.inboxViewers[player] then
		shared.inboxViewers[player] = selected
		if IsPlayerHost(player) then
			applyAction("read", selected)
		end
	end
end

-- Up and down move through the listed upgrades; moving drops any quote.
local function stepShopSelection(player)
	local step = 0
	if InputPressed("menu_up", player) then
		step = -1
	elseif InputPressed("menu_down", player) then
		step = 1
	end
	if step == 0 then
		return
	end
	local rows = shopRows()
	local viewer = shared.shopViewers[player]
	local current = 0
	for index, row in ipairs(rows) do
		if row.row == viewer.row then
			current = index
		end
	end
	local selected = rows[math.max(1, math.min(#rows, current + step))]
	if selected then
		shared.shopViewers[player] = { row = selected.row }
	end
end

-- Interact on the computer while on the Equipment tab: the host's first press
-- quotes the selected row at the current shop revision, the second buys it.
-- A guest's press does nothing.
local function useShop(player)
	local viewer = shared.shopViewers[player]
	if not IsPlayerHost(player) or not viewer.row then
		return
	end
	if viewer.quote then
		local quote = viewer.quote
		shared.shopViewers[player] = { row = viewer.row }
		applyAction("buy", viewer.row .. "_" .. quote)
	elseif GetString(officeKey .. "shop." .. viewer.row .. ".state") == "available" then
		shared.shopViewers[player] = { row = viewer.row, quote = shopRevision() }
	end
end

local function updateCoopInbox()
	if server.computer == 0 then
		return
	end
	for player in Players() do
		local canBrowse = canInteract(player)
			and VecLength(VecSub(GetPlayerTransform(player).pos, server.computerPosition)) <= 4
		if not canBrowse then
			shared.inboxViewers[player] = nil
			shared.shopViewers[player] = nil
		elseif shared.inboxViewers[player] then
			if InputPressed("menu_right", player) and not shared.shopViewers[player] then
				local first = shopRows()[1]
				shared.shopViewers[player] = { row = first and first.row }
			elseif InputPressed("menu_left", player) and shared.shopViewers[player] then
				shared.shopViewers[player] = nil
			elseif shared.shopViewers[player] then
				stepShopSelection(player)
			else
				stepInboxSelection(player)
			end
		end
		if canBrowse and InputPressed("interact", player) and GetPlayerInteractBody(player) == server.computer then
			local selected = shared.inboxViewers[player]
			if shared.shopViewers[player] then
				useShop(player)
			elseif IsPlayerHost(player) then
				if selected then
					applyAction("launch", selected)
				else
					applyAction("read", GetString(officeKey .. "mail." .. GetInt(officeKey .. "mail.count")))
				end
			end
			if not selected then
				shared.inboxViewers[player] = GetString(officeKey .. "mail." .. GetInt(officeKey .. "mail.count"))
			end
		end
	end
end

local function updateSoloInbox()
	local focused = server.screen ~= 0 and GetPlayerScreen() == server.screen
	local request = GetString(officeKey .. "request")
	if request ~= "" then
		SetString(officeKey .. "request", "")
		local action, id = request:match("^(%a+):([a-z0-9_]+)$")
		if focused and action then
			applyAction(action, id)
		end
	end
	if focused or server.computer == 0 or server.screen == 0 then
		return
	end
	if not HasTag(server.computer, "interact") then
		SetTag(server.computer, "interact", "loc@OPERATE")
	end
	if canInteract(0) and GetPlayerScreen() == 0 and GetPlayerInteractBody() == server.computer
			and InputPressed("interact") then
		SetPlayerScreen(server.screen)
		RemoveTag(server.computer, "interact")
		DebugLog.line("career", "computer operated, terminal focused")
	end
end

-- HQ entry: credit anything the career has earned but not been paid (an old
-- save, or a crash between handoff and return). Writes only if it changed.
local function catchUp()
	SetString(officeKey .. "catchup", "", true)
	local record = readChecked()
	if not record then
		return
	end
	local receipt = Economy.settle(record, nil)
	if receipt.total > 0 then
		writeCareerRecord(record)
		SetString(officeKey .. "catchup", "Back pay credited  $" .. receipt.total, true)
		DebugLog.line("career", "hq catch-up credited " .. receipt.total)
	end
end

local function init()
	shared.inboxViewers = {}
	shared.shopViewers = {}
	SetString(officeKey .. "shop.status", "", true)
	catchUp()
	server.screen = FindScreen("career_terminal", true)
	server.computer = FindBody("dc_computer", true)
	if server.computer ~= 0 then
		server.computerPosition = GetBodyTransform(server.computer).pos
		SetTag(server.computer, "interact", IsMultiplayer() and "Read dispatch inbox" or "loc@OPERATE")
	end
	SetString(officeKey .. "request", "")
	publish()
	DebugLog.line("career", string.format("hq init, computer %d, screen %d, mail %d, error '%s'",
		server.computer, server.screen, GetInt(officeKey .. "mail.count"), GetString(officeKey .. "error")))
end

local function tick()
	if IsMultiplayer() then
		updateCoopInbox()
	else
		updateSoloInbox()
	end
end

-- The pause-menu inbox (solo, nothing focused) uses the same validation.
local function pauseInboxAction(action, id)
	if not IsMultiplayer() and GetPlayerScreen() == 0 then
		applyAction(action, id)
	end
end

local function forget(player)
	shared.inboxViewers[player] = nil
	shared.shopViewers[player] = nil
end

------------------------------------------------------------------------------
-- Client
------------------------------------------------------------------------------

local function clientInit()
	client.page = 0
	client.tab = "mail"
	client.shop = { page = 0 }
end

local function clientTick()
	if not IsMultiplayer() and PauseMenuButton("Open contract inbox", "main_top") then
		client.inbox = true
		client.selected = newestMail()
		client.page = 0
		client.tab = "mail"
		client.shop = { page = 0 }
		SetPaused(false)
	end
end

local function drawCoopShop(player, viewer)
	local hint
	if not IsPlayerHost(player) then
		hint = "Up and down browse. The host buys equipment. Left for mail."
	elseif viewer.quote then
		hint = "Interact again to confirm. Up or down cancels."
	else
		hint = "Up and down choose. Interact to buy. Left for mail."
	end
	local rows = shopRows()
	local page = 0
	for index, row in ipairs(rows) do
		if row.row == viewer.row then
			page = math.floor((index - 1) / inboxPageSize)
		end
	end
	UiPush()
	UiTranslate(27, 28)
	UiScale(math.min((UiWidth() * 0.48 - 27) / 960, UiHeight() * 0.7 / 540, 0.9))
	drawShop({ row = viewer.row, page = page }, false, hint)
	UiPop()
end

local function drawCoopInbox(player)
	local viewer = shared.shopViewers and shared.shopViewers[player]
	if viewer then
		drawCoopShop(player, viewer)
		return
	end
	local selected = shared.inboxViewers[player]
	local page = 0
	local mail = inboxMail()
	for index, id in ipairs(mail) do
		if id == selected then
			page = math.floor((index - 1) / inboxPageSize)
		end
	end
	local hint = IsPlayerHost(player) and "Up and down choose. Interact to launch. Right for equipment."
		or "Up and down choose. The host launches. Right for equipment."
	UiPush()
	UiTranslate(27, 28)
	UiScale(math.min((UiWidth() * 0.48 - 27) / 960, UiHeight() * 0.7 / 540, 0.9))
	drawInbox(selected, false, hint, page)
	UiPop()
end

local function drawPauseInbox()
	UiMakeInteractive()
	UiPush()
	UiColor(0, 0, 0, 0.67)
	UiRect(UiWidth(), UiHeight())
	UiTranslate(UiCenter(), UiMiddle())
	UiScale(math.min(UiWidth() / 1000, UiHeight() / 620, 1.2))
	UiTranslate(-480, -292)
	local action, argument
	if client.tab == "equipment" then
		action, argument = drawShop(client.shop, true, nil)
		action = OfficeUi.shopAction(client.shop, action, argument)
	else
		action, argument = drawInbox(client.selected, true, nil, client.page)
	end
	if action == "tab" then
		client.tab = argument
		client.shop = { page = 0 }
	elseif action == "page" then
		client.page = argument
	elseif action then
		if action == "read" then
			client.selected = argument
		end
		ServerCall("server.officeAction", action, argument)
	end
	if officeButton(796, 550, 164, 39, "Close inbox") then
		client.inbox = false
	end
	UiPop()
end

local function draw(player)
	if IsMultiplayer() then
		if shared.inboxViewers and shared.inboxViewers[player] then
			drawCoopInbox(player)
		else
			officeText(27, 28, 23, "Operate the dispatch computer to read the briefing.", true)
		end
	elseif client.inbox then
		drawPauseInbox()
	else
		officeText(27, 28, 23, "Operate the dispatch computer to view contracts.", true)
	end
end

-- Public interface (module pattern: see contracts.lua).
Office = {
	init = init,
	tick = tick,
	publish = publish,
	pauseInboxAction = pauseInboxAction,
	forget = forget,
	clientInit = clientInit,
	clientTick = clientTick,
	draw = draw,
}
