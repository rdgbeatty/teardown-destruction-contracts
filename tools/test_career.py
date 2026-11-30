"""Mocked engine checks for the Demolition Career scripts.

Runs the real mod scripts under Lua 5.1 (via the `lupa` package) against a
small fake engine: registry, tagged scene entities parsed from the job layer
XML, players, input and UI calls. It checks syntax and the career loop
logic. It cannot check physics, rendering or networking; that still needs a
Windows playthrough.

Usage:
    pip install lupa
    python3 tools/test_career.py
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
    """Tagged triggers, locations, bodies and shapes from a job layer file."""
    entities = []

    def walk(element, offset):
        position = [float(v) for v in element.get("pos", "0 0 0").split()]
        world = [offset[i] + position[i] for i in range(3)]
        tags = element.get("tags")
        if tags:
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
            walk(child, world if element.tag != "trigger" else offset)

    walk(ET.parse(path).getroot(), [0, 0, 0])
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
    def __init__(self, registry, layer_files, scene_param, multiplayer=False, players=(0,), screen=False):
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


def job(registry, contract, layer, multiplayer=False, players=(0,)):
    engine = Engine(registry, [layer], contract, multiplayer, players)
    engine.load("career.lua")
    return engine


def start(engine):
    engine.lua.globals().server.init()
    engine.lua.globals().client.init()


RECORD = "savegame.mod.demolitioncareer.record"


def test_syntax():
    print("Syntax")
    for script, screen in (("career.lua", False), ("terminal.lua", True)):
        engine = Engine({}, [], None, screen=screen)
        try:
            engine.load(script)
            check(True, script + " loads under Lua 5.1" + (" as a screen script" if screen else ""))
        except Exception as error:  # noqa: BLE001
            check(False, "%s: %s" % (script, error))
    # A5: version 2 callbacks do not exist in a screen script.
    engine = Engine({}, [], None, screen=True)
    try:
        engine.lua.execute("function server.init() end")
        check(False, "a version 2 callback fails in a screen script")
    except Exception:  # noqa: BLE001
        check(True, "a version 2 callback fails in a screen script")


def test_catalog():
    print("Catalog")
    engine = Engine({}, [], None)
    engine.load("career.lua")
    totals = engine.lua.execute("""
		local req, max, ids = 0, 0, 0
		for _, id in ipairs(_T.contractOrder) do
			local r, b = _T.contractPoints(_T.contracts[id])
			req = req + r; max = max + r + b; ids = ids + 1
		end
		return req, max, ids
	""")
    check(totals == (144, 204, 20), "20 contracts, 144 required and 204 total points (got %s)" % (totals,))


def test_solo_loop():
    print("Solo office -> Muratori Beach -> office")
    hq = office({RECORD: "1;best.marinaclearance=2;latest.marinaclearance=2;mail.marinaclearance=1"})
    check(hq.reg("level.democareer.office.mail.count") == 2, "an MVP two-point save opens job 2")
    check(hq.reg("level.democareer.office.mail.2") == "beachshade", "job 2 is the newest mail")
    check(hq.reg("level.democareer.office.c.beachshade.read") is False, "job 2 starts unread")

    hq.e.screen = 2
    hq.reg  # focus the terminal
    hq.e.reg["level.democareer.office.request"] = "launch:beachshade"
    hq.tick()
    check(hq.e.started is None, "an unread contract cannot launch")
    hq.e.reg["level.democareer.office.request"] = "read:beachshade"
    hq.tick()
    check("mail.beachshade=1" in hq.reg(RECORD), "reading marks job 2 read in the career record")
    hq.e.reg["level.democareer.office.request"] = "launch:leeboatslot"
    hq.tick()
    check(hq.e.started is None, "a locked contract cannot launch")
    hq.e.reg["level.democareer.office.request"] = "launch:beachshade"
    hq.tick()
    started = hq.e.started
    check(started is not None and started[1] == "demolitioncareerbeachshade" and started[2] == "MOD/beach.xml",
          "launch starts the Muratori Beach scene")

    # Terminal screen draws the inbox with the briefing.
    term = Engine(dict(hq.e.reg.items()), [], None, screen=True)
    term.load("terminal.lua")
    term.e.uiScreen = 2
    term.e.screen = 2
    texts = term.draw()
    check("Last shade of summer" in " ".join(texts), "the terminal lists job 2")
    check(any("Lower Sunshade to 0.8 m" in t for t in texts), "the briefing lists the height condition")
    # Clicks reach career.lua through the registry, and only while focused.
    term.e.reg["level.democareer.office.request"] = ""
    term.e.click = "Accept contract"
    term.draw()
    check(term.reg("level.democareer.office.request") == "launch:beachshade",
          "Accept on the focused terminal requests the launch (%s)" % term.reg("level.democareer.office.request"))
    term.e.reg["level.democareer.office.request"] = ""
    term.e.screen = 0
    term.draw()
    check(term.reg("level.democareer.office.request") == "", "an unfocused terminal sends no request")

    registry = dict(hq.e.reg.items())
    beach = job(registry, "beachshade", "beach-shade.xml")
    zone = beach.handle("dc_beach_shade_zone")
    lanes = sorted(beach.handles("dc_beach_lane"), key=lambda h: int(beach.e.entities[h].tags["dc_beach_lane"]))
    rails = beach.handles("dc_beach_rail")
    beach.e.occupied[zone] = 6.8
    beach.e.occupied[lanes[2]] = 6.0
    start(beach)
    check(beach.lua.globals().shared.jobError is None, "job 2 loads without errors (%s)" % beach.lua.globals().shared.jobError)
    beach.tick()
    check(beach.e.tools["0:sledge"] is True and beach.e.tools["0:blowtorch"] is False, "job 2 uses the starter kit")
    texts = beach.draw()
    check(any("2.6 m high" in t for t in texts), "HUD shows the sunshade height")
    check(any("1 of 4 sections blocked" in t for t in texts), "HUD shows the blocked walkway")

    handoff = beach.handle("dc_handoff")
    beach.e.aim[0] = handoff
    beach.press(0, "interact")
    beach.tick()
    check(beach.lua.globals().shared.result is None, "submitting with required work open is refused")

    beach.e.occupied[zone] = 4.6
    beach.e.occupied[lanes[2]] = None
    beach.e.occupied[lanes[3]] = 5.5  # the canopy fell into the walkway
    beach.press(0, "interact")
    beach.tick()
    check(beach.lua.globals().shared.result is None, "rubble left in the walkway blocks the handoff")

    beach.e.occupied[lanes[3]] = None
    beach.e.voxels[rails[0]] = int(beach.e.entities[rails[0]].voxels * 0.9)
    beach.press(0, "interact")
    beach.tick()
    result = beach.lua.globals().shared.result
    check(result is not None and result.points == 3 and result.gained == 3, "required-only finish pays 3")
    check("best.beachshade=3" in beach.reg(RECORD), "best saved for job 2")

    beach.tick(300)
    check(beach.e.started[1] == "demolitioncareerhq", "the crew returns to headquarters")

    replay = job(dict(beach.e.reg.items()), "beachshade", "beach-shade.xml")
    replay.e.occupied[replay.handle("dc_beach_shade_zone")] = 6.8
    start(replay)
    replay.e.occupied[replay.handle("dc_beach_shade_zone")] = 4.5
    replay.e.aim[0] = replay.handle("dc_handoff")
    replay.press(0, "interact")
    replay.tick()
    result = replay.lua.globals().shared.result
    check(result.points == 4 and result.best == 4 and result.gained == 1, "a full-bonus replay raises the best by 1")

    back = office(dict(replay.e.reg.items()))
    check(back.reg("level.democareer.office.score") == 6, "career score is 2 + 4 = 6")
    check(back.reg("level.democareer.office.rank") == "loc@RANK_NAME_AMATEUR", "6 points reach the blowtorch rank")
    check(back.reg("level.democareer.office.mail.count") == 3, "job 3 mail arrives")
    back.e.screen = 2
    back.e.reg["level.democareer.office.request"] = "read:leeboatslot"
    back.tick()
    back.e.reg["level.democareer.office.request"] = "launch:leeboatslot"
    back.tick()
    check(back.e.started is None, "an unbuilt contract can be read but not launched")


def test_marina_regression():
    print("Marina regression")
    marina = job({}, "marinaclearance", "marina-yard.xml")
    for tag in ("dc_shed_zone", "dc_kiosk_zone", "dc_rack_zone"):
        marina.e.occupied[marina.handle(tag)] = 9.0
    start(marina)
    check(marina.lua.globals().shared.jobError is None, "Marina loads (%s)" % marina.lua.globals().shared.jobError)
    marina.e.occupied[marina.handle("dc_shed_zone")] = 7.0
    marina.e.occupied[marina.handle("dc_kiosk_zone")] = None
    marina.e.aim[0] = marina.handle("dc_handoff")
    marina.press(0, "interact")
    marina.tick()
    result = marina.lua.globals().shared.result
    check(result is not None and result.points == 2, "two required targets pay 2")


def test_coop_inbox():
    print("Co-op dispatch")
    registry = {RECORD: "1;best.beachshade=3;best.marinaclearance=3;mail.beachshade=1;mail.marinaclearance=1"}
    hq = office(registry, multiplayer=True, players=(1, 2))
    hq.e.playerPos[1] = hq.lua.table_from([0, 0, 1])
    hq.e.playerPos[2] = hq.lua.table_from([0.5, 0, 1])
    hq.tick()
    hq.e.aim[2] = 1
    hq.press(2, "interact")
    hq.tick()
    viewers = hq.lua.globals().shared.inboxViewers
    check(viewers[2] == "leeboatslot", "a guest opens the newest mail")
    check("mail.leeboatslot" not in hq.reg(RECORD), "a guest view does not mark mail read")
    hq.press(2, "interact")
    hq.tick()
    check(hq.e.started is None, "a guest cannot launch")
    hq.e.aim[1] = 1
    hq.press(1, "interact")
    hq.tick()
    check("mail.leeboatslot=1" in hq.reg(RECORD), "the host view marks the newest mail read")
    hq.press(1, "menu_down")
    hq.tick()
    check(viewers[1] == "beachshade", "the host steps to an older email")
    hq.press(1, "interact")
    hq.tick()
    check(hq.e.started is not None and hq.e.started[1] == "demolitioncareerbeachshade", "the host launches the selection")
    check(hq.e.started[3] == "careercoop", "co-op launch keeps the careercoop layer")
    hq.e.localPlayer = 2
    texts = hq.draw()
    check(any("The host launches" in t for t in texts), "the guest sees the browse hint")


def test_kit_and_stock():
    print("Rank kit and crew stock")
    registry = {RECORD: "1;best.marinaclearance=3;best.beachshade=4"}
    engine = Engine(registry, ["beach-shade.xml"], "testkit", True, (1, 2))
    engine.load("career.lua", before_main=
        'Contracts.catalog.testkit = { sceneId = "t", file = "MOD/t.xml", title = "T", sender = "S", subject = "Kit", message = "",'
        ' earnedTools = true, supplies = { { tag = "dc_abort", name = "Cabinet", items = { blowtorch = 10, shotgun = 6 } } },'
        ' awards = { { name = "Rails", required = true, points = 1, conditions = {'
        ' { kind = "seal", name = "Rail seals", seals = "dc_beach_rail", count = 2, keep = 2 } } } } }')
    start(engine)
    engine.tick()
    check(engine.e.tools["1:blowtorch"] is True, "score 7 enables the blowtorch")
    check(engine.e.tools["1:shotgun"] is False, "the shotgun stays locked below 10 points")
    total = (engine.e.ammo["1:blowtorch"] or 0) + (engine.e.ammo["2:blowtorch"] or 0)
    check(total == 20, "without a locker, one 20-fuel crew stock is issued once (got %s)" % total)
    engine.e.health[1] = 0
    engine.tick(int(3.5 * 60))
    total = (engine.e.ammo["1:blowtorch"] or 0) + (engine.e.ammo["2:blowtorch"] or 0)
    check(total == 20, "death returns and reissues carried fuel without minting more (got %s)" % total)
    engine.e.ammo["2:blowtorch"] = 5
    engine.tick()
    engine.e.aim[2] = engine.handle("dc_abort")
    engine.press(2, "interact")
    engine.tick()
    check(engine.e.ammo["2:blowtorch"] == 15, "the cabinet tops up 10 fuel")
    supplies = list(engine.lua.globals().shared.supplies.values())
    check(supplies == [], "the cabinet shows empty after the transfer (%s)" % supplies)


def test_seal_loss():
    print("Seals")
    engine = Engine({RECORD: "1;best.marinaclearance=2"}, ["beach-shade.xml"], "beachshade")
    engine.load("career.lua")
    engine.e.occupied[engine.handle("dc_beach_shade_zone")] = 6.8
    start(engine)
    rail = engine.handles("dc_beach_rail")[1]
    engine.e.entities[rail].pos = engine.lua.table_from([71.5, 3.0, 43.2])
    engine.lua.globals().server.tick(5.1)
    awards = engine.lua.globals().shared.awards
    check(awards[2].conditions[1].text == "1 / 2 intact", "a displaced rail seal counts as lost")


def test_debug_lines():
    print("Debug lines")
    hq = office({})
    lines = [str(hq.reg("level.dcdebug.n%d" % i)) for i in range(1, int(hq.reg("level.dcdebug.count") or 0) + 1)]
    check(any(l.startswith("career: loaded, scene hq") for l in lines), "career.lua reports it loaded")
    check(any(l.startswith("career: hq init, computer") for l in lines), "server.init reports the HQ entities")
    # A callback error is recorded with its exact message and still raised.
    wrapped = hq.lua.eval('(function() local t = { boom = function() error("kaboom", 0) end }'
                         ' DebugLog.wrap("t", t) return t end)()')
    raised = False
    try:
        wrapped.boom()
    except Exception as error:
        raised = "kaboom" in str(error)
    count = int(hq.reg("level.dcdebug.count"))
    check(raised, "a wrapped callback error is raised again")
    check(str(hq.reg("level.dcdebug.n%d" % count)) == "t.boom: ERROR kaboom", "the error text is recorded once")


if __name__ == "__main__":
    test_syntax()
    test_catalog()
    test_solo_loop()
    test_marina_regression()
    test_coop_inbox()
    test_kit_and_stock()
    test_seal_loss()
    test_debug_lines()
    print("\n%d failure(s)" % len(failures))
    sys.exit(1 if failures else 0)
