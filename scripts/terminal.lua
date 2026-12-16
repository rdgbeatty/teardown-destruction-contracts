-- Dispatch computer screen.
--
-- Screen scripts use the version 1 callbacks (init/tick/draw) and have no
-- server, client or shared tables (A5 is false), so this script writes the
-- player's choice to the level registry. career.lua reads it, checks that the
-- player is focused on this screen, and applies it.

#include "debuglog.lua"
#include "contracts.lua"
#include "mission-files.lua"
#include "objectives.lua"
#include "condition-files.lua"
#include "office-ui.lua"

local officeKey = Contracts.officeKey
local contracts = Contracts.catalog
local newestMail = OfficeUi.newestMail
local drawInbox = OfficeUi.drawInbox
local drawShop = OfficeUi.drawShop
local shopAction = OfficeUi.shopAction

local view = { page = 0, tab = "mail", shop = { page = 0 } }

DebugLog.line("terminal", "loaded")

local function drawTerminal()
	if IsMultiplayer() then
		drawInbox(newestMail(), false, "Operate the computer to read the dispatch.")
		return
	end
	local screen = UiGetScreen()
	local focused = screen ~= 0 and GetPlayerScreen() == screen
	if focused ~= view.focused then
		DebugLog.line("terminal", "draw, screen " .. screen .. ", focused " .. tostring(focused))
		if focused then
			view.selected = newestMail()
			view.page = 0
		end
		-- Focus lost or regained: drop any quote or wait, and start on the mail.
		view.tab = "mail"
		view.shop = { page = 0 }
		view.focused = focused
	end

	local action, argument
	if view.tab == "equipment" then
		action, argument = drawShop(view.shop, focused, nil)
		action, argument = shopAction(view.shop, action, argument)
	else
		action, argument = drawInbox(view.selected, focused, nil, view.page)
	end
	if action == "tab" then
		view.tab = argument
		view.shop = { page = 0 }
	elseif action == "buy" and focused then
		SetString(officeKey .. "request", "buy:" .. argument)
		DebugLog.line("terminal", "request buy:" .. argument)
	elseif action == "page" then
		view.page = argument
	elseif action and focused and contracts[argument] then
		if action == "read" then
			view.selected = argument
		end
		SetString(officeKey .. "request", action .. ":" .. argument)
		DebugLog.line("terminal", "request " .. action .. ":" .. argument)
	end
end

function draw()
	DebugLog.guard("terminal.draw", drawTerminal)
end
