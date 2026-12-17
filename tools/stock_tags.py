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
    "frustmarket-site.xml": [
        {"kind": "voxbox", "tags": {"dc_market_window": ""}, "pos": [-58.9, 6.6, -26.1], "voxels": 3855,
         "box": ([-59.3, 6.6, -27.1], [-58.6, 9.5, -25.2])},
    ],
    "mallreopen-site.xml": [
        {"kind": "voxbox", "tags": {"dc_reopen_tv": ""}, "pos": [-34, 11.2, 38.2], "voxels": 396,
         "box": ([-34.9, 11.2, 38.1], [-33.1, 12.3, 38.3])},
        {"kind": "voxbox", "tags": {"dc_reopen_tv": ""}, "pos": [-26.5, 11.2, 45.5], "voxels": 396,
         "box": ([-26.6, 11.2, 44.6], [-26.4, 12.3, 46.4])},
        {"kind": "voxbox", "tags": {"dc_reopen_tv": ""}, "pos": [-29.8, 14.3, 31.4], "voxels": 1745,
         "box": ([-31.7, 14.3, 31.3], [-28, 17.4, 31.6])},
    ],
    "rockthreeshifts-site.xml": [
        {"kind": "body", "tags": {"dc_shift_fish": ""}, "pos": [-41.6, 5.4, 8], "item": True,
         "box": ([-42.43, 5.4, 7.37], [-40.97, 6.4, 8.64])},
        {"kind": "voxbox", "tags": {"dc_shift_fish_core": ""}, "pos": [-41.6, 5.4, 8], "voxels": 944, "item": True,
         "box": ([-42.43, 5.4, 7.37], [-40.97, 6.4, 8.64])},
        {"kind": "body", "tags": {"dc_shift_medium": ""}, "pos": [-26.7, 5.6, 8.4], "item": True,
         "box": ([-27.3, 5.6, 7.7], [-26.1, 6.6, 9.1])},
        {"kind": "voxbox", "tags": {"dc_shift_medium_core": ""}, "pos": [-26.7, 5.6, 8.4], "voxels": 824, "item": True,
         "box": ([-27.3, 5.6, 7.7], [-26.1, 6.6, 9.1])},
    ],
    "quilezsignoff-site.xml": [
        {"kind": "body", "tags": {"dc_night_box": ""}, "pos": [-47.3, 10, -22.59], "item": True,
         "box": ([-48.35, 10, -24.07], [-46.35, 11.9, -21.15])},
        {"kind": "voxbox", "tags": {"dc_night_core": ""}, "pos": [-47.3, 10, -22.59], "voxels": 897, "item": True,
         "box": ([-48.35, 10, -24.07], [-46.35, 11.9, -21.15])},
    ],
    "islaslipway-site.xml": [
        {"kind": "voxbox", "tags": {"dc_slip_hull": ""}, "pos": [-27.95, 12.4, -74.93], "voxels": 2866,
         "box": ([-29.22, 10.8, -77.6], [-26.58, 12.4, -72.26])},
    ],
    "cullhalfhouse-site.xml": [
        {"kind": "voxbox", "tags": {"dc_half_light": ""}, "pos": [9.9, 12.5, -19.6], "voxels": 463,
         "box": ([9.16, 12.5, -20.46], [10.77, 15.8, -18.78])},
    ],
    "quilezbypass-site.xml": [
        {"kind": "voxbox", "tags": {"dc_qb_press": ""}, "pos": [-61.9, 21.8, 17.3], "voxels": 8492,
         "box": ([-63.8, 21.8, 15.1], [-60.1, 26.5, 19.6])},
        {"kind": "voxbox", "tags": {"dc_qb_press": ""}, "pos": [-77.8, 21.8, 10.2], "voxels": 4701,
         "box": ([-78.5, 21.8, 8.9], [-77, 25.9, 11.6])},
        {"kind": "voxbox", "tags": {"dc_qb_press": ""}, "pos": [-74.1, 21.8, 10.3], "voxels": 4701,
         "box": ([-74.9, 21.8, 8.9], [-73.4, 25.9, 11.6])},
    ],
    "beachbar-site.xml": [
        {"kind": "body", "tags": {"dc_bar_sign": ""}, "pos": [-52.5, 7.6, 41.75], "item": True,
         "box": ([-53.7, 7.6, 41.42], [-51.22, 9.4, 41.95])},
        {"kind": "voxbox", "tags": {"dc_bar_core": ""}, "pos": [-52.5, 7.6, 41.75], "voxels": 346, "item": True,
         "box": ([-53.7, 7.6, 41.42], [-51.22, 9.4, 41.95])},
    ],
    "leeoffice-site.xml": [
        {"kind": "voxbox", "tags": {"dc_office_green": ""}, "pos": [63.9, 6, 10.5], "voxels": 132 * 32,
         "box": ([63.9, 6, -2.7], [64, 9.2, 10.5])},
        {"kind": "voxbox", "tags": {"dc_office_green": ""}, "pos": [59.6, 6, 10.5], "voxels": 44 * 32,
         "box": ([59.6, 6, 10.5], [64, 9.2, 10.6])},
    ],
    "islatents-site.xml": [
        {"kind": "voxbox", "tags": {"dc_tents_refiner": ""}, "pos": [-108, 3.8, 27.25], "voxels": 3076,
         "box": ([-109.6, 3.8, 25.15], [-106.4, 5.8, 29.25])},
    ],
    "rockfishline-site.xml": [
        {"kind": "voxbox", "tags": {"dc_fish_deck": ""}, "pos": [-84, 2.3, -57], "voxels": 31 * 3 * 399,
         "box": ([-84, 2.3, -60.1], [-44.1, 2.6, -57])},
    ],
    # Job 7, tools/scenes/marinaboatdoor.py: the stock small motorboat on the
    # Boathouse slipway, inlined from its prefab with its body and hull tagged.
    # Not seals: "item" leaves them out of the seal layout checks.
    "marinaboatdoor-site.xml": [
        {"kind": "body", "tags": {"dc_mbd_boat": ""}, "pos": [47.05, 2.41, 40.14], "item": True,
         "box": ([46.0, 0.85, 37.07], [48.3, 4.14, 42.5])},
        {"kind": "voxbox", "tags": {"dc_mbd_hull": ""}, "pos": [47.2, 1.74, 40.06], "voxels": 2866, "item": True,
         "box": ([46.0, 0.85, 37.07], [48.3, 4.14, 42.5])},  # motorboat_small_blue_light.vox, 2866 voxels
    ],
    # Job 6, tools/scenes/cullbus.py.
    "cullbus-site.xml": [
        {"kind": "voxbox", "tags": {"dc_cullbus_sign": ""}, "pos": [-37.2, 12.3, -1.7], "voxels": 2 * 35 * 2,
         "box": ([-37.7, 12.3, -1.7], [-36.5, 17.0, -1.5])},       # sign pole, sign on top
        {"kind": "voxbox", "tags": {"dc_cullbus_pole": ""}, "pos": [-40.3, 12.3, 0.3], "voxels": 600,
         "box": ([-41.3, 12.3, 0.2], [-39.3, 19.3, 0.5])},         # electric_pole1.vox
        {"kind": "voxbox", "tags": {"dc_cullbus_fence": ""}, "pos": [-54.7, 11.9, 1.2], "voxels": 89 * 24 * 4,
         "box": ([-55.1, 11.9, 1.2], [-54.7, 14.3, 10.1])},        # west fence return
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
    # Job 3, tools/scenes/leeboatslot.py: the fishing house's two log posts
    # flanking the boat slip and the club's fish sign (world boxes of turned shapes).
    "leeboatslot-site.xml": [
        {"kind": "voxbox", "tags": {"dc_lee_keep": ""}, "pos": [-74.21, 0.5, 60.87], "voxels": 34 * 4 * 4,
         "box": ([-74.21, 0.5, 60.87], [-73.74, 3.9, 61.34])},     # slip post, water side of the sign end
        {"kind": "voxbox", "tags": {"dc_lee_keep": ""}, "pos": [-77.24, 1.0, 60.22], "voxels": 50 * 4 * 4,
         "box": ([-77.24, 1.0, 60.22], [-76.77, 6.0, 60.7])},      # slip post at the far end, carries the sign beam
        {"kind": "voxbox", "tags": {"dc_lee_keep": ""}, "pos": [-76.79, 5.6, 60.3], "voxels": 387,
         "box": ([-76.79, 5.6, 60.3], [-72.07, 8.3, 61.4])},       # fish_sign vox
    ],
    # Job 4, tools/scenes/villaglass.py: the four planter_5 props on the kept
    # mid_1 table row (layer frame: Villa Gordon's "Everything" group). They are vox props;
    # "voxbox" is the mock engine's one shape kind.
    "villaglass-site.xml": [
        {"kind": "voxbox", "tags": {"dc_villa_keep": ""}, "pos": [x0, 28.1, 78.6], "voxels": 245,
         "box": ([x0, 28.1, 78.6], [x0 + 1.3, 29.3, 79.4])}
        for x0 in (54.4, 55.7, 57.8, 59.1)
    ],
}


def stand_ins(layer_file):
    """The stand-in entities for one job layer, without their layout boxes."""
    import os
    return [{key: value for key, value in shape.items() if key not in ("box", "item")}
            for shape in STOCK.get(os.path.basename(layer_file), [])]
