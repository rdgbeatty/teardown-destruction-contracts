"""Static check: every global a mod script reads must exist, and mod files may
only create the globals they are meant to export.

This check does not use the mock engine. Each chunk is compiled by the real
Lua 5.1 compiler (via `lupa`), and the GETGLOBAL/SETGLOBAL instructions are
read from its bytecode, so the global list is exact. No hand-written scope
analysis is involved.

A script's known globals are:
  - the engine API declared in the game's data/script_defs.lua,
  - the Lua base library that Teardown exposes (KNOWN_LUA below; an assumption),
  - globals set by any chunk of the same script, including stock includes.

A file can allow a deliberate read of an undefined global with a comment:
    -- check_globals: allow name1 name2

Entry points are found from the scene XML (<script file>, <screen script>), so
a broken MOD/ script path is reported too. Mod .lua files that no entry point
reaches are also checked on their own, so nothing is skipped.

Usage:
    pip install lupa
    python3 tools/check_globals.py                 # this mod
    python3 tools/check_globals.py --mod <folder>  # another mod, e.g. the Probe
"""

import glob
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

from lupa import lua51

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tdlua  # noqa: E402

# Globals mod files may create. Anything else assigned at global scope is
# usually a missing `local`. Module tables are the shared interfaces between
# included files (see scripts/contracts.lua). The callbacks are the global
# functions the engine calls in version-1 scripts and screen scripts.
# CareerCatalog and ObjectiveKinds are registries that many files add to.
MODULE_EXPORTS = {"Contracts", "CareerRecord", "Economy", "Finds", "OfficeUi", "DebugLog", "Objectives",
                  "CareerCatalog", "ObjectiveKinds", "Measure",
                  "Transition", "Supplies", "Crew", "Valuables", "Office", "Job", "Hud",
                  # Engine probes in the Autorun mod (tools/autorun):
                  "ProbeLog", "IncludeTarget", "NestedOuter", "NestedInner",
                  "IncludeOrder", "OrderA", "OrderM1SawA"}
V1_CALLBACKS = {"init", "tick", "update", "draw", "handleCommand"}

# The Lua 5.1 base library that Teardown scripts can use (assumption A6). io,
# os, debug, package, require, dofile, loadfile and loadstring are left out on
# purpose: if the mod starts using one, that needs an in-game test first.
KNOWN_LUA = {
    "_G", "_VERSION", "assert", "collectgarbage", "error", "getfenv", "getmetatable",
    "ipairs", "next", "pairs", "pcall", "print", "rawequal", "rawget", "rawset", "select",
    "setfenv", "setmetatable", "tonumber", "tostring", "type", "unpack", "xpcall",
    "coroutine", "math", "string", "table",
}

GETGLOBAL, SETGLOBAL = 5, 7


def engine_api():
    source = tdlua.read(os.path.join(tdlua.DATA, "script_defs.lua"))
    names = set(re.findall(r"^function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", source, re.M))
    names |= set(re.findall(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=", source, re.M))
    return names


class Reader:
    """Lua 5.1 bytecode as produced by string.dump (lua_dump in ldump.c)."""

    def __init__(self, data):
        self.data, self.pos = data, 0
        header = self.take(12)
        if header[:5] != b"\x1bLua\x51":
            raise ValueError("not Lua 5.1 bytecode")
        self.little = header[6] == 1
        self.int_size, self.size_t, self.instr_size, self.number_size = header[7:11]

    def take(self, count):
        chunk = self.data[self.pos:self.pos + count]
        self.pos += count
        return chunk

    def integer(self, size):
        return int.from_bytes(self.take(size), "little" if self.little else "big")

    def int(self):
        return self.integer(self.int_size)

    def string(self):
        length = self.integer(self.size_t)
        return self.take(length)[:-1].decode("utf-8", "replace") if length else None

    def function(self, found, top=True):
        self.string()  # source name
        self.int(), self.int()  # line defined, last line defined
        self.take(4)  # upvalues, params, vararg flag, max stack
        code = [self.integer(self.instr_size) for _ in range(self.int())]
        constants = []
        for _ in range(self.int()):
            kind = self.take(1)[0]
            if kind == 1:
                constants.append(bool(self.take(1)[0]))
            elif kind == 3:
                constants.append(struct.unpack("<d" if self.little else ">d", self.take(self.number_size))[0])
            elif kind == 4:
                constants.append(self.string())
            else:
                constants.append(None)
        for _ in range(self.int()):
            self.function(found, top=False)
        lines = [self.int() for _ in range(self.int())]
        for _ in range(self.int()):  # local variable names
            self.string(), self.int(), self.int()
        for _ in range(self.int()):  # upvalue names
            self.string()
        for pc, instruction in enumerate(code):
            opcode = instruction & 0x3F
            if opcode in (GETGLOBAL, SETGLOBAL):
                name = constants[instruction >> 14]
                found.append(("set" if opcode == SETGLOBAL else "get", name, lines[pc] if lines else 0, top))


def globals_used(lua, path, source):
    """[(kind, name, line, top level)] for one chunk, compiled by real Lua 5.1."""
    loaded = lua.globals().loadstring(source.encode("utf-8"), ("@" + path).encode("utf-8"))
    chunk = loaded[0] if isinstance(loaded, tuple) else loaded
    if chunk is None:
        raise SyntaxError(loaded[1].decode("utf-8", "replace") if isinstance(loaded[1], bytes) else loaded[1])
    found = []
    reader = Reader(lua.globals().string.dump(chunk))
    reader.function(found)
    return found


def entry_points():
    """(scene file, script path) for every mod script named in scene XML."""
    entries = []
    for xml_path in sorted(glob.glob(os.path.join(tdlua.ROOT, "**", "*.xml"), recursive=True)):
        rel = os.path.relpath(xml_path, tdlua.ROOT)
        if rel.split(os.sep)[0] in ("docs", "tools"):
            continue
        try:
            tree = ET.parse(xml_path)
        except ET.ParseError:
            continue
        for element in tree.iter():
            value = element.get("file") if element.tag == "script" else element.get("script") if element.tag == "screen" else None
            if value and value.endswith(".lua"):
                entries.append((rel, value))
    return entries


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--mod":
        tdlua.ROOT = os.path.abspath(sys.argv[2])  # check a sibling mod instead
    lua = lua51.LuaRuntime(encoding=None)
    known = engine_api() | KNOWN_LUA
    problems = []
    checked = set()
    scripts = []

    for scene, value in entry_points():
        path = tdlua.resolve_scene_script(value)
        if path is None or not os.path.isfile(path):
            problems.append(f"{scene}: script \"{value}\" not found")
        elif tdlua.is_mod_file(path):
            scripts.append(path)
    # A root main.lua is a global (or content) mod script the engine runs itself.
    if os.path.isfile(os.path.join(tdlua.ROOT, "main.lua")):
        scripts.append(os.path.join(tdlua.ROOT, "main.lua"))
    # Mod scripts no scene names directly (normally includes) are still checked.
    for path in sorted(glob.glob(os.path.join(tdlua.ROOT, "scripts", "**", "*.lua"), recursive=True)):
        scripts.append(path)

    seen_entries = set()
    for entry in scripts:
        if entry in seen_entries:
            continue
        seen_entries.add(entry)
        try:
            chunks = tdlua.split_chunks_with_depth(entry)
        except tdlua.IncludeError as error:
            problems.append(str(error))
            continue
        # Whether the engine runs a file included twice once or twice is not
        # known, so a script may include each file only once.
        counts = {}
        for path, _, _ in chunks:
            counts[path] = counts.get(path, 0) + 1
        for path, count in counts.items():
            if count > 1 and tdlua.is_mod_file(path):
                problems.append(f"{os.path.relpath(entry, tdlua.ROOT)}: includes "
                                f"{os.path.relpath(path, tdlua.ROOT)} {count} times")
        uses = []
        defined = set()
        for path, source, depth in chunks:
            try:
                found = globals_used(lua, path, source)
            except SyntaxError as error:
                problems.append(f"{os.path.relpath(path, tdlua.ROOT)}: {error}")
                continue
            uses.append((path, found, depth))
            defined |= {name for kind, name, _, _ in found if kind == "set"}
            # SetValue("name", ...) animates the global `name` (stock UI idiom).
            defined |= set(re.findall(r'SetValue\(\s*"([A-Za-z_][A-Za-z0-9_]*)"', source))
        for path, found, depth in uses:
            if not tdlua.is_mod_file(path):
                continue
            rel = os.path.relpath(path, tdlua.ROOT)
            allowed = set()
            for match in re.finditer(r"check_globals:\s*allow\s+([A-Za-z0-9_ ]+)", tdlua.read(path)):
                allowed |= set(match.group(1).split())
            # Manifest members (mission and condition-kind files, depth 2) stand
            # alone: at their top level they may only read the engine API, the
            # Lua library and globals they set themselves (the registry they add
            # to). That keeps each one independent of every other file.
            own = {name for kind, name, _, top in found if kind == "set"}
            if depth >= 2:
                for kind, name, line, top in found:
                    key = (rel, "order", name, line)
                    if (kind == "get" and top and name not in known | own | allowed
                            and key not in checked):
                        checked.add(key)
                        problems.append(f"{rel}:{line}: reads '{name}' at the top level of a nested include"
                                        f" (as part of {os.path.relpath(entry, tdlua.ROOT)}); manifest members only add"
                                        " to their registry at load. Read it inside a function.")
            for kind, name, line, _ in found:
                key = (rel, kind, name, line)
                if key in checked:
                    continue
                checked.add(key)
                if kind == "get" and name not in known | defined | allowed:
                    problems.append(f"{rel}:{line}: reads undefined global '{name}'"
                                    f" (as part of {os.path.relpath(entry, tdlua.ROOT)})")
                elif (kind == "set" and rel.startswith("scripts" + os.sep)
                      and name not in MODULE_EXPORTS | V1_CALLBACKS):
                    # Only the career's own code. The map scripts under assets/
                    # and maps/ are Tuxedo Labs originals that keep state in globals.
                    problems.append(f"{rel}:{line}: creates global '{name}'; make it local"
                                    " or add it to MODULE_EXPORTS")

    for problem in problems:
        print("  FAIL  " + problem)
    print(f"{len(seen_entries)} scripts checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
