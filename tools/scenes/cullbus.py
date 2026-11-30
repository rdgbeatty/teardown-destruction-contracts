# Job 6 · cullbus · Cullington. Job layer: cullbus-site.xml (owned by the job 6 agent).
# Starter spec written during the architecture pass: the stock-controller
# removals are checked against the imported map (career_scene.py --check).
# TODO(job 6): set the arrival spawn point, then build with
#   python3 tools/career_scene.py cullbus.xml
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
        {"append": [
            # '<spawnpoint name="Arrival" pos="x y z" rot="0 0 0"/>',  # TODO(job 6)
            '<instance file="MOD/cullbus-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=cullbus"/>',
        ]},
    ],
}
