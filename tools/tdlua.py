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


def resolve_include(name, including_path):
    """A1: relative to the including file, then the game's data folder.
    MOD/ is not expanded in includes."""
    if name.startswith("MOD/"):
        raise IncludeError(f'#include "{name}" fails in game (MOD/ is not expanded in '
                           "includes); use a path relative to the including file")
    for base in (os.path.dirname(including_path), DATA):
        path = os.path.normpath(os.path.join(base, name))
        if os.path.isfile(path):
            return path
    raise IncludeError(f'#include "{name}" not found next to the script or in the game data folder')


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

    The real engine may run a nested include (depth 2 or more) before its
    includer's earlier siblings (A16), so files at that depth must not depend
    on other chunks at their top level; check_globals.py enforces this.
    """
    return [(chunk_path, source) for chunk_path, source, _ in split_chunks_with_depth(path)]


def split_chunks_with_depth(path, depth=0):
    """Like split_chunks, with each chunk's include depth (the script is 0)."""
    result = []
    body = []
    for line in read(path).split("\n"):
        name = include_name(line)
        if name is not None:
            try:
                result.extend(split_chunks_with_depth(resolve_include(name, path), depth + 1))
            except IncludeError as error:
                raise IncludeError(f"{os.path.relpath(path, ROOT)}: {error}") from None
            body.append("")
        elif line.strip().startswith("#version"):
            body.append("")
        else:
            body.append(line)
    result.append((path, "\n".join(body), depth))
    return result
