"""Job 1 · marinaclearance (Make room at the dock, West Point Marina): layout
of the stock-target layer. The career loop itself is covered by
tools/core_tests/career_loop.py (test_marina_regression).

Run: python3 tools/test_career.py marinaclearance
"""

from harness import check
from stock_layout import check_layer, check_scene, entities, inside, tagged

LAYER = "marina-yard.xml"

# The stock picnic shed (see the comment in marina-yard.xml): walls, roof eaves.
WALLS = ([-64.1, 11.0, -19.3], [-54.6, 14.7, -11.3])
ROOF = ([-64.6, 14.6, -19.7], [-54.2, 16.3, -10.9])
SLAB = ([-64.0, 10.7, -19.2], [-54.7, 11.0, -11.4])
STONE_CAP = ([-55.0, 10.8, -11.4], [-54.6, 11.7, -10.0])  # 0.7 m above the floor


def test_layout():
    print("marinaclearance: job layer layout")
    check_layer("marinaclearance", LAYER, [("dc_shed_zone", "dc_shed_ground", 0.8, WALLS)], {"dc_abort unbreakable"})
    found = entities(LAYER)
    zone, floor = tagged(found, "dc_shed_zone")[0], tagged(found, "dc_shed_floor")[0]
    ground = tagged(found, "dc_shed_ground")[0]["pos"]
    check(abs(ground[1] - SLAB[1][1]) < 1e-6, "the ground marker sits on the shed floor (y 11.0)")
    check(zone["upper"][1] > ROOF[1][1] + 0.3 and inside(ROOF[0], ROOF[1], [zone["lower"][0], -99, zone["lower"][2]],
                                                         zone["upper"]), "the shed zone holds the roof eaves and ridge")
    check(inside(floor["lower"], floor["upper"], WALLS[0], WALLS[1], axes=(0, 2)),
          "the floor footprint lies inside the walls")
    check(floor["lower"][0] >= WALLS[0][0] - 0.1 and floor["upper"][0] <= STONE_CAP[0][0] + 1e-6,
          "the floor footprint stops short of the stone cap (x -55.0)")
    check(abs(floor["upper"][1] - zone["upper"][1]) < 1e-6, "the footprint surveys up to the shed zone's ceiling")


def test_scene():
    print("marinaclearance: scene spec")
    check_scene("marinaclearance", "marina.xml", LAYER, "marinaclearance", {},
                kept=['file="BUILT-IN/voxscript/walls.lua"'])


def run():
    test_layout()
    test_scene()
