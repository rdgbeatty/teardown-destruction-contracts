# Job 2 · beachshade · Muratori Beach. Job layer: beach-shade.xml.
# Build with: python3 tools/career_scene.py beach.xml
# The target (the bungalow's sun deck: its shade, furniture and screens) stays
# as the map has it; this spec only tags the stock seals. See beach-shade.xml.
from _finds import find_edits

SCENE = {
    "file": "beach.xml",
    "map": "muratoribeach",
    "edits": [
        # Stock sandbox controllers and the sandbox spawn point.
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-47\.5 5\.3 16\.8" rot="0\.0 -70\.0 0\.0"/>'},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'<group name="multiplayer">'},
        # Bonus seals: the bungalow's two roof posts beside the sun deck
        # (wood_3x3_log beams on end, world x 63.2..63.5 at z 54.6 and 50.6; the
        # second carries the shade beam).
        {"tag": r'<voxbox pos="7\.2 3\.2 -3\.3" rot="180\.0 180\.0 90\.0" size="36 3 3" ', "tags": "dc_beach_post"},
        {"tag": r'<voxbox pos="7\.2 -1\.6 -7\.3" rot="0\.0 -360\.0 90\.0" size="84 3 3" ', "tags": "dc_beach_post"},
        # Career finds on loose stock props, shared with later jobs on this map.
        *find_edits("muratoribeach"),
        {"append": [
            # On the bungalow veranda (y 5.5) at the top of the deck stair, facing
            # east toward the sun deck.
            '<spawnpoint name="Veranda arrival" pos="62.9 5.5 56.0" rot="0 -90 0"/>',
            '<instance file="MOD/beach-shade.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=beachshade"/>',
        ]},
    ],
}
