"""Job layer XML parser of the mocked engine (used through tools/harness.py)."""

import xml.etree.ElementTree as ET


def parse_layer(path):
    """Tagged triggers, locations, bodies and shapes from a job layer file.

    Like the engine: an <instance> prefab loads only its first top-level element
    (A17), and the children of a <compound> merge into one shape whose child
    tags are not findable (A61)."""
    entities = []

    def walk(element, offset, in_compound=False):
        position = [float(v) for v in element.get("pos", "0 0 0").split()]
        world = [offset[i] + position[i] for i in range(3)]
        tags = element.get("tags")
        if tags and not in_compound:
            entry = {"kind": element.tag, "tags": {}, "pos": world, "layer": element.get("layer")}
            for tag in tags.split():
                key, _, value = tag.partition("=")
                entry["tags"][key] = value
            if element.tag == "trigger":
                size = [float(v) for v in element.get("size").split()]
                entry["lower"] = [world[0] - size[0] / 2, world[1], world[2] - size[2] / 2]
                entry["upper"] = [world[0] + size[0] / 2, world[1] + size[1], world[2] + size[2] / 2]
            if element.tag == "voxbox":
                size = [int(v) for v in element.get("size").split()]
                entry["voxels"] = size[0] * size[1] * size[2]
            entities.append(entry)
        for child in element:
            walk(child, world if element.tag != "trigger" else offset, in_compound or element.tag == "compound")

    root = ET.parse(path).getroot()
    if root.tag == "prefab":
        children = list(root)
        if children:
            walk(children[0], [0, 0, 0])
    else:
        walk(root, [0, 0, 0])
    return entities
