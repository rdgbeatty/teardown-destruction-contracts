-- A5 (false): screen scripts have no server/client tables; they use version 1
-- callbacks. These probes check what the dispatch terminal relies on instead:
-- A5a draw() runs in a screen script; A5b a screen sees level keys written by a
-- level script; A5c a level script sees keys written by the screen (player.lua
-- checks it).

#include "probelog.lua"

local reported = false

function draw()
	if not reported then
		reported = true
		ProbeLog.result("screen", "A5a", UiGetScreen() ~= 0,
			"draw() runs in a version 1 screen script (UiGetScreen " .. UiGetScreen() .. ")")
		ProbeLog.result("screen", "A5b", GetString("level.dcprobe.fromlevel") == "hello",
			"the screen reads a level key set by a level script ('" .. GetString("level.dcprobe.fromlevel") .. "')")
		SetString("level.dcprobe.fromscreen", "hi")
	end
	UiColor(0.1, 0.2, 0.2)
	UiRect(UiWidth(), UiHeight())
end
