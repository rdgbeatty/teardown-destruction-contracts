-- The fake engine's functions (loaded by tools/harness.py Engine). Models only
-- behaviour recorded in docs/ASSUMPTIONS.md; see the harness.py docstring for
-- how tests stub anything unverified.
local E = engine
local function vec(t) return { t[1], t[2], t[3] } end
function Vec(x, y, z) return { x or 0, y or 0, z or 0 } end
function VecAdd(a, b) return { a[1] + b[1], a[2] + b[2], a[3] + b[3] } end
function VecSub(a, b) return { a[1] - b[1], a[2] - b[2], a[3] - b[3] } end
function VecLength(a) return math.sqrt(a[1] ^ 2 + a[2] ^ 2 + a[3] ^ 2) end
function VecLerp(a, b, t) return { a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t } end
function Quat() return { 0, 0, 0, 1 } end
function Transform(p, r) return { pos = p or Vec(), rot = r or Quat() } end

function GetString(k) local v = E.reg[k] return v == nil and "" or tostring(v) end
function SetString(k, v) E.reg[k] = v end
function GetInt(k) return tonumber(E.reg[k]) or 0 end
function SetInt(k, v) E.reg[k] = v end
function GetBool(k) return E.reg[k] == true end
function SetBool(k, v) E.reg[k] = v end
function HasKey(k) return E.reg[k] ~= nil end
function GetStringParam(name, default) return E.params[name] or default end
function DebugPrint(m) E.log[#E.log + 1] = m end

function IsMultiplayer() return E.multiplayer end
function GetAllPlayers() return E.players end
function Players() local i = 0 return function() i = i + 1 return E.players[i] end end
function PlayersRemoved() local list = E.removed E.removed = {} local i = 0 return function() i = i + 1 return list[i] end end
function IsPlayerHost(p) return p == E.players[1] end
function IsPlayerLocal(p) return p == E.localPlayer end
function GetLocalPlayer() return E.localPlayer end
function GetPlayerName(p) return "Player" .. p end
function GetPlayerHealth(p) return E.health[p] or 1 end
function GetPlayerVehicle() return 0 end
function GetPlayerTransform(p) return Transform(E.playerPos[p] or Vec(0, 0, 0)) end
function GetPlayerScreen() return E.screen end
function SetPlayerScreen(s) E.screen = s end
function GetPlayerInteractBody(p) return E.aim[p or 0] or E.aim[E.players[1]] or 0 end
function InputPressed(name, p) return E.input[(p or 0) .. ":" .. name] == true end
-- Held keys are pressed again every tick (Engine.hold), so down == pressed here.
function InputDown(name, p) return E.input[(p or 0) .. ":" .. name] == true end
function GetTime() return E.time or 0 end
function RespawnPlayer(p) E.health[p] = 1 end
function RespawnPlayerAtTransform(t, p) E.health[p] = 1 end
function SetToolEnabled(tool, enabled, p) E.tools[(p or 0) .. ":" .. tool] = enabled end
function SetPlayerTool() end
function SetToolAmmo(tool, amount, p) E.ammo[(p or 0) .. ":" .. tool] = amount end
function GetToolAmmo(tool, p) return E.ammo[(p or 0) .. ":" .. tool] or 0 end
function StartLevel(id, file, layers) E.started = { id, file, layers } end

local function tagged(kind, tag)
	local found = {}
	for i, entity in ipairs(E.entities) do
		if (kind == nil or entity.kind == kind) and entity.tags[tag] ~= nil and not entity.deleted then
			found[#found + 1] = i
		end
	end
	return found
end
function FindTrigger(tag) return tagged("trigger", tag)[1] or 0 end
function FindTriggers(tag) return tagged("trigger", tag) end
function FindLocation(tag) return tagged("location", tag)[1] or 0 end
function FindLocations(tag) return tagged("location", tag) end
function FindBody(tag) return tagged("body", tag)[1] or 0 end
function FindBodies(tag) return tagged("body", tag) end
function FindShapes(tag) return tagged("voxbox", tag) end
function FindScreen(tag) return tagged("screen", tag)[1] or 0 end
function GetTagValue(h, tag) return E.entities[h].tags[tag] or "" end
function HasTag(h, tag) return E.entities[h] and E.entities[h].tags[tag] ~= nil end
function SetTag(h, tag, value) E.entities[h].tags[tag] = value or "" end
function RemoveTag(h, tag) E.entities[h].tags[tag] = nil end
function GetLocationTransform(h) return Transform(vec(E.entities[h].pos)) end
function GetBodyTransform(h) return Transform(vec(E.entities[h].pos)) end
function GetTriggerBounds(h) return vec(E.entities[h].lower), vec(E.entities[h].upper) end
function IsTriggerEmpty(h)
	local high = E.occupied[h]
	if high then return false, { 0, high, 0 } end
	return true, Vec()
end
function GetShapeVoxelCount(h) return E.voxels[h] or E.entities[h].voxels end
function GetShapeWorldTransform(h) return Transform(vec(E.entities[h].pos)) end
function IsHandleValid(h) return E.entities[h] ~= nil and not E.entities[h].deleted end
function IsBodyBroken() return false end
function Delete(h) E.entities[h].deleted = true end
function GetDescription() return "Item" end
function QueryAabbFireCount() return E.fires end
function ClientCall(p, name, ...) E.clientCalls[#E.clientCalls + 1] = name end
function ServerCall(name, ...) E.serverCalls[#E.serverCalls + 1] = { name, ... } end

local ui = { "UiPush", "UiPop", "UiTranslate", "UiAlign", "UiFont", "UiColor", "UiRect", "UiWindow",
	"UiDisableInput", "UiButtonImageBox", "UiButtonHoverColor", "UiWordWrap", "UiRoundedRect",
	"UiMakeInteractive", "UiScale", "UiRotate", "DrawBodyHighlight", "PlaySound", "SetPaused" }
for _, name in ipairs(ui) do _G[name] = function() end end
function UiText(text) E.texts[#E.texts + 1] = text return #text * 8, 20 end
function UiTextButton(label) E.texts[#E.texts + 1] = "[" .. label .. "]" return E.click == label end
function UiGetTextSize(text) return #text * 8, 20 end
function UiWidth() return 1920 end
function UiHeight() return 1080 end
function UiCenter() return 960 end
function UiMiddle() return 540 end
function UiGetScreen() return E.uiScreen or 0 end
function UiWorldToPixel() return 500, 500, 10 end
function PauseMenuButton(label) return E.click == label end
function LoadSound() return 1 end
function GetCameraTransform() return Transform() end
function GetTranslatedStringByKey(k) return k end
function IsBodyVisible() return true end
