# Job 3 · leeboatslot · Lee Chemicals. Job layer: leeboatslot-site.xml (owned by the job 3 agent).
# Starter spec written during the architecture pass: the stock-controller
# removals are checked against the imported map (career_scene.py --check).
# TODO(job 3): set the arrival spawn point, then build with
#   python3 tools/career_scene.py leeboatslot.xml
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
        {"append": [
            # '<spawnpoint name="Arrival" pos="x y z" rot="0 0 0"/>',  # TODO(job 3)
            '<instance file="MOD/leeboatslot-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=leeboatslot"/>',
        ]},
    ],
}
