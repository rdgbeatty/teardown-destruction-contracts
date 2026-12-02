"""Mocked engine for the Demolition Career scripts, shared by every offline test.

Runs the real mod scripts under Lua 5.1 (via the `lupa` package) against a
small fake engine: registry, tagged scene entities parsed from the job layer
XML, players, input and UI calls. It checks syntax and the career loop
logic. It cannot check physics, rendering or networking; that still needs a
Windows playthrough.

The fake engine (ENGINE below) models only behaviour recorded in
docs/ASSUMPTIONS.md. A test that needs an engine function whose behaviour is
not verified yet may stub it locally with Engine(..., extra_lua=...) and must
name the assumption ID in a comment. It moves into ENGINE once a probe has
passed in game.

Test files: tools/test_career.py holds the core career tests; each mission or
condition kind adds tools/tests/test_<name>.py with a run() function that
uses check() from this module. test_career.py discovers and runs them.
"""


import os
import re
import sys
import xml.etree.ElementTree as ET

from lupa import lua51

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tdlua  # noqa: E402  (engine loading rules shared with check_globals.py)

GAME = tdlua.GAME
MOD = tdlua.ROOT
GAME_LUA = os.path.join(tdlua.DATA, "game.lua")


def game_lua():
    """The parts of the stock game.lua the career reads: tools and ranks."""
    ranks = re.search(r"gRanks\s*=\s*\{.*?\n\}", tdlua.read(GAME_LUA), re.S).group(0)
    return tdlua.read(os.path.join(tdlua.DATA, "tools.lua")) + "\n" + ranks + "\n"


def chunks(path):
    """The chunks the engine runs for a script, in order (tdlua.split_chunks).
    Mod chunks run as written; stock game.lua is reduced to tools and ranks, and
    other stock includes are replaced by the mock engine."""
    result = []
    try:
        parts = tdlua.split_chunks(path)
    except tdlua.IncludeError as error:
        raise SystemExit(str(error))
    for chunk_path, source in parts:
        if tdlua.is_mod_file(chunk_path):
            result.append((os.path.relpath(chunk_path, MOD), source))
        elif os.path.normpath(chunk_path) == os.path.normpath(GAME_LUA):
            result.append(("data/game.lua", game_lua()))
    return result


def parse_layer(path):
    """Tagged triggers, locations, bodies and shapes from a job layer file.

    Like the engine: an <instance> prefab loads only its first top-level element
    (A17), and the children of a <compound> merge into one shape whose child
    tags are not findable (A61)."""
    entities = []

    def walk(element, offset, in_compound=False):
        position = [float(v) for v in element.get("pos", "0 0 0").split()]
        world = [offset[i] + position[i] for i in range(3)]
        tags = element.get("tags")
        if tags and not in_compound:
            entry = {"kind": element.tag, "tags": {}, "pos": world, "layer": element.get("layer")}
            for tag in tags.split():
                key, _, value = tag.partition("=")
                entry["tags"][key] = value
            if element.tag == "trigger":
                size = [float(v) for v in element.get("size").split()]
                entry["lower"] = [world[0] - size[0] / 2, world[1], world[2] - size[2] / 2]
                entry["upper"] = [world[0] + size[0] / 2, world[1] + size[1], world[2] + size[2] / 2]
            if element.tag == "voxbox":
                size = [int(v) for v in element.get("size").split()]
                entry["voxels"] = size[0] * size[1] * size[2]
            entities.append(entry)
        for child in element:
            walk(child, world if element.tag != "trigger" else offset, in_compound or element.tag == "compound")

    root = ET.parse(path).getroot()
    if root.tag == "prefab":
        children = list(root)
        if children:
            walk(children[0], [0, 0, 0])
    else:
        walk(root, [0, 0, 0])
    return entities


ENGINE = r"""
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
	"UiMakeInteractive", "UiScale", "DrawBodyHighlight", "PlaySound", "SetPaused" }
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
"""


class Engine:
    def __init__(self, registry, layer_files, scene_param, multiplayer=False, players=(0,), screen=False,
                 extra_lua=None):
        # screen=True models a screen script: version 1 callbacks only, with no
        # server, client or shared tables (A5, verified false in game).
        self.screen = screen
        self.lua = lua51.LuaRuntime(unpack_returned_tuples=True)
        entities = []
        for path in layer_files:
            entities.extend(parse_layer(os.path.join(MOD, path)))
        g = self.lua.globals()
        g.engine = self.lua.table_from({
            "reg": self.lua.table_from(registry),
            "params": self.lua.table_from({"scene": scene_param} if scene_param else {}),
            "multiplayer": multiplayer,
            "players": self.lua.table_from(list(players)),
            "removed": self.lua.table(),
            "localPlayer": players[0],
            "health": self.lua.table(), "playerPos": self.lua.table(), "aim": self.lua.table(),
            "input": self.lua.table(), "tools": self.lua.table(), "ammo": self.lua.table(),
            "occupied": self.lua.table(), "voxels": self.lua.table(), "fires": 0,
            "entities": self.lua.table_from([self.to_lua(e) for e in entities]),
            "log": self.lua.table(), "texts": self.lua.table(), "clientCalls": self.lua.table(),
            "serverCalls": self.lua.table(), "screen": 0,
        })
        self.e = g.engine
        self.lua.execute(ENGINE)
        if extra_lua:
            self.lua.execute(extra_lua)  # test-local stubs; see the module docstring
        if not screen:
            g.server = self.lua.table()
            g.client = self.lua.table()
            g.shared = self.lua.table()

    def to_lua(self, entity):
        converted = {}
        for key, value in entity.items():
            if isinstance(value, dict):
                value = self.lua.table_from(value)
            elif isinstance(value, list):
                value = self.lua.table_from(value)
            converted[key] = value
        return self.lua.table_from(converted)

    def load(self, script, before_main=None):
        """Run a script's chunks like the engine does. `before_main` is test Lua
        run after the includes and before the script body."""
        parts = chunks(os.path.join(MOD, "scripts", script))
        if before_main:
            parts.insert(len(parts) - 1, ("test setup", before_main))
        for name, source in parts:
            # Each chunk is compiled separately, so locals cannot leak between
            # files. The chunk name makes Lua errors point at the right file.
            loaded = self.lua.globals().loadstring(source, "@" + name)
            chunk = loaded[0] if isinstance(loaded, tuple) else loaded
            if chunk is None:
                raise SystemExit(f"{name}: failed to compile: {loaded[1]}")
            chunk()
        # Expose the catalog to the tests through its public interface.
        self.lua.execute("_T = { contracts = Contracts.catalog, contractOrder = Contracts.order,"
                         " contractPoints = Contracts.points }")

    def handle(self, tag, kind=None):
        for index, entity in self.e.entities.items():
            if tag in list(entity.tags.keys()) and (kind is None or entity.kind == kind):
                return index
        raise KeyError(tag)

    def handles(self, tag):
        return [i for i, entity in self.e.entities.items() if tag in list(entity.tags.keys())]

    def tick(self, count=1, dt=1 / 60):
        for _ in range(count):
            self.lua.globals().server.tick(dt)
            self.e.input = self.lua.table()

    def press(self, player, name):
        self.e.input[str(player) + ":" + name] = True

    def draw(self):
        self.e.texts = self.lua.table()
        if self.screen:
            self.lua.globals().draw()
        else:
            self.lua.globals().client.draw()
        return list(self.e.texts.values())

    def reg(self, key):
        return self.e.reg[key]


failures = []


def check(condition, message):
    print(("  ok    " if condition else "  FAIL  ") + message)
    if not condition:
        failures.append(message)


HQ_LAYER = []  # the office scene is not parsed; its entities are added by hand


def office(registry, multiplayer=False, players=(0,)):
    engine = Engine(registry, HQ_LAYER, None, multiplayer, players)
    lua = engine.lua
    computer = lua.table_from({"kind": "body", "tags": lua.table_from({"dc_computer": ""}), "pos": lua.table_from([0, 1, -0.7])})
    screen = lua.table_from({"kind": "screen", "tags": lua.table_from({"career_terminal": ""}), "pos": lua.table_from([0, 1, -0.7])})
    engine.e.entities[1] = computer
    engine.e.entities[2] = screen
    engine.load("career.lua")
    lua.globals().server.init()
    lua.globals().client.init()
    return engine


def job(registry, contract, layer, multiplayer=False, players=(0,), extra_lua=None):
    engine = Engine(registry, [layer] if isinstance(layer, str) else list(layer), contract,
                    multiplayer, players, extra_lua=extra_lua)
    engine.load("career.lua")
    return engine


def start(engine):
    engine.lua.globals().server.init()
    engine.lua.globals().client.init()


RECORD = "savegame.mod.demolitioncareer.record"


# Footprint kind (scripts/conditions/footprint.lua): its column triggers
# (<zone>_column, generated by tools/footprint_grid.py) use the same faked
# per-trigger occupancy as height and lane zones.
def footprint_columns(engine, zone, columns=None):
    return sorted(engine.handles(columns or zone + "_column"))


def occupy_footprint(engine, zone, columns=None, top=99.0):
    """Every column of a footprint zone occupied: call before start() so the
    whole grid is the load baseline."""
    for column in footprint_columns(engine, zone, columns):
        engine.e.occupied[column] = top


def set_footprint_share(engine, zone, share, columns=None, top=99.0):
    """Clear the first ceil(share * n) columns of a fully occupied baseline and
    keep the rest occupied, so the kind measures that cleared share."""
    import math
    handles = footprint_columns(engine, zone, columns)
    cleared = math.ceil(share * len(handles) - 1e-9)
    for index, column in enumerate(handles):
        engine.e.occupied[column] = None if index < cleared else top
