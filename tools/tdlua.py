"""How Teardown finds and loads mod Lua, shared by the offline tools.

Every rule here is an engine assumption recorded in docs/ASSUMPTIONS.md. Keep
the test harness and the static checker on these helpers so they cannot drift
apart from each other.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_game():
    """Teardown's Steam install. Set TEARDOWN_DIR to override."""
    candidates = [os.environ.get("TEARDOWN_DIR"),
                  r"C:\Program Files (x86)\Steam\steamapps\common\Teardown",
                  "/mnt/c/Program Files (x86)/Steam/steamapps/common/Teardown"]
    for path in candidates:
        if path and os.path.isfile(os.path.join(path, "data", "game.lua")):
            return path
    sys.exit("Teardown install not found. Set TEARDOWN_DIR to the Steam install folder.")


GAME = find_game()
DATA = os.path.join(GAME, "data")


class IncludeError(Exception):
    pass


def include_name(line):
    """The quoted path of an #include line, or None for any other line."""
    stripped = line.strip()
    if not stripped.startswith("#include"):
        return None
    match = re.search(r'"(.+)"', stripped)
    if not match:
        raise IncludeError("malformed include: " + stripped)
    return match.group(1)


def resolve_include(name, including_path, entry_path=None):
    """A1 (revised 2026-11-30): an include resolves relative to the script's own
    (entry) folder first, then the including file's folder, then the game's
    data folder. So a mod file next to the script shadows a same-named stock
    include, even inside a stock file: data/game.lua's #include "missions.lua"
    loaded the mod's scripts/missions.lua. MOD/ is not expanded in includes."""
    if name.startswith("MOD/"):
        raise IncludeError(f'#include "{name}" fails in game (MOD/ is not expanded in '
                           "includes); use a path relative to the including file")
    bases = [os.path.dirname(entry_path or including_path), os.path.dirname(including_path), DATA]
    for base in bases:
        path = os.path.normpath(os.path.join(base, name))
        if os.path.isfile(path):
            if is_mod_file(path) and not is_mod_file(including_path):
                raise IncludeError(f'{os.path.relpath(path, ROOT)} shadows the stock include "{name}" in '
                                   f"{os.path.relpath(including_path, GAME)} (A1); rename the mod file")
            return path
    raise IncludeError(f'#include "{name}" not found next to the script, the including file or in the game data folder')


def is_mod_file(path):
    return os.path.abspath(path).startswith(ROOT + os.sep)


def resolve_scene_script(value):
    """Script paths in scene XML: MOD/ is the mod root; others are stock scripts
    looked up under data/ and data/script/."""
    if value.startswith("MOD/"):
        return os.path.join(ROOT, value[4:])
    for base in (DATA, os.path.join(DATA, "script")):
        path = os.path.join(base, value)
        if os.path.isfile(path):
            return path
    return None


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def split_chunks(path):
    """A2: each include runs as its own chunk, before the includer's body.

    Returns [(path, source)] in depth-first order. #version and #include lines
    become blank lines so line numbers in errors still match the file.

    Nested includes run in source order (A16, verified).
    """
    return [(chunk_path, source) for chunk_path, source, _ in split_chunks_with_depth(path)]


def split_chunks_with_depth(path, depth=0, entry=None):
    """Like split_chunks, with each chunk's include depth (the script is 0)."""
    entry = entry or path
    result = []
    body = []
    for line in read(path).split("\n"):
        name = include_name(line)
        if name is not None:
            try:
                result.extend(split_chunks_with_depth(resolve_include(name, path, entry), depth + 1, entry))
            except IncludeError as error:
                raise IncludeError(f"{os.path.relpath(path, ROOT)}: {error}") from None
            body.append("")
        elif line.strip().startswith("#version"):
            body.append("")
        else:
            body.append(line)
    result.append((path, "\n".join(body), depth))
    return result
