"""Audit the collectible valuables of the installed official maps.

For each map it reads main.xml and every prefab an <instance> resolves to on
disk (MOD/ paths inside the map's folder, recursively), and reports:
  - valuables found directly (tag valuable=<id> value=<n>), with the file;
  - instances it could not resolve (BUILT-IN/ prefabs are packed in the game,
    not on disk), by count and distinct file;
  - the career's planned finds for the map (tools/scenes/_finds.py).
Read-only. Usage: python3 tools/valuables_audit.py [map ...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes"))
import tdlua  # noqa: E402
from _finds import FINDS  # noqa: E402

MAPS = ["westpointmarina", "muratoribeach", "leechemicals", "villagordon", "evertidesmall", "cullington",
        "hollowrockisland", "frustrum", "islaestocastica", "quilezsecurity"]
VALUABLE = re.compile(r'tags="[^"]*\bvaluable=([A-Za-z0-9_]+)[^"]*"')
VALUE = re.compile(r'\bvalue=(\d+)')
INSTANCE = re.compile(r'<instance\b[^>]*\bfile="([^"]+)"')


def audit(map_name):
    folder = os.path.join(tdlua.GAME, "mods", map_name)
    found, unresolved, seen = [], {}, set()
    stack = [os.path.join(folder, "main.xml")]
    while stack:
        path = os.path.normpath(stack.pop())
        if path in seen:
            continue
        seen.add(path)
        text = tdlua.read(path)
        for line in text.split("\n"):
            match = VALUABLE.search(line)
            if match:
                value = VALUE.search(match.group(0))
                found.append((match.group(1), int(value.group(1)) if value else 0, os.path.relpath(path, folder)))
        for name in INSTANCE.findall(text):
            if name.startswith("MOD/"):
                target = os.path.join(folder, name[4:])
                if os.path.isfile(target):
                    stack.append(target)
                    continue
            unresolved[name] = unresolved.get(name, 0) + 1
    return found, unresolved, len(seen)


def main(names):
    total_direct = total_planned = 0
    for name in names or MAPS:
        if not os.path.isfile(os.path.join(tdlua.GAME, "mods", name, "main.xml")):
            print("%s: not installed" % name)
            continue
        found, unresolved, files = audit(name)
        planned = [f for f in FINDS.get(name, []) if not f.get("stock")]
        direct = sum(v for _, v, _ in found)
        total_direct += direct
        total_planned += sum(f["value"] for f in planned)
        print("%s: %d files read, %d valuable(s) $%d, %d unresolved instance(s) of %d file(s), %d planned $%d" % (
            name, files, len(found), direct, sum(unresolved.values()), len(unresolved),
            len(planned), sum(f["value"] for f in planned)))
        for valuable_id, value, path in found:
            print("    observed  %s  $%d  (%s)" % (valuable_id, value, path))
        for f in planned:
            print("    planned   %s  $%d  (%s)" % (f["id"], f["value"], f["name"]))
    print("total: observed $%d, planned $%d" % (total_direct, total_planned))


if __name__ == "__main__":
    main(sys.argv[1:])
