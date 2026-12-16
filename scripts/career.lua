#version 2

-- Career controller: the composition root. One instance runs in the HQ scene
-- (no scene param) and in every job scene (param scene=<contract id>). It only
-- wires engine callbacks to the modules below; behaviour lives in the modules.
--
-- Include order matters: a module asserts the modules it imports. Each file
-- exports one global table (module pattern: see contracts.lua).

#include "game.lua"
#include "script/include/player.lua"
#include "debuglog.lua"
#include "contracts.lua"
#include "mission-files.lua"
#include "record.lua"
#include "economy.lua"
#include "finds.lua"
#include "objectives.lua"
#include "condition-files.lua"
#include "office-ui.lua"
#include "transition.lua"
#include "supplies.lua"
#include "crew.lua"
#include "valuables.lua"
#include "office.lua"
#include "job.lua"
#include "hud.lua"

local officeSceneId = Contracts.officeSceneId
local readCareerRecord = CareerRecord.read

local contractId = GetStringParam("scene", "")
local contract = Contracts.catalog[contractId]
DebugLog.line("career", "loaded, scene " .. (contractId ~= "" and contractId or "hq"))

------------------------------------------------------------------------------
-- Server
------------------------------------------------------------------------------

function server.init()
	SetBool("level.disablequicksave", true, true)
	if not IsMultiplayer() then
		SetString("game.quicksavename", contract and contract.sceneId or officeSceneId)
	end
	server.transitioning = false
	Crew.init()
	local record, recordError = readCareerRecord()
	recordError = recordError or Economy.check(record)
	Supplies.prepareKit(not recordError and record or nil, contract)
	if contract then
		Job.init(contractId, contract, recordError)
	else
		Office.init()
	end
end

function server.handleCommand(command)
	if command == "quickload" and not IsMultiplayer() then
		if contract then
			Valuables.load()
		else
			Office.publish()
		end
	end
end

function server.tick(dt)
	if Transition.pending() then
		return
	end
	Crew.maintain(dt, not contract and Office.forget or nil)
	if contract then
		Job.tick(dt)
	else
		Office.tick()
	end
end

-- The solo pause-menu inbox (HQ only).
function server.officeAction(action, id)
	if not contract then
		Office.pauseInboxAction(action, id)
	end
end

function server.abortJob()
	if contract and not IsMultiplayer() then
		Job.abort()
	end
end

------------------------------------------------------------------------------
-- Client
------------------------------------------------------------------------------

function client.init()
	Office.clientInit()
	if contract then
		Valuables.clientInit()
	end
end

function client.valuablePickup(description, value, player)
	Valuables.pickupNotice(description, value, player)
end

function client.tick(dt)
	if not contract then
		Office.clientTick()
		return
	end
	if not IsMultiplayer() and not shared.result
			and PauseMenuButton("Abandon job and return to HQ", "main_top") then
		ServerCall("server.abortJob")
	end
	Valuables.highlight(dt)
end

function client.draw()
	if GetPlayerScreen() ~= 0 or GetBool("game.map.enabled") then
		return
	end
	local player = GetLocalPlayer()
	if contract then
		Hud.draw(contract)
	else
		Office.draw(player)
	end
	local respawnIn = shared.respawnIn and shared.respawnIn[player]
	if respawnIn then
		Hud.drawRespawn(respawnIn)
	end
end

-- Record the exact text of any error raised by an engine callback.
DebugLog.wrap("career.server", server)
DebugLog.wrap("career.client", client)
