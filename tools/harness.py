"""Mocked engine for the Demolition Career scripts, shared by every offline test.

Runs the real mod scripts under Lua 5.1 (via the `lupa` package) against a
small fake engine: registry, tagged scene entities parsed from the job layer
XML (tools/layer_parser.py), players, input and UI calls. It checks syntax and the career loop
logic. It cannot check physics, rendering or networking; that still needs a
Windows playthrough.

The fake engine (ENGINE in tools/lua/mock_engine.lua) models only behaviour recorded in
docs/ASSUMPTIONS.md. A test that needs an engine function whose behaviour is
not verified yet may stub it locally with Engine(..., extra_lua=...) and must
name the assumption ID in a comment. It moves into ENGINE once a probe has
passed in game.

Test files: tools/core_tests/ holds the core career tests; each mission or
condition kind adds tools/tests/test_<name>.py with a run() function that
uses check() from this module. test_career.py discovers and runs them.
"""


import os
import re
import sys

from lupa import lua51

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tdlua  # noqa: E402  (engine loading rules shared with check_globals.py)
from layer_parser import parse_layer  # noqa: E402
import stock_tags  # noqa: E402

GAME = tdlua.GAME
MOD = tdlua.ROOT
GAME_LUA = os.path.join(tdlua.DATA, "game.lua")


def lua_source(name):
    """The test Lua in tools/lua/<name>."""
    return tdlua.read(os.path.join(MOD, "tools", "lua", name))


def briefing_lines(engine, contract):
    return engine.lua.execute(lua_source("briefing_lines.lua"), contract)


ENGINE = lua_source("mock_engine.lua")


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
            entities.extend(stock_tags.stand_ins(path))  # stock shapes the scene spec tags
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
            "occupied": self.lua.table(), "loose": self.lua.table(), "vehicles": self.lua.table(), "piles": self.lua.table(),
            "rejected": self.lua.table(), "events": self.lua.table(), "voxels": self.lua.table(), "fires": 0,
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
        if isinstance(entity, dict):
            return self.lua.table_from({key: self.to_lua(value) for key, value in entity.items()})
        if isinstance(entity, (list, tuple)):
            return self.lua.table_from([self.to_lua(value) for value in entity])
        return entity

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

    def hold(self, player, name, seconds, dt=1 / 60):
        """Hold an input down for `seconds` of server ticks."""
        for _ in range(int(round(seconds / dt))):
            self.press(player, name)
            self.tick(dt=dt)

    def finish(self, player=0, aim=0):
        """Hold interact long enough to finish early (job.lua holdDuration),
        aiming at `aim` (0: nothing usable). Measures first, as the regular sample
        would, since the hold only counts once the required work shows done.
        Returns shared.result."""
        self.lua.globals().server.sampleElapsed = 5
        self.tick()
        self.e.aim[player] = aim
        self.hold(player, "interact", 1.6)
        return self.lua.globals().shared.result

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
