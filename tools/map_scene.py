"""A map or layer XML as a list of nodes with world transforms and bounds.

Read-only: nothing here writes a file.

Transform rules:
    - Children are relative to their parent's position and rotation.
    - The root <scene> rotation applies in game (A55). layer_frame=True leaves
      the root transform out, which gives the coordinates to author in a job
      layer or in elements appended to a career scene.
    - rot="x y z" is applied like QuatEuler: yaw (Y), then Z, then X.
    - voxbox pos is its lower corner; box triggers are centred in X/Z and grow
      upwards from pos.
    - <instance> elements are single objects; their prefabs are not expanded.
Bounds are world axis-aligned boxes, so they overstate rotated objects.
"""

import math
import os
import xml.etree.ElementTree as ET

import map_vox
import tdlua

# Elements that describe another element and are not objects themselves.
NOT_NODES = {"vertex", "parameters", "environment", "postprocessing", "layers", "layer", "comment"}


def resolve_map(name):
    """An .xml path, a file in the mod folder, or an official map's folder name."""
    for path in (name, os.path.join(tdlua.ROOT, name), os.path.join(tdlua.GAME, "mods", name, "main.xml")):
        if os.path.isfile(path):
            return os.path.abspath(path)
    raise LookupError("no map %r: give an .xml path or an official map folder (%s)"
                      % (name, ", ".join(official_maps())))


def official_maps():
    folder = os.path.join(tdlua.GAME, "mods")
    return sorted(n for n in os.listdir(folder) if os.path.isfile(os.path.join(folder, n, "main.xml")))


def resolve_asset(value, xml_path):
    """The file behind a MOD/, BUILT-IN/, LEVEL/ or relative reference, or None."""
    folder = os.path.dirname(xml_path)
    if value.startswith("BUILT-IN/"):
        candidates = [os.path.join(tdlua.DATA, "built-in", value[9:].lstrip("/"))]
    elif value.startswith("LEVEL/"):
        candidates = [os.path.join(os.path.splitext(xml_path)[0], value[6:])]
    elif value.startswith("MOD/"):
        # The mod root is the nearest ancestor of the XML that holds the file.
        candidates = []
        while True:
            candidates.append(os.path.join(folder, value[4:]))
            parent = os.path.dirname(folder)
            if parent == folder:
                break
            folder = parent
    else:
        candidates = [os.path.join(folder, value)]
    for path in candidates:
        if os.path.isfile(path):
            return os.path.normpath(path)
    return None


def numbers(text):
    """Space-separated numbers. Stock maps hold typos such as rot="- 180"; an
    unreadable token counts as 0."""
    result = []
    for token in (text or "").split():
        try:
            result.append(float(token))
        except ValueError:
            result.append(0.0)
    return result


def vector(text):
    return tuple((numbers(text) + [0.0, 0.0, 0.0])[:3])


def _axis_matrix(axis, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    i, k = {0: (1, 2), 1: (2, 0), 2: (0, 1)}[axis]
    matrix = [[1.0 if r == q else 0.0 for q in range(3)] for r in range(3)]
    matrix[i][i], matrix[i][k], matrix[k][i], matrix[k][k] = c, -s, s, c
    return matrix


def _multiply(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def euler(rot):
    x, y, z = rot
    return _multiply(_multiply(_axis_matrix(1, y), _axis_matrix(2, z)), _axis_matrix(0, x))


IDENTITY = euler((0, 0, 0))


def apply(matrix, v):
    return tuple(sum(matrix[i][k] * v[k] for k in range(3)) for i in range(3))


def union(boxes):
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return (tuple(min(b[0][i] for b in boxes) for i in range(3)),
            tuple(max(b[1][i] for b in boxes) for i in range(3)))


class Node:
    def __init__(self, number, element, parent, pos, matrix):
        self.id = number
        self.element = element
        self.type = element.tag
        self.parent = parent
        self.children = []
        self.pos = pos
        self.matrix = matrix
        self.box = None  # world (low, high); None when unknown or a point

    def get(self, key, default=""):
        return self.element.get(key, default)

    @property
    def label(self):
        file = self.get("file")
        return (self.get("name") or self.get("object") or (os.path.basename(file).rsplit(".", 1)[0] if file else "")
                or "-")

    @property
    def tags(self):
        return self.get("tags").split()

    @property
    def yaw(self):
        x, _, z = apply(self.matrix, (0, 0, 1))
        return math.degrees(math.atan2(x, z)) % 360

    @property
    def tilted(self):
        return apply(self.matrix, (0, 1, 0))[1] < 0.999

    def ancestors(self):
        node = self.parent
        while node is not None:
            yield node
            node = node.parent

    def descendants(self):
        for child in self.children:
            yield child
            yield from child.descendants()


def _placed(node, points):
    world = []
    for point in points:
        moved = apply(node.matrix, point)
        world.append(tuple(node.pos[i] + moved[i] for i in range(3)))
    return union([(p, p) for p in world])


def _corners(low, high):
    return [(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]


def _own_box(node, xml_path):
    element = node.element
    size = numbers(element.get("size"))
    if node.type == "voxbox" and len(size) == 3:
        return _placed(node, _corners((0, 0, 0), tuple(v * 0.1 for v in size)))
    if node.type == "vox" and element.get("file"):
        path = resolve_asset(element.get("file"), xml_path)
        if not path:
            return None
        try:
            box = map_vox.load(path).box(element.get("object"))
        except (ValueError, KeyError, IndexError):
            return None
        if not box:
            return None
        scale = float(element.get("scale", "1"))
        return _placed(node, _corners(*[tuple(v * scale for v in corner) for corner in box]))
    vertices = [numbers(v.get("pos")) for v in element.findall("vertex")]
    flat = vertices and all(len(v) == 2 for v in vertices)
    if node.type == "voxagon":
        # With an axis attribute the vertex plane is not known: leave unbounded.
        if flat and not element.get("axis"):
            height = float(element.get("extrude", "1")) * 0.1
            return _placed(node, [(u, y, v) for u, v in vertices for y in (0, height)])
        return None
    if node.type in ("trigger", "water"):
        kind = element.get("type") or ("box" if node.type == "water" or len(size) == 3 else "sphere")
        if kind == "polygon" and flat:
            if node.type == "water":
                low, high = -float(element.get("depth", "0")), 0
            else:
                low, high = 0, (size or [0])[0]
            return _placed(node, [(u, y, v) for u, v in vertices for y in (low, high)])
        if node.type == "trigger" and kind == "box" and len(size) == 3:
            return _placed(node, _corners((-size[0] / 2, 0, -size[2] / 2), (size[0] / 2, size[1], size[2] / 2)))
        if node.type == "trigger" and kind == "sphere" and size:
            return (tuple(v - size[0] for v in node.pos), tuple(v + size[0] for v in node.pos))
    return None


class Scene:
    def __init__(self, path, layer_frame=False):
        self.path = path
        self.layer_frame = layer_frame
        root = ET.parse(path).getroot()
        self.root_pos, self.root_rot = vector(root.get("pos")), vector(root.get("rot"))
        self.has_root_transform = any(self.root_pos) or any(self.root_rot)
        pos, matrix = (0.0, 0.0, 0.0), IDENTITY
        if not layer_frame:
            pos, matrix = self.root_pos, euler(self.root_rot)
        self.nodes = []  # document order; id = index + 1
        self.top = []
        for element in root:
            self._add(element, None, pos, matrix)
        # Containers (group, body, vehicle...) take the bounds of their content.
        for node in reversed(self.nodes):
            if node.box is None and node.type not in ("voxagon", "instance"):
                node.box = union([child.box for child in node.children])

    def _add(self, element, parent, pos, matrix):
        if element.tag in NOT_NODES:
            return
        moved = apply(matrix, vector(element.get("pos")))
        world = tuple(pos[i] + moved[i] for i in range(3))
        rotated = _multiply(matrix, euler(vector(element.get("rot"))))
        node = Node(len(self.nodes) + 1, element, parent, world, rotated)
        self.nodes.append(node)
        (parent.children if parent else self.top).append(node)
        node.box = _own_box(node, self.path)
        for child in element:
            self._add(child, node, world, rotated)

    def node(self, number):
        if not 1 <= number <= len(self.nodes):
            raise LookupError("no node #%d (the file has %d)" % (number, len(self.nodes)))
        return self.nodes[number - 1]
