#version 2

#include "script/include/player.lua"
#include "probelog.lua"

-- A4: on the server, player 0 means the host (script_defs.lua says so).
function server.init()
	SetString("level.dcprobe.fromlevel", "hello")
	server.screen = FindScreen("probe_screen", true)
	server.time = 0
	server.step = 0
end

function server.tick(dt)
	server.time = server.time + dt
	if server.step == 0 and server.time > 1 then
		server.step = 1
		local ids = {}
		for player in Players() do
			ids[#ids + 1] = tostring(player)
		end
		ProbeLog.line("player", "player ids " .. table.concat(ids, ","))
		ProbeLog.result("player", "A4a", GetPlayerHealth(0) > 0,
			"GetPlayerHealth(0) on the server reads the host (" .. GetPlayerHealth(0) .. ")")
		SetPlayerScreen(server.screen, 0)
	elseif server.step == 1 and server.time > 2 then
		server.step = 2
		local first = GetAllPlayers()[1]
		ProbeLog.result("player", "A4b", GetPlayerScreen(0) == server.screen,
			"SetPlayerScreen(screen, 0) focuses the host (GetPlayerScreen(0) " .. GetPlayerScreen(0)
			.. ", host id " .. tostring(first) .. " screen " .. GetPlayerScreen(first) .. ")")
		SetPlayerScreen(0, 0)
		ProbeLog.result("player", "A5c", GetString("level.dcprobe.fromscreen") == "hi",
			"a level script reads a key the screen script wrote ('" .. GetString("level.dcprobe.fromscreen") .. "')")
	end
end
