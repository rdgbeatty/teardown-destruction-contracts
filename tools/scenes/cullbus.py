# Job 6 · cullbus · Cullington. Job layer: cullbus-site.xml.
# Build with: python3 tools/career_scene.py cullbus.xml
SCENE = {
    "file": "cullbus.xml",
    "map": "cullington",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint name="Spawnpoint" pos="-1\.8 4\.6 0\.5" rot="0\.0 -70\.0 0\.0"/>'},

        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},

        # The stock shelter of the "bus stop" group: roof (with its light), four
        # corner supports, back panel and two side panels, all jointed props. The
        # contract shelter in cullbus-site.xml replaces it on the same pad. The
        # pad ("foundation") and the "sign" stay.
        {"remove_block": r'<voxbox name="roof" pos="-3\.2 2\.9 -3\.0" '},
        {"remove_block": r'<voxbox name="corner support" pos="0\.0 -0\.2 4\.6" '},
        {"remove_block": r'<voxbox name="corner support" pos="-3\.1 -0\.2 4\.6" '},
        {"remove_block": r'<voxbox name="corner support" pos="-3\.1 -0\.2 -2\.8" '},
        {"remove_block": r'<voxbox name="corner support" pos="0\.0 -0\.2 -2\.8" '},
        {"remove_block": r'<group name="back" pos="-3\.0 0\.0 1\.0">'},
        {"remove_block": r'<group name="side" pos="-1\.5 -0\.1 4\.7">'},
        {"remove_block": r'<group name="side" pos="-1\.5 -0\.1 -2\.7">'},

        {"append": [
            # North end of the bus stop pad (top y 12.5), facing south (-Z) along
            # the curb towards the shelter. See cullbus-site.xml for the derivation.
            '<spawnpoint name="Bus stop arrival" pos="-39.6 12.5 -2.6" rot="0 0 0"/>',
            '<instance file="MOD/cullbus-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=cullbus"/>',
        ]},
    ],
}
