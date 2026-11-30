"""Import an official editable Teardown map into the Demolition Career mod.

Copies the scene and every MOD/ asset it references (following nested XML and
Lua references) into maps/<namespace>/, and rewrites MOD/ paths so the
copy cannot collide with assets from other imported maps.

Usage:
    python3 tools/import_map.py <official mod folder> <namespace>

Example:
    python3 tools/import_map.py muratoribeach muratoribeach

The imported scene lands at maps/<namespace>/main.xml. It is an unmodified
copy apart from the paths. Each career scene file (for example beach.xml)
is generated from it by a per-map script that removes conflicting controllers
and attaches the job layer.
"""

import os
import re
import shutil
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
TEXT_EXTENSIONS = {".xml", ".lua", ".txt"}
REFERENCE = re.compile(r"MOD/([A-Za-z0-9_\-./ ]+?\.[A-Za-z0-9]+)(?=[\"'<\s,;)]|$)")
PREFIX = re.compile(r"MOD/([A-Za-z0-9_\-./]+/)(?=[\"'])")


def import_map(source_name, namespace):
    source = os.path.join(GAME, "mods", source_name)
    target = os.path.join(ROOT, "maps", namespace)
    if not os.path.isfile(os.path.join(source, "main.xml")):
        sys.exit("No main.xml in " + source)

    pending = ["main.xml"]
    copied = set()
    missing = set()
    while pending:
        relative = pending.pop()
        if relative in copied:
            continue
        source_path = os.path.join(source, relative)
        if os.path.isdir(source_path):
            # A Lua script builds file names from this folder at run time.
            for folder, _, files in os.walk(source_path):
                for name in files:
                    pending.append(os.path.relpath(os.path.join(folder, name), source).replace(os.sep, "/"))
            copied.add(relative)
            continue
        if not os.path.isfile(source_path):
            missing.add(relative)
            continue
        copied.add(relative)
        target_path = os.path.join(target, relative)
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        if os.path.splitext(relative)[1].lower() in TEXT_EXTENSIONS:
            with open(source_path, encoding="utf-8") as handle:
                text = handle.read()
            pending.extend(match.group(1) for match in REFERENCE.finditer(text))
            pending.extend(match.group(1).rstrip("/") for match in PREFIX.finditer(text))
            text = text.replace("MOD/", "MOD/maps/" + namespace + "/")
            with open(target_path, "w", encoding="utf-8", newline="") as handle:
                handle.write(text)
        else:
            shutil.copyfile(source_path, target_path)

    shutil.copyfile(os.path.join(source, "info.txt"), os.path.join(target, "info.txt"))
    files = [name for name in copied if os.path.isfile(os.path.join(source, name))]
    size = sum(os.path.getsize(os.path.join(source, name)) for name in files)
    print("Copied %d files (%.1f MB) to %s" % (len(files), size / 1e6, os.path.relpath(target, ROOT)))
    for name in sorted(missing):
        print("Missing reference: MOD/" + name)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    import_map(sys.argv[1], sys.argv[2])
