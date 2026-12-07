"""Job layer XML parser of the mocked engine (used through tools/harness.py)."""

import math
import xml.etree.ElementTree as ET

from map_scene import IDENTITY, _multiply, apply, euler, vector


def quaternion(matrix):
    """(x, y, z, w) of a rotation matrix."""
    m = matrix
    trace = m[0][0] + m[1][1] + m[2][2]
    if trace > 0:
        s = math.sqrt(trace + 1.0) * 2
        return ((m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, 0.25 * s)
    if m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2
        return (0.25 * s, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s, (m[2][1] - m[1][2]) / s)
    if m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2
        return ((m[0][1] + m[1][0]) / s, 0.25 * s, (m[1][2] + m[2][1]) / s, (m[0][2] - m[2][0]) / s)
    s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2
    return ((m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, 0.25 * s, (m[1][0] - m[0][1]) / s)


def parse_layer(path):
    """Tagged triggers, locations, bodies and shapes from a job layer file.

    Like the engine: an <instance> prefab loads only its first top-level element
    (A17), and the children of a <compound> merge into one shape whose child
    tags are not findable (A61). Positions and rotations (`rot`, Euler degrees,
    as tools/map_scene.py reads them) compose through groups. A turned trigger's
    lower/upper are the world box around it, as GetTriggerBounds returns (A77);
    its `rot` (quaternion), `axes` (rotation matrix rows) and `size` let the
    mock test points against the turned box (A75)."""
    entities = []

    def walk(element, offset, matrix, in_compound=False):
        world = [offset[i] + apply(matrix, vector(element.get("pos")))[i] for i in range(3)]
        here = _multiply(matrix, euler(vector(element.get("rot")))) if element.get("rot") else matrix
        tags = element.get("tags")
        if tags and not in_compound:
            entry = {"kind": element.tag, "tags": {}, "pos": world, "layer": element.get("layer"),
                     "rot": list(quaternion(here))}
            for tag in tags.split():
                key, _, value = tag.partition("=")
                entry["tags"][key] = value
            if element.tag == "trigger":
                size = [float(v) for v in element.get("size").split()]
                corners = [apply(here, (sx * size[0] / 2, sy * size[1], sz * size[2] / 2))
                           for sx in (-1, 1) for sy in (0, 1) for sz in (-1, 1)]
                entry["lower"] = [world[i] + min(c[i] for c in corners) for i in range(3)]
                entry["upper"] = [world[i] + max(c[i] for c in corners) for i in range(3)]
                entry["size"] = size
                entry["axes"] = [list(row) for row in here]
            if element.tag == "voxbox":
                size = [int(v) for v in element.get("size").split()]
                entry["voxels"] = size[0] * size[1] * size[2]
            entities.append(entry)
        for child in element:
            if element.tag == "trigger":
                walk(child, offset, matrix, in_compound)
            else:
                walk(child, world, here, in_compound or element.tag == "compound")

    root = ET.parse(path).getroot()
    if root.tag == "prefab":
        children = list(root)
        if children:
            walk(children[0], [0, 0, 0], IDENTITY)
    else:
        walk(root, [0, 0, 0], IDENTITY)
    return entities
