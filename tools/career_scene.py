"""Build career scene files from imported official maps.

Run tools/import_map.py first. Each entry below names the imported map, the
stock controllers and multiplayer markers to drop from the career copy, and
the job layer and controller to attach.

Usage:
    python3 tools/career_scene.py [scene file ...]
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCENES = {
    "beach.xml": {
        "map": "muratoribeach",
        # Stock sandbox controllers and the sandbox spawn point.
        "remove_lines": [
            r'<script file="sandbox\.lua"/>',
            r'<script [^>]*file="main\.lua"/>',
            r'<spawnpoint pos="-47\.5 5\.3 16\.8" rot="0\.0 -70\.0 0\.0"/>',
        ],
        # Multiplayer ammo pickups and deathmatch spawns.
        "remove_blocks": [r'<group name="multiplayer">'],
        "append": [
            '<spawnpoint name="Jetty arrival" pos="67.9 4.2 46.3" rot="0 0 0"/>',
            '<instance file="MOD/beach-shade.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=beachshade"/>',
        ],
    },
}


def remove_block(lines, pattern):
    for start, line in enumerate(lines):
        if re.search(pattern, line):
            indent = line[: len(line) - len(line.lstrip())]
            for end in range(start + 1, len(lines)):
                if lines[end] == indent + "</group>":
                    return lines[:start] + lines[end + 1:]
            sys.exit("Unclosed block: " + pattern)
    sys.exit("Block not found: " + pattern)


def build(name):
    config = SCENES[name]
    source = os.path.join(ROOT, "maps", config["map"], "main.xml")
    with open(source, encoding="utf-8") as handle:
        lines = handle.read().split("\n")
    for pattern in config["remove_lines"]:
        matches = [line for line in lines if re.search(pattern, line)]
        if len(matches) != 1:
            sys.exit("Expected one line for %s, found %d" % (pattern, len(matches)))
        lines.remove(matches[0])
    for pattern in config["remove_blocks"]:
        lines = remove_block(lines, pattern)
    end = lines.index("</scene>")
    lines[end:end] = ["\t" + line for line in config["append"]]
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="") as handle:
        handle.write("\n".join(lines))
    print("Wrote " + name)


if __name__ == "__main__":
    for scene in sys.argv[1:] or SCENES:
        build(scene)
