"""Job 2 · beachshade (Last shade of summer, Muratori Beach): layout of the
stock-target layer. The career loop, the finish flow and co-op are covered by
tools/core_tests/ and tools/tests/test_job_finish.py.

Run: python3 tools/test_career.py beachshade
"""

from harness import check
from stock_layout import check_layer, check_scene, entities, inside, overlaps, tagged

LAYER = "beach-shade.xml"

# Stock sun deck geometry (see the comment in beach-shade.xml).
DECK = ([65.1, 1.1, 47.5], [69.1, 4.2, 58.1])
SHADE = ([65.15, 6.1, 49.6], [68.45, 7.9, 51.9])   # beam past the screen line, cloth, lamp
WEST_SCREEN = ([65.2, 4.2, 47.8], [65.5, 6.3, 54.55])  # its last 5 cm, against the veranda rail, stay out
SOUTH_SCREEN = ([65.3, 4.2, 47.7], [68.5, 6.3, 48.0])
STAIR = ([65.0, 4.2, 54.8], [66.6, 5.6, 57.8])
VERANDA_RAIL = ([60.9, 5.4, 54.6], [65.3, 6.5, 54.9])


def test_layout():
    print("beachshade: job layer layout")
    check_layer("beachshade", LAYER, [("dc_beach_shade_zone", "dc_beach_deck", 0.8, SHADE)], {"dc_abort unbreakable"})
    found = entities(LAYER)
    zone = tagged(found, "dc_beach_shade_zone")[0]
    deck = tagged(found, "dc_beach_deck")[0]["pos"]
    check(abs(deck[1] - DECK[1][1]) < 1e-6, "the deck marker sits on the deck top (y 4.2)")
    for name, box in (("west screen", WEST_SCREEN), ("south screen", SOUTH_SCREEN)):
        check(inside(box[0], box[1], [zone["lower"][0], -99, zone["lower"][2]], zone["upper"]),
              "the sun deck zone holds the %s" % name)
    for name, box in (("deck stair", STAIR), ("veranda rail", VERANDA_RAIL)):
        check(not overlaps(box[0], box[1], zone["lower"], zone["upper"]), "the %s is outside the sun deck zone" % name)

    lane = sorted(tagged(found, "dc_beach_lane"), key=lambda e: int(e["tags"]["dc_beach_lane"]))
    check(len(lane) == 4, "the walkway has four cells")
    check(all(abs(c["upper"][0] - c["lower"][0] - 1.5) < 1e-6 for c in lane), "every walkway cell is 1.5 m wide")
    check(all(abs(c["upper"][1] - deck[1] - 2.0) < 1e-6 for c in lane), "every walkway cell reaches 2 m above the deck")
    check(all(abs(lane[i]["lower"][2] - lane[i + 1]["upper"][2]) < 1e-6 for i in range(3)),
          "the walkway cells are contiguous, north to south")
    check(abs(lane[-1]["lower"][2] - DECK[0][2]) < 1e-6, "the walkway runs out to the deck's south edge")
    check(overlaps(SOUTH_SCREEN[0], SOUTH_SCREEN[1], lane[-1]["lower"], lane[-1]["upper"]),
          "the walkway's last cell crosses the south screen")
    check(all(inside(c["lower"], c["upper"], DECK[0], [DECK[1][0], 99, DECK[1][2]], axes=(0, 2)) for c in lane),
          "the walkway lies on the deck")


def test_scene():
    print("beachshade: scene spec")
    check_scene("beachshade", "beach.xml", LAYER, "beachshade", {"dc_beach_post": 2},
                kept=['object="hanging_shade"', 'object="sunwall"'])


def run():
    test_layout()
    test_scene()
