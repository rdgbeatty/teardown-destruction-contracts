"""Object names and sizes of MagicaVoxel (.vox) files, for the map query tools.

Boxes are returned in Teardown axes and metres, relative to the <vox> element's
position: MagicaVoxel (x, y, z up) maps to Teardown (x, z, -y). Pivot rules are
estimates, not verified in game:

    named object (object="...")   bottom centre of the object
    whole file                    the MagicaVoxel scene origin
    file without a scene graph    bottom centre of each model

Only sizes are read, so Teardown's compressed TDCZ models work too.
"""

import functools
import struct

VOXEL = 0.1
IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def _string(data, at):
    length = struct.unpack_from("<i", data, at)[0]
    return data[at + 4:at + 4 + length].decode("latin1"), at + 4 + length


def _dict(data, at):
    count = struct.unpack_from("<i", data, at)[0]
    at += 4
    result = {}
    for _ in range(count):
        key, at = _string(data, at)
        result[key], at = _string(data, at)
    return result, at


def _rotation(byte):
    """The nTRN _r byte as a 3x3 matrix."""
    first, second = byte & 3, (byte >> 2) & 3
    columns = (first, second, 3 - first - second)
    return tuple(tuple((-1 if byte & (16 << row) else 1) if column == columns[row] else 0 for column in range(3))
                 for row in range(3))


def _apply(matrix, v):
    return tuple(sum(matrix[i][k] * v[k] for k in range(3)) for i in range(3))


def _multiply(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


class VoxFile:
    def __init__(self, path):
        with open(path, "rb") as handle:
            data = handle.read()
        if data[:4] != b"VOX ":
            raise ValueError("not a .vox file: " + path)
        self.sizes = []   # per model, MagicaVoxel axes
        self.counts = []  # voxels per model, None for compressed models
        self.nodes = {}
        at = 20  # file header and the MAIN chunk header
        while at + 12 <= len(data):
            chunk = data[at:at + 4]
            length, children = struct.unpack_from("<ii", data, at + 4)
            body = at + 12
            if chunk == b"SIZE":
                self.sizes.append(struct.unpack_from("<iii", data, body))
                self.counts.append(None)
            elif chunk == b"XYZI":
                self.counts[-1] = struct.unpack_from("<i", data, body)[0]
            elif chunk == b"TDCZ":
                self.sizes.append(struct.unpack_from("<iii", data, body))
                self.counts.append(None)
            elif chunk in (b"nTRN", b"nGRP", b"nSHP"):
                self._node(chunk, data, body)
            at = body + length + children

    def _node(self, chunk, data, at):
        node_id = struct.unpack_from("<i", data, at)[0]
        attributes, at = _dict(data, at + 4)
        if chunk == b"nTRN":
            child, _, _, _ = struct.unpack_from("<iiii", data, at)
            frame, _ = _dict(data, at + 16)
            offset = tuple(int(v) for v in frame.get("_t", "0 0 0").split())
            rotation = _rotation(int(frame["_r"])) if "_r" in frame else IDENTITY
            self.nodes[node_id] = ("T", child, offset, rotation, attributes.get("_name"))
        elif chunk == b"nGRP":
            count = struct.unpack_from("<i", data, at)[0]
            self.nodes[node_id] = ("G", struct.unpack_from("<%di" % count, data, at + 4))
        else:
            count = struct.unpack_from("<i", data, at)[0]
            models = []
            at += 4
            for _ in range(count):
                models.append(struct.unpack_from("<i", data, at)[0])
                _, at = _dict(data, at + 4)
            self.nodes[node_id] = ("S", models[0])

    def _shapes(self, node_id, offset, rotation):
        """(model, corner min, corner max) in voxels for every shape below a node."""
        node = self.nodes[node_id]
        if node[0] == "T":
            moved = _apply(rotation, node[2])
            yield from self._shapes(node[1], tuple(offset[i] + moved[i] for i in range(3)),
                                    _multiply(rotation, node[3]))
        elif node[0] == "G":
            for child in node[1]:
                yield from self._shapes(child, offset, rotation)
        else:
            size = self.sizes[node[1]]
            a = _apply(rotation, tuple(-(size[i] // 2) for i in range(3)))
            b = _apply(rotation, tuple(size[i] - size[i] // 2 for i in range(3)))
            yield (node[1], tuple(offset[i] + min(a[i], b[i]) for i in range(3)),
                   tuple(offset[i] + max(a[i], b[i]) for i in range(3)))

    def names(self):
        """{object name: node id}; the first node wins for a repeated name."""
        result = {}
        for node_id, node in sorted(self.nodes.items()):
            if node[0] == "T" and node[4]:
                result.setdefault(node[4], node_id)
        return result

    def _object_shapes(self, name):
        node_id = self.names().get(name)
        if node_id is None:
            return []
        node = self.nodes[node_id]  # its own translation is dropped
        return list(self._shapes(node[1], (0, 0, 0), node[3]))

    def box(self, name=None):
        """((x0, y0, z0), (x1, y1, z1)) in Teardown metres, or None."""
        if name:
            shapes = self._object_shapes(name)
        elif 0 in self.nodes:
            shapes = list(self._shapes(0, (0, 0, 0), IDENTITY))
        else:
            shapes = [(i, (-(s[0] // 2), -(s[1] // 2), 0), (s[0] - s[0] // 2, s[1] - s[1] // 2, s[2]))
                      for i, s in enumerate(self.sizes)]
        if not shapes:
            return None
        low = [min(s[1][i] for s in shapes) for i in range(3)]
        high = [max(s[2][i] for s in shapes) for i in range(3)]
        if name:
            for axis in (0, 1):
                width = high[axis] - low[axis]
                low[axis], high[axis] = -(width // 2), width - width // 2
            low[2], high[2] = 0, high[2] - low[2]
        return ((low[0] * VOXEL, low[2] * VOXEL, -high[1] * VOXEL),
                (high[0] * VOXEL, high[2] * VOXEL, -low[1] * VOXEL))

    def voxels(self, name=None):
        """Solid voxels of one named object, or of the whole file; None when a model is
        compressed (TDCZ) and its count is not stored."""
        if name:
            models = [s[0] for s in self._object_shapes(name)]
        elif 0 in self.nodes:
            models = [s[0] for s in self._shapes(0, (0, 0, 0), IDENTITY)]
        else:
            models = list(range(len(self.sizes)))
        counts = [self.counts[m] for m in models]
        return None if not counts or None in counts else sum(counts)

    def objects(self):
        """[(name, (x, y, z) size in Teardown metres, voxel count or None)]"""
        found = []
        for name in self.names():
            shapes = self._object_shapes(name)
            if shapes:
                low, high = self.box(name)
                counts = [self.counts[s[0]] for s in shapes]
                total = None if None in counts else sum(counts)
                found.append((name, tuple(high[i] - low[i] for i in range(3)), total))
        if not found:
            found = [("model %d" % i, (s[0] * VOXEL, s[2] * VOXEL, s[1] * VOXEL), self.counts[i])
                     for i, s in enumerate(self.sizes)]
        return found


@functools.lru_cache(maxsize=None)
def load(path):
    return VoxFile(path)
