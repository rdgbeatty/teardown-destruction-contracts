"""The map query tools (tools/maptools.py), on a small generated scene and .vox."""

import contextlib
import io
import os
import struct
import tempfile

import map_scene
import map_vox
import maptools
from harness import check

# Root rotation as in probe A55: authored (3 1 5) lands at (-3 1 -5).
SCENE = """<scene rot="0 180 0">
    <group name="shed" pos="10 0 0">
        <voxbox name="wall" tags="target=2" pos="0 0 0" size="20 10 2"/>
        <voxbox name="turned" pos="0 0 5" rot="0 90 0" size="20 10 2"/>
        <vox name="crate" pos="1 0 2" prop="true" file="MOD/box.vox" object="crate" scale="2"/>
        <vox name="typo" pos="0 0 0" rot="- 180" file="MOD/missing.vox"/>
        <trigger tags="zone" pos="1 0 1" type="box" size="2 3 4"/>
        <rope><location pos="0 5 0"/></rope>
    </group>
    <location tags="probe" pos="3 1 5"/>
</scene>
"""


# A shelter at an odd angle: a static pad, a jointed prop post with a pane inside
# it, a prop crate and a dynamic body.
AUDIT_SCENE = """<scene>
    <group name="shelter" pos="0 0 0" rot="0 30 0">
        <voxbox name="pad" pos="0 0 0" size="10 2 10"/>
        <voxbox name="post" pos="0 0.2 0" prop="true" size="2 10 2">
            <joint pos="0.1 0 0.1"/>
            <voxbox name="pane" pos="0 0 0" size="1 5 1"/>
        </voxbox>
        <vox name="crate" pos="0.5 0.2 0.5" prop="true" file="MOD/box.vox" object="crate"/>
        <body dynamic="true"><voxbox name="bin" pos="0.5 0.2 0" size="2 2 2"/></body>
    </group>
    <group name="square" rot="0 90 0"><voxbox name="slab" size="1 1 1"/></group>
</scene>
"""


def chunk(name, body):
    return name + struct.pack("<ii", len(body), 0) + body


def text(value):
    return struct.pack("<i", len(value)) + value.encode()


def pairs(**values):
    return struct.pack("<i", len(values)) + b"".join(text(k) + text(v) for k, v in values.items())


def vox_bytes():
    """One object "crate", 4 x 6 x 8 voxels (x, y, z up), placed away from the origin."""
    chunks = (
        chunk(b"SIZE", struct.pack("<iii", 4, 6, 8))
        + chunk(b"XYZI", struct.pack("<i4B", 1, 0, 0, 0, 1))
        + chunk(b"nTRN", struct.pack("<i", 0) + pairs() + struct.pack("<iiii", 1, -1, 0, 1) + pairs())
        + chunk(b"nGRP", struct.pack("<i", 1) + pairs() + struct.pack("<ii", 1, 2))
        + chunk(b"nTRN", struct.pack("<i", 2) + pairs(_name="crate") + struct.pack("<iiii", 3, -1, 0, 1)
                + pairs(_t="30 0 4"))
        + chunk(b"nSHP", struct.pack("<i", 3) + pairs() + struct.pack("<ii", 1, 0) + pairs()))
    return b"VOX " + struct.pack("<i", 150) + b"MAIN" + struct.pack("<ii", 0, len(chunks)) + chunks


def close(box, low, high):
    return box is not None and all(abs(a - b) < 1e-6 for a, b in zip(box[0] + box[1], low + high))


def query(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = maptools.main(list(args))
    return code, out.getvalue().splitlines(), err.getvalue()


def run():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "main.xml")
        with open(path, "w") as handle:
            handle.write(SCENE)
        with open(os.path.join(folder, "box.vox"), "wb") as handle:
            handle.write(vox_bytes())
        check_vox(os.path.join(folder, "box.vox"))
        check_scene(path)
        check_commands(path)
        audit = os.path.join(folder, "audit.xml")
        with open(audit, "w") as handle:
            handle.write(AUDIT_SCENE)
        check_audit(audit)


def check_vox(path):
    vox = map_vox.load(path)
    check(close(vox.box("crate"), (-0.2, 0, -0.3), (0.2, 0.8, 0.3)),
          "a named vox object is bottom-centred, MagicaVoxel z up")
    check(close(vox.box(), (2.8, 0, -0.3), (3.2, 0.8, 0.3)), "a whole vox file keeps its scene offsets")
    check(vox.box("nothing") is None, "an unknown vox object has no box")


def check_scene(path):
    world = map_scene.Scene(path)
    layer = map_scene.Scene(path, layer_frame=True)
    by_name = {n.label: n for n in layer.nodes}
    probe = world.nodes[-1]
    check([round(v, 6) for v in probe.pos] == [-3, 1, -5], "the root <scene> rotation applies in world frame (A55)")
    check(list(layer.nodes[-1].pos) == [3, 1, 5], "--layer-frame leaves the root rotation out")
    check(close(by_name["wall"].box, (10, 0, 0), (12, 1, 0.2)), "a voxbox grows from its corner, under its group")
    check(close(by_name["turned"].box, (10, 0, 3), (10.2, 1, 5)), "a voxbox rotates about its corner")
    check(close(by_name["crate"].box, (10.6, 0, 1.4), (11.4, 1.6, 2.6)), "vox bounds use the object size and scale")
    check(by_name["typo"].box is None and round(by_name["typo"].yaw) == 180, "a missing vox and a bad rot are tolerated")
    zone = next(n for n in layer.nodes if n.type == "trigger")
    check(close(zone.box, (10, 0, -1), (12, 3, 3)), "a box trigger is centred in X/Z and grows upwards")
    check(close(by_name["shed"].box, (10, 0, -1), (12, 3, 5)), "a group takes the bounds of its content")


def check_commands(path):
    code, lines, _ = query("find", path, "--tag", "target=2")
    check(code == 0 and "1 matches (voxbox 1)" in lines and "wall [target=2]" in lines[-1],
          "find by exact tag")
    check("applied" in lines[0], "output says that the root transform was applied")
    code, lines, _ = query("find", path, "^WA", "--layer-frame")
    check(code == 0 and "@(10 0 0)" in lines[-1] and "< shed" in lines[-1], "find by name pattern, any case")

    code, lines, _ = query("find", path, "--type", "voxbox", "wall")
    check(code == 0 and "1 matches (voxbox 1)" in lines, "the pattern may follow an option")

    code, lines, _ = query("tree", path, "--layer-frame", "--depth", "1", "shed")
    check(code == 0 and any(line.startswith("  #2 voxbox wall") for line in lines)
          and any("(+1 below)" in line for line in lines), "tree lists a subtree and collapses below --depth")

    code, lines, _ = query("box", path, "9", "13", "-2", "6", "--layer-frame")
    body = "\n".join(lines)
    check(code == 0 and "wall" in body and "crate" in body and "location" not in body and " rope " not in body,
          "box lists objects, not containers or rope ends")
    code, lines, _ = query("box", path, "-13", "-9", "-6", "2")
    check(code == 0 and any("wall" in line for line in lines), "box takes world coordinates")
    code, lines, _ = query("box", path, "11", "13", "-0.5", "0.5", "--layer-frame", "--type", "voxbox")
    check(code == 0 and "0 with origin inside" in "\n".join(lines) and "wall" in lines[-1],
          "box includes objects that only reach in")
    code, lines, _ = query("box", path, "11", "13", "-0.5", "0.5", "--layer-frame", "--origin")
    check(code == 0 and lines[-1].startswith("0 objects"), "box --origin drops them")

    code, lines, _ = query("tree", path, "--depth", "9", "--limit", "4")
    check(code == 0 and len(lines) == 4 and "more lines" in lines[-1], "--limit caps the whole output")
    code, lines, _ = query("tree", path, "--depth", "9", "--limit", "0")
    check(len(lines) == 10, "--limit 0 prints everything")
    check(not any("<" in line.replace("<scene>", "") for line in lines), "no XML in the output")

    code, lines, _ = query("plan", path, "10", "12", "0", "0.2", "--layer-frame", "--step", "0.2")
    check(code == 0 and lines[-1].endswith("#" * 10), "plan draws voxbox footprints")
    code, lines, _ = query("vox", "MOD/box.vox", "--map", path, "--match", "cra")
    check(code == 0 and "crate" in lines[-1] and "0.4 x 0.8 x 0.6" in lines[-1], "vox lists object sizes")

    code, _, error = query("tree", path, "#999")
    check(code == 2 and "no node #999" in error, "a bad id is a message, not a traceback")
    code, _, error = query("find", "nosuchmap", "x")
    check(code == 2 and "no map" in error, "an unknown map names the official maps")


def check_audit(path):
    code, lines, _ = query("audit", path, "shelter")
    body = "\n".join(lines)
    check(code == 0 and "yaw 30: NOT square" in body, "audit flags a frame that is not square to the world")
    check("static  1 shapes, 200 voxels" in body, "audit counts static voxbox voxels")
    # post 40 + pane 5 (inside a prop) + crate 1 (stored count) + bin 8 (dynamic body)
    check("props   4 shapes, 54 voxels" in body and "1 joints" in body,
          "audit counts props, shapes inside props, dynamic bodies and joints")
    check(any("40 voxels jointed" in line and "post" in line for line in lines), "audit lists the largest props")
    code, lines, _ = query("audit", path, "square")
    check(code == 0 and "yaw 90: square" in "\n".join(lines), "a quarter turn is square")
    code, _, error = query("audit", path, "nothing")
    check(code == 2 and "nothing matches" in error, "audit with no match is a message")
