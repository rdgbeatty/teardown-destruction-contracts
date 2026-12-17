"""Build career scene files from imported official maps.

Each career scene (for example beach.xml) is generated from an imported copy
of an official editable map (maps/<namespace>/main.xml, see import_map.py).
The generated scene files and maps/ are Tuxedo Labs content, so they are not
committed; this script rebuilds them.

One spec file per career scene lives in tools/scenes/<scene>.py, so adding a
job adds a file. A spec defines SCENE:

    SCENE = {
        "file": "lee.xml",             # career scene written to the mod root
        "map": "leechemicals",          # official map folder under Teardown/mods
        "namespace": "leechemicals",    # maps/<namespace>/ (defaults to "map")
        "edits": [ ... ],               # applied in order, see below
    }

Edits. Patterns are Python regular expressions searched in each line (without
its line ending). Every edit must match the number of lines it expects, so a
game update that moves things fails loudly instead of silently.

    {"remove_line": pattern, "count": 1}
    {"remove_block": pattern, "count": 1}   # the element opening on the matched
        line through its closing tag at the same indent; "count": "all" removes
        every match (at least one)
    {"replace": pattern, "with": text, "count": 1}   # re.sub on matching lines
    {"insert_before": pattern, "lines": [...], "offset": 0}   # one match; the
        lines go before the matched line, or `offset` lines above it (-1 =
        before the line preceding the match). Write indentation with tabs.
    {"append": [...]}                       # before </scene>, indented one tab
    {"tag": pattern, "tags": "dc_a dc_b", "count": 1}   # adds tags to the element
        opening on each matched line, keeping any it has; with "shapes": True,
        to every voxbox, vox and voxagon from that line to its closing tag
        instead (a whole stock structure), skipping shapes inside a <compound>,
        whose tags the game does not find (A61). Tagging one such shape fails. Lets a job measure or seal official
        geometry where it stands (docs/assumptions/stock-structures.md).
    {"cargo": pattern, "body": "dc_amp", "core": "dc_amp_core"}
        Wrap a single self-closing loose vox in a tagged dynamic body for
        delivery. Move its pose to the body so delivery points are local to
        the stock model. For a jointed prop specify "joints": count to
        preserve exactly that many direct joint children on the core.
        Optional "parent" matches the immediate group when identical props recur.
    {"find": pattern, "id": id, "value": cash, "name": description}   # wraps
        the one loose prop vox (prop="true") opening on the matched line in a
        dynamic <body tags="valuable=<id> value=<cash>" desc=<name>>, as the stock
        Marina painting is declared, so the career's valuables code finds it.
        Refuses a vox inside a <body> or <compound>, or one with a <joint>,
        <vox> or <body> inside it. Finds are listed in tools/scenes/_finds.py.
    {"inline": pattern, "body": "dc_a", "vox": "dc_b"}   # replaces the one
        self-closing BUILT-IN prefab <instance> on the matched line with the
        prefab's content, so the job can tag a stock vehicle: a <group> at the
        instance's pos and rot holding the children of the prefab's first
        top-level element (A17; that element's own pos is ignored, as the
        game places instances), with the tags added to its first <body> and to
        that body's first <vox>. Read at build time, so the prefab stays out of
        the repository. Assumption A120 (docs/assumptions/job-marinaboatdoor.md).
        For a circuit use "vehicle": "dc_car" in place of "body" and "vox"
        to mark the prefab's sole vehicle.

Remove the stock controllers that conflict with the career (sandbox.lua, the
map's main.lua, alarms, ammo pickups and deathmatch spawns in the
"multiplayer" group), then append the arrival spawn point, the job layer
instance and the career controller:
    <script file="MOD/scripts/career.lua" param0="scene=<contract id>"/>

Usage:
    python3 tools/career_scene.py                 # every scene whose map is imported
    python3 tools/career_scene.py --import        # import missing maps first
    python3 tools/career_scene.py beach.xml ...   # selected scenes
    python3 tools/career_scene.py --check         # verify the specs still apply, write nothing
"""

import glob
import importlib.util
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import import_map  # noqa: E402
import tdlua  # noqa: E402

ROOT = tdlua.ROOT
SPECS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes")


class SpecError(Exception):
    pass


def load_specs():
    if SPECS not in sys.path:
        sys.path.insert(0, SPECS)  # shared spec helpers such as _finds.py
    specs = {}
    for path in sorted(glob.glob(os.path.join(SPECS, "*.py"))):
        name = os.path.splitext(os.path.basename(path))[0]
        if name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("scene_" + name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        scene = dict(module.SCENE)
        scene.setdefault("namespace", scene["map"])
        scene["spec"] = os.path.relpath(path, ROOT)
        if scene["file"] in specs:
            raise SpecError("two specs write " + scene["file"])
        specs[scene["file"]] = scene
    return specs


def matches(lines, pattern):
    regex = re.compile(pattern)
    return [index for index, line in enumerate(lines) if regex.search(line)]


def expect(found, count, edit):
    if count == "all":
        if not found:
            raise SpecError("no line matches %r" % (edit,))
    elif len(found) != count:
        raise SpecError("expected %s match(es), found %d: %r" % (count, len(found), edit))


def block_end(lines, start):
    """Index of the line closing the element opened on lines[start]."""
    line = lines[start]
    tag = re.match(r"\s*<([A-Za-z_][\w-]*)", line)
    if not tag:
        raise SpecError("no element opens on line %d: %s" % (start + 1, line.strip()))
    if line.rstrip().endswith("/>"):
        return start
    indent = line[: len(line) - len(line.lstrip())]
    closing = indent + "</" + tag.group(1) + ">"
    for end in range(start + 1, len(lines)):
        if lines[end].rstrip() == closing:
            return end
    raise SpecError("unclosed <%s> on line %d" % (tag.group(1), start + 1))


SHAPE_LINE = re.compile(r"^\s*<(voxbox|vox|voxagon)\b")


def add_tags(line, tags):
    """The element opening on this line with the tags added (none repeated)."""
    opening = re.match(r"(\s*<[A-Za-z_][\w-]*)", line)
    if not opening:
        raise SpecError("no element opens on line: %s" % line.strip())
    existing = re.search(r'\btags="([^"]*)"', line)
    if existing:
        have = existing.group(1).split()
        merged = " ".join(have + [t for t in tags.split() if t not in have])
        return line[:existing.start(1)] + merged + line[existing.end(1):]
    return opening.group(1) + ' tags="%s"' % tags + line[opening.end(1):]


def in_compound(lines, index):
    """Whether lines[index] sits inside a <compound>, found from indentation. A tag
    there is not findable in game (A61)."""
    def indent(line):
        return len(line) - len(line.lstrip())
    level = indent(lines[index])
    for i in range(index - 1, -1, -1):
        line = lines[i]
        if line.strip() and indent(line) < level:
            level = indent(line)
            if re.match(r"\s*<compound\b", line) and not line.rstrip().endswith("/>"):
                return True
    return False


def tag_line(lines, index, tags):
    if in_compound(lines, index):
        raise SpecError("line %d is inside a <compound>, where tags are not findable (A61): %s"
                        % (index + 1, lines[index].strip()))
    return add_tags(lines[index], tags)


def ancestors(lines, index):
    """The opening lines of the elements enclosing lines[index], innermost first,
    found from indentation."""
    def indent(line):
        return len(line) - len(line.lstrip())
    level = indent(lines[index])
    found = []
    for i in range(index - 1, -1, -1):
        line = lines[i]
        if line.strip() and indent(line) < level:
            level = indent(line)
            found.append(line)
    return found


def wrap_cargo(lines, index, edit):
    line = lines[index]
    if not re.fullmatch(r'\s*<vox\s+[^>]+>\s*', line) or 'prop="true"' not in line:
        raise SpecError("cargo must be a loose vox on line %d" % (index + 1))
    end = block_end(lines, index)
    children = lines[index + 1:end]
    if len(children) != edit.get("joints", 0) or any(
            not re.fullmatch(r'\s*<joint\s+[^>]+/>\s*', child) for child in children):
        raise SpecError("unexpected cargo attachments on line %d" % (index + 1))
    if any(re.match(r"\s*<(body|compound)\b", parent) for parent in ancestors(lines, index)):
        raise SpecError("cargo already belongs to a body or compound on line %d" % (index + 1))
    body, core = edit["body"], edit["core"]
    if body == core or not all(re.fullmatch(r"dc_[a-z0-9_]+", tag) for tag in (body, core)):
        raise SpecError("cargo needs distinct body and core tags")
    indent = line[:len(line) - len(line.lstrip())]
    transform = r'\s+(?:pos|rot)="[^"]*"'
    pose = "".join(re.findall(transform, line))
    shape = re.sub(transform, "", line).replace('prop="true"', 'prop="false"')
    wrapped = [f'{indent}<body tags="{body}" dynamic="true"{pose}>', "\t" + add_tags(shape, core)]
    wrapped.extend("\t" + child for child in lines[index + 1:end + 1])
    wrapped.append(indent + "</body>")
    return lines[:index] + wrapped + lines[end + 1:]


def wrap_find(lines, index, edit):
    line = lines[index]
    if not re.match(r"\s*<vox\b", line) or 'prop="true"' not in line:
        raise SpecError("a find must be a loose prop vox (prop=\"true\"): line %d" % (index + 1))
    for parent in ancestors(lines, index):
        if re.match(r"\s*<(body|compound)\b", parent):
            raise SpecError("the find on line %d is inside a <body> or <compound>" % (index + 1))
    end = block_end(lines, index)
    for inner in lines[index + 1:end]:
        if re.match(r"\s*<(joint|vox|voxbox|body)\b", inner):
            raise SpecError("the find on line %d holds a joint or another shape" % (index + 1))
    if not re.fullmatch(r"[a-z0-9_]+", edit["id"]) or not isinstance(edit["value"], int) or edit["value"] <= 0:
        raise SpecError("bad find id or value: %r" % (edit,))
    if '"' in edit["name"] or "<" in edit["name"]:
        raise SpecError("bad find name: %r" % (edit,))
    indent = line[: len(line) - len(line.lstrip())]
    vox = re.sub(r'\s+desc="[^"]*"', "", line).replace('prop="true"', 'prop="false"')
    opening = indent + '<body tags="valuable=%s value=%d" dynamic="true" desc="%s">' % (
        edit["id"], edit["value"], edit["name"])
    return lines[:index] + [opening, vox] + lines[index + 1:end + 1] + [indent + "</body>"] + lines[end + 1:]


def inline_prefab(lines, index, edit):
    import xml.etree.ElementTree as ET
    line = lines[index]
    instance = re.match(r'(\s*)<instance\b(.*)/>\s*$', line)
    if not instance:
        raise SpecError("an inline must be a self-closing <instance>: line %d" % (index + 1))
    attributes = dict(re.findall(r'(\w+)="([^"]*)"', instance.group(2)))
    source = attributes.get("file", "")
    if not source.startswith("BUILT-IN/prefab/"):
        raise SpecError("an inline takes a BUILT-IN prefab: line %d" % (index + 1))
    path = os.path.join(tdlua.DATA, "built-in", source[len("BUILT-IN/"):])
    if not os.path.isfile(path):
        raise SpecError("prefab not found: %s" % path)
    root = ET.parse(path).getroot()
    first = list(root)[0] if root.tag == "prefab" and len(root) else None
    if first is None:
        raise SpecError("empty prefab: %s" % source)
    if "vehicle" in edit:
        vehicles = first.findall(".//vehicle")
        if len(vehicles) != 1 or "body" in edit or "vox" in edit:
            raise SpecError("expected one vehicle and a vehicle-only tag edit for %s" % source)
        targets = [(vehicles[0], edit["vehicle"])]
    else:
        bodies = first.findall(".//body")
        if not bodies or bodies[0].find("vox") is None:
            raise SpecError("the prefab %s has no <body> with a <vox>" % source)
        targets = [(bodies[0], edit["body"]), (bodies[0].find("vox"), edit["vox"])]
    for element, tags in targets:
        have = (element.get("tags") or "").split()
        element.set("tags", " ".join(have + [t for t in tags.split() if t not in have]))
    indent = instance.group(1)
    opening = indent + '<group name="inline=%s"' % source
    for key in ("pos", "rot"):
        if key in attributes:
            opening += ' %s="%s"' % (key, attributes[key])
    out = [opening + ">"]
    for child in first:
        ET.indent(child, space="\t", level=0)
        text = ET.tostring(child, encoding="unicode").rstrip()
        out.extend(indent + "\t" + part for part in text.split("\n"))
    out.append(indent + "</group>")
    return lines[:index] + out + lines[index + 1:]


def apply_edit(lines, edit):
    if "remove_line" in edit:
        found = matches(lines, edit["remove_line"])
        expect(found, edit.get("count", 1), edit)
        return [line for index, line in enumerate(lines) if index not in set(found)]
    if "remove_block" in edit:
        found = matches(lines, edit["remove_block"])
        expect(found, edit.get("count", 1), edit)
        removed = set()
        for start in found:
            if start not in removed:
                removed.update(range(start, block_end(lines, start) + 1))
        return [line for index, line in enumerate(lines) if index not in removed]
    if "replace" in edit:
        found = matches(lines, edit["replace"])
        expect(found, edit.get("count", 1), edit)
        result = list(lines)
        for index in found:
            result[index] = re.sub(edit["replace"], edit["with"], result[index])
        return result
    if "insert_before" in edit:
        found = matches(lines, edit["insert_before"])
        expect(found, 1, edit)
        at = found[0] + edit.get("offset", 0)
        return lines[:at] + list(edit["lines"]) + lines[at:]
    if "tag" in edit:
        found = matches(lines, edit["tag"])
        expect(found, edit.get("count", 1), edit)
        result = list(lines)
        for start in found:
            if not edit.get("shapes"):
                result[start] = tag_line(result, start, edit["tags"])
                continue
            shapes = [i for i in range(start, block_end(lines, start) + 1)
                      if SHAPE_LINE.match(lines[i]) and not in_compound(lines, i)]
            if not shapes:
                raise SpecError("no taggable voxbox, vox or voxagon (outside a <compound>) in the block "
                                "on line %d: %r" % (start + 1, edit))
            for index in shapes:
                result[index] = tag_line(result, index, edit["tags"])
        return result
    if "cargo" in edit:
        found = matches(lines, edit["cargo"])
        if "parent" in edit:
            found = [i for i in found if re.search(edit["parent"], next(iter(ancestors(lines, i)), ""))]
        expect(found, 1, edit)
        return wrap_cargo(lines, found[0], edit)
    if "find" in edit:
        found = matches(lines, edit["find"])
        expect(found, 1, edit)
        return wrap_find(lines, found[0], edit)
    if "inline" in edit:
        found = matches(lines, edit["inline"])
        expect(found, 1, edit)
        return inline_prefab(lines, found[0], edit)
    if "append" in edit:
        found = matches(lines, r"^</scene>\s*$")
        expect(found, 1, edit)
        return lines[:found[0]] + ["\t" + line for line in edit["append"]] + lines[found[0]:]
    raise SpecError("unknown edit %r" % (edit,))


def build(scene, write=True):
    source = os.path.join(ROOT, "maps", scene["namespace"], "main.xml")
    if not os.path.isfile(source):
        raise SpecError("map not imported: run with --import (maps/%s)" % scene["namespace"])
    with open(source, encoding="utf-8", newline="") as handle:
        text = handle.read()
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(newline)
    for edit in scene["edits"]:
        lines = apply_edit(lines, edit)
    if write:
        with open(os.path.join(ROOT, scene["file"]), "w", encoding="utf-8", newline="") as handle:
            handle.write(newline.join(lines))
    return lines


def main(args):
    do_import = "--import" in args
    check_only = "--check" in args
    names = [a for a in args if not a.startswith("--")]
    specs = load_specs()
    unknown = [n for n in names if n not in specs]
    if unknown:
        sys.exit("No spec for %s (specs: %s)" % (", ".join(unknown), ", ".join(sorted(specs))))
    failed = 0
    for name in names or sorted(specs):
        scene = specs[name]
        imported = os.path.isfile(os.path.join(ROOT, "maps", scene["namespace"], "main.xml"))
        if not imported and do_import:
            missing = import_map.import_map(scene["map"], scene["namespace"])
            if missing:
                print("  %s: %d missing reference(s) in the official map" % (scene["map"], len(missing)))
            imported = True
        if not imported:
            print("skip %s: maps/%s not imported (use --import)" % (name, scene["namespace"]))
            continue
        try:
            build(scene, write=not check_only)
            print(("ok   " if check_only else "Wrote ") + name + "  (" + scene["spec"] + ")")
        except SpecError as error:
            failed += 1
            print("FAIL %s (%s): %s" % (name, scene["spec"], error))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
