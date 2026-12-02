# Job 3 · leeboatslot · Lee Chemicals. Job layer: leeboatslot-site.xml (owned by the job 3 agent).
# The job layer rebuilds the fishing house axis-aligned on the same spot, so the
# stock "fishing house" group (rotated -102 degrees, irregular plank walls) and
# the tree whose crown reaches the new deck's south-west corner (world -81.6 1.7
# 57.7) are removed. The arrival is on the flat land north of the house (y 2.1,
# from the ground2.png heightmap), facing south (-z) toward the boat doors.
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
        # The stock fishing house, replaced by the job layer's house.
        {"remove_block": r'<group name="fishing house"'},
        # tree5 at world -81.6 1.7 57.7, next to the new deck's south-west corner.
        {"remove_line": r'<vox pos="90\.6 -1\.0 118\.7" [^>]*tree5\.vox"/>'},
        {"append": [
            '<spawnpoint name="Fishing house arrival" pos="-77.0 2.1 73.0" rot="0 0 0"/>',
            '<instance file="MOD/leeboatslot-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=leeboatslot"/>',
        ]},
    ],
}
