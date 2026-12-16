"""Stand-ins for stock shapes that the scene specs tag on official map geometry.

A reworked job targets official map geometry and its seals are stock shapes
tagged in place by `tools/scenes/<scene>.py` (`tag` edits), not shapes in the
job layer. The maps are not committed, so the offline tests cannot see them.
`harness.Engine` adds these stand-ins whenever it loads the job layer they
belong to: each carries the same tag at the stock shape's world corner
(`maptools.py tree <map>`), with its voxel count, so the mock engine finds the
seals as the game does. `box` is the stock shape's world box, for layout
checks (seals outside every measured volume); it is not passed to the mock.
"""

STOCK = {
    # Job 6, tools/scenes/cullbus.py.
    "cullbus-site.xml": [
        {"kind": "voxbox", "tags": {"dc_cullbus_sign": ""}, "pos": [-37.2, 12.3, -1.7], "voxels": 2 * 35 * 2,
         "box": ([-37.7, 12.3, -1.7], [-36.5, 17.0, -1.5])},       # sign pole, sign on top
        {"kind": "voxbox", "tags": {"dc_cullbus_pole": ""}, "pos": [-40.3, 12.3, 0.3], "voxels": 600,
         "box": ([-41.3, 12.3, 0.2], [-39.3, 19.3, 0.5])},         # electric_pole1.vox
        {"kind": "voxbox", "tags": {"dc_cullbus_fence": ""}, "pos": [-46.0, 11.9, 1.5], "voxels": 89 * 24 * 4,
         "box": ([-54.9, 11.9, 1.1], [-46.0, 14.3, 1.5])},         # south fence run
        {"kind": "voxbox", "tags": {"dc_cullbus_fence": ""}, "pos": [-38.3, 11.9, 21.0], "voxels": 68 * 24 * 4,
         "box": ([-38.3, 11.9, 14.2], [-37.9, 14.3, 21.0])},       # east fence run
    ],
    # Job 2, tools/scenes/beach.py: the bungalow's two roof posts beside the sun
    # deck (wood_3x3_log beams standing on end).
    "beach-shade.xml": [
        {"kind": "voxbox", "tags": {"dc_beach_post": ""}, "pos": [63.2, 5.5, 54.6], "voxels": 36 * 3 * 3,
         "box": ([63.2, 5.5, 54.6], [63.5, 9.1, 54.9])},           # post at the deck stair
        {"kind": "voxbox", "tags": {"dc_beach_post": ""}, "pos": [63.2, 0.7, 50.6], "voxels": 84 * 3 * 3,
         "box": ([63.2, 0.7, 50.6], [63.5, 9.1, 50.9])},           # post carrying the shade beam
    ],
}


def stand_ins(layer_file):
    """The stand-in entities for one job layer, without their layout boxes."""
    import os
    return [{key: value for key, value in shape.items() if key != "box"}
            for shape in STOCK.get(os.path.basename(layer_file), [])]
