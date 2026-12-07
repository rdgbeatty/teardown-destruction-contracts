-- The fake engine's functions (loaded by tools/harness.py Engine). Models only
-- behaviour recorded in docs/ASSUMPTIONS.md; see the harness.py docstring for
-- how tests stub anything unverified.
local E = engine
local function vec(t) return { t[1], t[2], t[3] } end
function Vec(x, y, z) return { x or 0, y or 0, z or 0 } end
function VecAdd(a, b) return { a[1] + b[1], a[2] + b[2], a[3] + b[3] } end
function VecSub(a, b) return { a[1] - b[1], a[2] - b[2], a[3] - b[3] } end
function VecScale(a, s) return { a[1] * s, a[2] * s, a[3] * s } end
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
-- Occupancy per trigger: E.occupied[h] is the top of material both tests see
-- (structure, heavy pieces); E.loose[h] the top of light loose pieces and
-- standing light props, which only the plain test sees (A18, A70, A85, A86).
-- E.piles = { { lower, upper } } are light loose boxes placed in the world:
-- the plain test sees the part inside a trigger, and rays hit them.
-- Players are never seen (A44, A80). Vehicles are E.vehicles boxes, seen by
-- the plain test only (A43, A87). The highest point is reported over the
-- trigger's centre, or a pile's centre when a pile is highest.
local function boxTop(h)
	local top = E.occupied[h]
	local loose = E.loose[h]
	if loose and (not top or loose > top) then top = loose end
	return top
end
local function boxesOverlap(aLower, aUpper, bLower, bUpper)
	return aLower[1] <= bUpper[1] and aUpper[1] >= bLower[1] and aLower[2] <= bUpper[2]
		and aUpper[2] >= bLower[2] and aLower[3] <= bUpper[3] and aUpper[3] >= bLower[3]
end
function IsTriggerEmpty(h, filter)
	local e = E.entities[h]
	local x, z = (e.lower[1] + e.upper[1]) / 2, (e.lower[3] + e.upper[3]) / 2
	local top = filter and E.occupied[h] or (not filter and boxTop(h)) or nil
	if not filter then
		for _, box in ipairs(E.piles) do
			if boxesOverlap(e.lower, e.upper, box.lower, box.upper) and box.upper[2] > e.lower[2] then
				local y = math.min(box.upper[2], e.upper[2])
				if not top or y > top then
					top = y
					x = math.max(e.lower[1], math.min(e.upper[1], (box.lower[1] + box.upper[1]) / 2))
					z = math.max(e.lower[3], math.min(e.upper[3], (box.lower[3] + box.upper[3]) / 2))
				end
			end
		end
		for _, v in ipairs(E.vehicles) do
			if boxesOverlap(e.lower, e.upper, v.lower, v.upper) then
				local y = math.min(v.upper[2], e.upper[2])
				if not top or y > top then top = y end
			end
		end
	end
	if top then
		return false, { x, top, z }
	end
	return true, Vec()
end
-- A turned trigger (layer_parser axes and size) is tested as a turned box (A75).
function IsPointInTrigger(h, p)
	local e = E.entities[h]
	if e.axes then
		local d = VecSub(p, e.pos)
		local l = {}
		for i = 1, 3 do l[i] = e.axes[1][i] * d[1] + e.axes[2][i] * d[2] + e.axes[3][i] * d[3] end
		local eps = 1e-6
		return math.abs(l[1]) <= e.size[1] / 2 + eps and l[2] >= -eps and l[2] <= e.size[2] + eps
			and math.abs(l[3]) <= e.size[3] / 2 + eps
	end
	return p[1] >= e.lower[1] and p[1] <= e.upper[1] and p[2] >= e.lower[2] and p[2] <= e.upper[2]
		and p[3] >= e.lower[3] and p[3] <= e.upper[3]
end
-- The trigger's pos (bottom centre) and rotation; yaw logged in A77.
function GetTriggerTransform(h)
	local e = E.entities[h]
	return Transform(vec(e.pos), e.rot and { e.rot[1], e.rot[2], e.rot[3], e.rot[4] } or Quat())
end
-- Vehicles: E.vehicles = { { vehicle, body, lower, upper } }, one body each.
function QueryAabbBodies(lower, upper)
	local found = {}
	for _, v in ipairs(E.vehicles) do
		if v.lower[1] <= upper[1] and v.upper[1] >= lower[1] and v.lower[2] <= upper[2] and v.upper[2] >= lower[2]
				and v.lower[3] <= upper[3] and v.upper[3] >= lower[3] then
			found[#found + 1] = v.body
		end
	end
	return found
end
local function vehicleOfBody(body)
	for _, v in ipairs(E.vehicles) do
		if v.body == body then return v end
	end
end
function GetBodyVehicle(body) local v = vehicleOfBody(body) return v and v.vehicle or 0 end
function GetBodyBounds(body) local v = vehicleOfBody(body) return vec(v.lower), vec(v.upper) end
-- QueryRejectVehicle applies to the next query only (A87). Rejecting more than
-- one vehicle per query is A88 (unverified); no test relies on it.
function QueryRejectVehicle(vehicle) E.rejected[vehicle] = true end
-- A downward ray (the only direction the mod casts) through E.piles, the
-- vehicle boxes, and each occupied trigger filled from its bottom to its top.
function QueryRaycast(origin, direction, maxDist)
	local rejected = E.rejected
	E.rejected = {}
	local x, z, best = origin[1], origin[3], nil
	local function consider(lower, upper)
		if x >= lower[1] and x <= upper[1] and z >= lower[3] and z <= upper[3] then
			local y = math.min(upper[2], origin[2])
			if y >= lower[2] and y >= origin[2] - maxDist and (not best or y > best) then best = y end
		end
	end
	for _, pile in ipairs(E.piles) do consider(pile.lower, pile.upper) end
	for h, e in ipairs(E.entities) do
		if e.kind == "trigger" and boxTop(h) then consider(e.lower, { e.upper[1], boxTop(h), e.upper[3] }) end
	end
	for _, v in ipairs(E.vehicles) do
		if not rejected[v.vehicle] then consider(v.lower, v.upper) end
	end
	if best then return true, origin[2] - best, Vec(0, 1, 0), 0 end
	return false, maxDist, Vec(), 0
end
-- Events (A82, A83): E.events[kind] = count for the current tick.
function GetEventCount(kind) return E.events[kind] or 0 end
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
