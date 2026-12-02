-- Fake engine for tools/test_autorun.py.
local E = engine
function GetString(k) local v = E.reg[k] return v == nil and "" or tostring(v) end
function SetString(k, v) E.reg[k] = v end
function GetInt(k) return tonumber(E.reg[k]) or 0 end
function SetInt(k, v) E.reg[k] = v end
function GetBool(k) return E.reg[k] == true end
function SetBool(k, v) E.reg[k] = v end
function ClearKey(prefix)
	for k in pairs(E.reg) do
		if k == prefix or string.sub(k, 1, #prefix + 1) == prefix .. "." then E.reg[k] = nil end
	end
end
function DebugPrint() end
function Command(name, ...) E.commands[#E.commands + 1] = { name, ... } end
function StartLevel(id, path, layers) E.commands[#E.commands + 1] = { "startlevel", id, path, layers } end
function FindScreen(tag) return E.screens[tag] or 0 end
function FindBody(tag) return E.bodies[tag] or 0 end
function HasTag(h, tag) return E.tags[tag] == h end
function SetPlayerScreen(s) E.focus = s end
function GetPlayerScreen() return E.focus end
