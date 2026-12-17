"""Scene spec edits (tools/career_scene.py) on a few lines, without a map."""

import career_scene
from harness import check

LINES = [
    '\t<group name="bus stop" pos="0 0 0">',
    '\t\t<voxbox name="pad" size="10 2 10"/>',
    '\t\t<voxbox name="roof" prop="true" tags="old" size="4 1 8">',
    '\t\t\t<joint pos="0 0 0"/>',
    '\t\t</voxbox>',
    '\t\t<vox file="MOD/a.vox" prop="true"/>',
    '\t</group>',
    '\t<voxbox name="road" size="1 1 1"/>',
    '\t<group name="sign">',
    '\t\t<compound pos="0 1 0">',
    '\t\t\t<voxbox name="plate" size="1 1 1"/>',
    '\t\t</compound>',
    '\t</group>',
]


def edited(edit):
    try:
        return career_scene.apply_edit(LINES, edit)
    except career_scene.SpecError as error:
        return error


def run():
    cargo = {"cargo": 'object="amp"', "body": "dc_amp", "core": "dc_amp_core"}
    amp = '\t<vox pos="-2.48029 0.60001 0.85746" rot="0 -5.4 0" prop="true" tags="old" object="amp"/>'
    lines = career_scene.apply_edit(["<group>", amp, "</group>"], cargo)
    check(lines[1:4] == [
        '\t<body tags="dc_amp" dynamic="true" pos="-2.48029 0.60001 0.85746" rot="0 -5.4 0">',
        '\t\t<vox prop="false" tags="old dc_amp_core" object="amp"/>',
        '\t</body>'], "cargo inherits the stock pose once and keeps its core at local origin")
    jointed = [amp.replace("/>", ">"), '\t\t<joint pos="1 0 0"/>', "\t</vox>"]
    pallets = ['<group name="west">', amp, '</group>', '<group name="east">', amp, '</group>']
    chosen = career_scene.apply_edit(pallets, dict(cargo, parent='name="east"'))
    check(chosen[:4] == pallets[:4] and 'tags="dc_amp"' in chosen[4],
          "a parent selector identifies exactly one of two identical loads")
    lines = career_scene.apply_edit(jointed, dict(cargo, joints=1))
    check(lines[2:4] == ['\t\t\t<joint pos="1 0 0"/>', "\t\t</vox>"],
          "a declared joint stays in the cargo core's local frame")
    for source in ([amp, amp], ["<body>", amp, "</body>"], jointed):
        try:
            career_scene.apply_edit(source, cargo)
        except career_scene.SpecError:
            check(True, "ambiguous, nested or joint-capable cargo rejected")
        else:
            check(False, "unsafe cargo accepted")

    lines = edited({"tag": r'name="pad"', "tags": "dc_pad"})
    check(lines[1] == '\t\t<voxbox tags="dc_pad" name="pad" size="10 2 10"/>', "tag adds a tags attribute")
    lines = edited({"tag": r'name="roof"', "tags": "dc_roof old"})
    check(lines[2] == '\t\t<voxbox name="roof" prop="true" tags="old dc_roof" size="4 1 8">',
          "tag keeps existing tags and repeats none")
    lines = edited({"tag": r'name="bus stop"', "tags": "dc_shelter", "shapes": True})
    tagged = [i for i, line in enumerate(lines) if "dc_shelter" in line]
    check(tagged == [1, 2, 5], "shapes: every voxbox and vox in the block, not the group, joint or what follows")
    check(isinstance(edited({"tag": r'name="nothing"', "tags": "x"}), career_scene.SpecError),
          "tag fails loudly when nothing matches")
    check(isinstance(edited({"tag": r'<joint', "tags": "x", "shapes": True}), career_scene.SpecError),
          "shapes fails when the block holds no shape")
    check(isinstance(edited({"tag": r'name="plate"', "tags": "x"}), career_scene.SpecError),
          "tag refuses a shape inside a compound (A61)")
    check(isinstance(edited({"tag": r'name="sign"', "tags": "x", "shapes": True}), career_scene.SpecError),
          "shapes fails when every shape in the block sits in a compound (A61)")
    shelter = ['\t<group name="bus stop">',
               '\t\t<voxbox name="roof" prop="true"/>',
               '\t\t<compound>',
               '\t\t\t<voxbox name="letter"/>',
               '\t\t</compound>',
               '\t\t<voxbox name="post" prop="true"/>',
               '\t</group>']
    lines = career_scene.apply_edit(shelter, {"tag": r'name="bus stop"', "tags": "dc_s", "shapes": True})
    check([i for i, line in enumerate(lines) if "dc_s" in line] == [1, 5],
          "shapes skips a compound's members inside the block")
    lines = edited({"tag": r'name="road"', "tags": "dc_road"})
    check("dc_road" in lines[7], "a shape after a closed compound elsewhere is fine")

    import import_map
    mixed = r'<instance file="MOD/assets/prefab\orange_tube_light.xml" name="keep\this"/>'
    normalized = import_map.normalize_xml_paths(mixed)
    check(normalized == r'<instance file="MOD/assets/prefab/orange_tube_light.xml" name="keep\this"/>'
          and import_map.REFERENCE.findall(normalized) == ["assets/prefab/orange_tube_light.xml"],
          "mixed Quilez separators are normalized before asset discovery")
