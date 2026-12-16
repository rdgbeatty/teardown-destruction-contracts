# Job 3 · leeboatslot · Lee Chemicals. Job layer: leeboatslot-site.xml.
# The target (the stock fishing house, turned 258 degrees on the shore) stays as
# the map has it; this spec only tags the stock seals. See leeboatslot-site.xml.
# The arrival is on the flat land north of the house (y 2.1, from the ground2.png
# heightmap), facing the house.
# Build with: python3 tools/career_scene.py leeboatslot.xml
SCENE = {
    "file": "leeboatslot.xml",
    "map": "leechemicals",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-48\.8 36\.9 62\.4" rot="0\.0 129\.0 0\.0"/>'},
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},
        # Bonus seals: the two log posts either side of the boat slip (world
        # -73.98 61.1 and -77.0 60.46) and the club's fish sign above the sign end.
        {"tag": r'<voxbox pos="-0\.3 -0\.6 0\.8" rot="0\.0 0\.0 90\.0" size="34 4 4" ', "tags": "dc_lee_keep"},
        {"tag": r'<voxbox pos="-0\.29999 -0\.1 3\.9" rot="0\.0 0\.0 90\.0" size="50 4 4" ', "tags": "dc_lee_keep"},
        {"tag": r'<vox name="fish_sign" pos="-0\.6 4\.5 1\.5" ', "tags": "dc_lee_keep"},
        {"append": [
            '<spawnpoint name="Fishing house arrival" pos="-77.0 2.1 73.0" rot="0 -12 0"/>',
            '<instance file="MOD/leeboatslot-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=leeboatslot"/>',
        ]},
    ],
}
