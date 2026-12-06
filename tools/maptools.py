#!/usr/bin/env python3
"""Compact queries on Teardown maps, job layers and .vox files. Read-only.

MAP is an official map folder (leechemicals, evertidesmall, ...), a scene or
layer .xml in the mod folder, or any .xml path. See tools/MAPTOOLS.md.
"""

import argparse
import collections
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_scene  # noqa: E402
import map_vox  # noqa: E402

DEFAULT_LIMIT = 50
WIDTH = 170
# Left out of box listings unless --type or --all-types asks for them.
HIDDEN = {"group", "compound", "body", "script", "light", "joint", "rope", "wheel", "rig", "boundary"}
SOLID = {"voxbox": "#", "voxagon": "#", "vox": "s"}


class Usage(Exception):
    pass


def num(value):
    text = "%.2f" % value
    text = text.rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def describe(node, path=True):
    parts = ["#%d" % node.id, node.type, node.label]
    if node.tags:
        parts.append("[%s]" % " ".join(node.tags))
    parts.append("@(%s)" % " ".join(num(v) for v in node.pos))
    if node.tilted:
        parts.append("tilted")
    elif round(node.yaw) % 360:
        parts.append("yaw=%d" % round(node.yaw))
    if node.box:
        low, high = node.box
        parts.append(" ".join("%s %s..%s" % (axis, num(low[i]), num(high[i])) for i, axis in enumerate("xyz")))
    file = node.get("file") or node.get("brush")
    if file:
        part = os.path.basename(file)
        if node.get("object"):
            part += ":" + node.get("object")
        parts.append(part)
    elif node.get("template") or node.get("material"):
        parts.append(node.get("template") or node.get("material"))
    for key in ("scale", "param0"):
        if node.get(key):
            parts.append("%s=%s" % (key, node.get(key)))
    if node.get("prop") == "true":
        parts.append("prop")
    if path:
        names = [a.label for a in node.ancestors() if a.label != "-"][:2]
        if names:
            parts.append("< " + " < ".join(names))
    return " ".join(parts)


def emit(header, body, args, unit="results"):
    """Print at most args.limit lines in total (0: everything)."""
    limit = args.limit
    shown = body
    if limit and len(header) + len(body) > limit:
        shown = body[:max(limit - len(header) - 1, 1)]
    for line in header + shown:
        print(line if args.wide or len(line) <= WIDTH else line[:WIDTH - 3] + "...")
    if len(shown) < len(body):
        print("... %d more %s: narrow the query, or --limit N (--limit 0 for all)" % (len(body) - len(shown), unit))


def open_scene(args):
    scene = map_scene.Scene(map_scene.resolve_map(args.map), args.layer_frame)
    header = []
    if scene.has_root_transform:
        root = "<scene> pos=(%s) rot=(%s)" % (" ".join(map(num, scene.root_pos)), " ".join(map(num, scene.root_rot)))
        header.append("layer-frame coordinates: %s left out" % root if args.layer_frame else
                      "world coordinates: %s applied (--layer-frame for job-layer coordinates)" % root)
    return scene, header


def compile_pattern(text):
    try:
        return re.compile(text, re.I)
    except re.error as error:
        raise Usage("bad pattern %r: %s" % (text, error))


def search(scene, pattern=None, tag=None, file=None, types=None):
    pattern = compile_pattern(pattern) if pattern else None
    file = compile_pattern(file) if file else None
    key, equals, value = (tag or "").partition("=")
    found = []
    for node in scene.nodes:
        if types and node.type not in types:
            continue
        if pattern and not any(pattern.search(t) for t in [node.get("name"), node.get("object")] + node.tags if t):
            continue
        if tag:
            tags = {t.partition("=")[0]: t.partition("=")[2] for t in node.tags}
            if key not in tags or (equals and tags[key] != value):
                continue
        if file and not any(file.search(node.get(a)) for a in ("file", "brush", "object") if node.get(a)):
            continue
        found.append(node)
    return found


def counts(nodes):
    return ", ".join("%s %d" % item for item in collections.Counter(n.type for n in nodes).most_common())


def command_find(args):
    if not (args.pattern or args.tag or args.file or args.type):
        raise Usage("find needs a PATTERN, --tag, --file or --type")
    scene, header = open_scene(args)
    found = search(scene, args.pattern, args.tag, args.file, args.type)
    header.append("%d matches%s" % (len(found), " (%s)" % counts(found) if found else ""))
    emit(header, [describe(n) for n in found], args, "matches")


def command_tree(args):
    scene, header = open_scene(args)
    roots, depth = scene.top, 0
    if args.node:
        if re.fullmatch(r"#?\d+", args.node):
            roots = [scene.node(int(args.node.lstrip("#")))]
        else:
            roots = search(scene, args.node)
            if not roots:
                raise Usage("no node matches %r" % args.node)
            if len(roots) > 1:
                header.append("%d nodes match %r; run tree with one #id:" % (len(roots), args.node))
                emit(header, [describe(n) for n in roots], args, "matches")
                return
        header.append(describe(roots[0]))
        roots, depth = roots[0].children, 1

    lines = []

    def walk(node, level):
        line = "  " * level + describe(node, path=False)
        below = sum(1 for _ in node.descendants())
        if below and level - depth + 1 >= args.depth:
            lines.append(line + " (+%d below)" % below)
            return
        lines.append(line)
        for child in node.children:
            walk(child, level + 1)

    for node in roots:
        walk(node, depth)
    emit(header, lines, args, "lines")


def bounds_of(args):
    x0, x1, z0, z1 = args.x0, args.x1, args.z0, args.z1
    y0, y1 = args.y if args.y else (-math.inf, math.inf)
    return ((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)))


def contains(area, point):
    return all(area[0][i] <= point[i] <= area[1][i] for i in range(3))


def overlaps(area, box):
    for i in range(3):
        if box[1][i] - box[0][i] < 1e-6:
            if not area[0][i] <= box[0][i] <= area[1][i]:
                return False
        elif box[1][i] <= area[0][i] + 1e-6 or box[0][i] >= area[1][i] - 1e-6:
            return False
    return True


def in_area(scene, area, types=None, all_types=False, origin_only=False):
    """(nodes with their origin in the area, nodes that only reach into it)."""
    inside, reaching = [], []
    for node in scene.nodes:
        if types:
            if node.type not in types:
                continue
        elif not all_types and (node.type in HIDDEN or (node.parent is not None and node.parent.type == "rope")):
            continue
        if contains(area, node.pos):
            inside.append(node)
        elif not origin_only and node.box and overlaps(area, node.box):
            reaching.append(node)
    return inside, reaching


def command_box(args):
    scene, header = open_scene(args)
    inside, reaching = in_area(scene, bounds_of(args), args.type, args.all_types, args.origin)
    found = inside + reaching
    header.append("%d objects%s; %d with origin inside (listed first), %d reach in"
                  % (len(found), " (%s)" % counts(found) if found else "", len(inside), len(reaching)))
    emit(header, [describe(n) for n in found], args, "objects")


def command_plan(args):
    scene, header = open_scene(args)
    area = bounds_of(args)
    width, depth = area[1][0] - area[0][0], area[1][2] - area[0][2]
    if width <= 0 or depth <= 0:
        raise Usage("the area is empty")
    rows_allowed = (args.limit - len(header) - 2) if args.limit else 200
    step = args.step or max(0.25, math.ceil(max(width / 100, depth / max(rows_allowed, 1)) * 4 - 1e-6) / 4)
    columns, rows = math.ceil(width / step - 1e-6), math.ceil(depth / step - 1e-6)
    if columns * rows > 200000:
        raise Usage("%d x %d cells: use a larger --step" % (columns, rows))
    solids, skipped = [], 0
    for node in scene.nodes:
        if node.type not in SOLID:
            continue
        if node.box is None:
            skipped += contains(area, node.pos)
        elif overlaps(area, node.box) and node.box[1][1] - node.box[0][1] >= args.thin:
            solids.append((node.box, "p" if node.get("prop") == "true" else SOLID[node.type]))
    solids.sort(key=lambda item: "#sp".index(item[1]))  # later characters win
    grid = [["."] * columns for _ in range(rows)]
    for (low, high), mark in solids:
        for row in range(rows):
            if low[2] <= area[0][2] + (row + 0.5) * step <= high[2]:
                for column in range(columns):
                    if low[0] <= area[0][0] + (column + 0.5) * step <= high[0]:
                        grid[row][column] = mark
    header.append("x %s..%s left to right, z %s..%s top to bottom, %s m per cell"
                  % (num(area[0][0]), num(area[1][0]), num(area[0][2]), num(area[1][2]), num(step)))
    header.append("# voxbox/voxagon  s vox  p prop  (bounding boxes; slabs under %s m high left out%s)"
                  % (num(args.thin), "; %d unbounded objects not drawn" % skipped if skipped else ""))
    args.wide = True
    emit(header, ["%8.2f %s" % (area[0][2] + (row + 0.5) * step, "".join(grid[row])) for row in range(rows)],
         args, "rows")


def command_vox(args):
    if os.path.isfile(args.file):
        path = os.path.abspath(args.file)
    else:
        base = map_scene.resolve_map(args.map) if args.map else os.path.join(map_scene.tdlua.ROOT, "main.xml")
        path = map_scene.resolve_asset(args.file, base)
    if not path:
        raise Usage("no file %r (for MOD/ paths of an official map add --map NAME)" % args.file)
    objects = map_vox.load(path).objects()
    if args.match:
        pattern = compile_pattern(args.match)
        objects = [o for o in objects if pattern.search(o[0])]
    header = ["%s: %d objects (size in metres, Teardown x y z)" % (os.path.basename(path), len(objects))]
    emit(header, ["%-32s %s x %s x %s  voxels=%s" % (name, num(size[0]), num(size[1]), num(size[2]),
                                                    "?" if count is None else count)
                  for name, size, count in objects], args, "objects")


def shape_voxels(node, xml_path):
    """(voxels, exact) of one voxbox or vox. A voxbox is full. A vox counts its stored
    voxels, or its bounding box when the model is compressed. Other shapes count their
    bounding box."""
    if node.type == "voxbox":
        size = map_scene.numbers(node.get("size"))
        return (int(size[0] * size[1] * size[2]), True) if len(size) == 3 else (0, False)
    if node.type == "vox" and node.get("file"):
        path = map_scene.resolve_asset(node.get("file"), xml_path)
        if path:
            try:
                count = map_vox.load(path).voxels(node.get("object") or None)
            except (ValueError, KeyError, IndexError, OSError):
                count = None
            if count is not None:
                return count, True
    if node.box:
        low, high = node.box
        return int(round((high[0] - low[0]) * (high[1] - low[1]) * (high[2] - low[2]) * 1000)), False
    return 0, False


def is_dynamic(node):
    """A prop, or a shape inside a prop shape or a <body dynamic="true">."""
    for each in [node] + list(node.ancestors()):
        if each.get("prop") == "true" or (each.type == "body" and each.get("dynamic") == "true"):
            return True
    return False


def frame_text(node):
    if node.tilted:
        return "tilted: the frame is not level"
    yaw = round(node.yaw) % 360
    if min(yaw % 90, 90 - yaw % 90) <= 1:
        return "yaw %d: square to the world axes" % yaw
    return "yaw %d: NOT square to the world axes (box triggers and footprint grids assume square)" % yaw


def audit_lines(scene, node):
    """What a landmark is made of: its frame, static and prop voxels, joints, largest props."""
    shapes = [n for n in node.descendants() if n.type in ("voxbox", "vox", "voxagon")]
    if node.type in ("voxbox", "vox", "voxagon"):
        shapes.insert(0, node)
    joints = sum(1 for n in node.descendants() if n.type == "joint")
    totals = {True: [0, 0], False: [0, 0]}  # dynamic -> [voxels, shapes]
    approximate = 0
    props = []
    for shape in shapes:
        count, exact = shape_voxels(shape, scene.path)
        approximate += 0 if exact else 1
        dynamic = is_dynamic(shape)
        totals[dynamic][0] += count
        totals[dynamic][1] += 1
        if dynamic:
            jointed = any(c.type == "joint" for c in shape.children)
            props.append((count, shape, jointed))
    voxels = totals[True][0] + totals[False][0]
    share = 100.0 * totals[False][0] / voxels if voxels else 0.0
    lines = [describe(node),
             "  frame   " + frame_text(node),
             "  static  %d shapes, %d voxels (%.0f%%)" % (totals[False][1], totals[False][0], share),
             "  props   %d shapes, %d voxels (%.0f%%), %d joints" % (
                 totals[True][1], totals[True][0], 100 - share if voxels else 0.0, joints)]
    if approximate:
        lines.append("  approx  %d shapes counted by bounding box (compressed .vox or voxagon)" % approximate)
    props.sort(key=lambda p: -p[0])
    for count, shape, jointed in props[:5]:
        lines.append("  prop    %6d voxels%s  %s" % (count, " jointed" if jointed else "", describe(shape, path=False)))
    if len(props) > 5:
        small = sum(1 for p in props[5:] if p[0] < 500)
        lines.append("  prop    ... %d more (%d under 500 voxels)" % (len(props) - 5, small))
    return lines


def command_audit(args):
    scene, header = open_scene(args)
    if args.node.startswith("#"):
        found = [scene.node(int(args.node[1:]))]
    else:
        found = search(scene, args.node)
        found = [n for n in found if not any(a in found for a in n.ancestors())]  # outermost matches
    if not found:
        raise LookupError("nothing matches %r" % args.node)
    header.append("%d landmark(s); voxbox voxels are full boxes, vox voxels are stored counts" % len(found))
    body = []
    for node in found:
        body.extend(audit_lines(scene, node))
    emit(header, body, args, "lines")


def build_parser():
    output = argparse.ArgumentParser(add_help=False)
    output.add_argument("--limit", type=int, default=DEFAULT_LIMIT,
                        help="most lines to print (default %d, 0: no cap)" % DEFAULT_LIMIT)
    output.add_argument("--wide", action="store_true", help="do not cut long lines")
    common = argparse.ArgumentParser(add_help=False, parents=[output])
    common.add_argument("map", metavar="MAP", help="official map folder or .xml file")
    common.add_argument("--layer-frame", action="store_true",
                        help="leave out the root <scene> pos/rot: coordinates as authored in job layers")
    types = argparse.ArgumentParser(add_help=False)
    types.add_argument("--type", action="append", metavar="TAG",
                       help="only this element type (voxbox, vox, trigger, location...); repeatable")
    area = argparse.ArgumentParser(add_help=False)
    for name in ("x0", "x1", "z0", "z1"):
        area.add_argument(name, type=float, metavar=name.upper())
    area.add_argument("--y", type=float, nargs=2, metavar=("Y0", "Y1"), help="height band (default: all)")

    parser = argparse.ArgumentParser(prog="maptools.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog="maptools.py COMMAND --help for a command's options.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    find = commands.add_parser("find", parents=[common, types], help="nodes by name, tag, file or type")
    find.add_argument("pattern", nargs="?", metavar="PATTERN",
                      help="regex (any case) matched against name, object and tags")
    find.add_argument("--tag", metavar="KEY[=VALUE]", help="exact tag")
    find.add_argument("--file", metavar="PATTERN", help="regex matched against file, brush and object")
    find.set_defaults(run=command_find)

    tree = commands.add_parser("tree", parents=[common], help="a node's subtree")
    tree.add_argument("node", nargs="?", metavar="NODE",
                      help="#id from another command, or a pattern (default: the whole file)")
    tree.add_argument("--depth", type=int, default=2, help="levels to open (default 2)")
    tree.set_defaults(run=command_tree)

    box = commands.add_parser("box", parents=[common, area, types], help="objects in a box, world coordinates")
    box.add_argument("--origin", action="store_true", help="only objects whose origin is inside")
    box.add_argument("--all-types", action="store_true",
                     help="also list " + ", ".join(sorted(HIDDEN)) + " and rope ends")
    box.set_defaults(run=command_box)

    plan = commands.add_parser("plan", parents=[common, area], help="top-down character map of an area")
    plan.add_argument("--step", type=float, help="cell size in metres (default: fits the line cap)")
    plan.add_argument("--thin", type=float, default=0.25, help="leave out slabs lower than this (default 0.25)")
    plan.set_defaults(run=command_plan)

    audit = commands.add_parser("audit", parents=[common],
                                help="what a landmark is made of: frame, static and prop voxels, joints")
    audit.add_argument("node", metavar="NODE", help="#id from another command, or a pattern (outermost matches)")
    audit.set_defaults(run=command_audit)

    vox = commands.add_parser("vox", parents=[output], help="named objects and sizes of a .vox file")
    vox.add_argument("file", metavar="FILE", help="path, BUILT-IN/... or MOD/... reference")
    vox.add_argument("--match", metavar="PATTERN", help="only object names matching this regex")
    vox.add_argument("--map", help="the map whose MOD/ folder FILE is in")
    vox.set_defaults(run=command_vox)
    return parser


def parse_args(argv):
    parser = build_parser()
    args, extra = parser.parse_known_args(argv)
    # argparse gives up on an optional positional when an option precedes it.
    for name in ("pattern", "node"):
        if len(extra) == 1 and getattr(args, name, "") is None and not extra[0].startswith("-"):
            setattr(args, name, extra.pop())
    if extra:
        parser.error("unrecognized arguments: " + " ".join(extra))
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        args.run(args)
    except (Usage, LookupError, ValueError, OSError, map_scene.ET.ParseError) as error:
        print("maptools: %s" % error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
