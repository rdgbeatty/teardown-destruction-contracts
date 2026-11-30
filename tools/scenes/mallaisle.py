# Job 5 · mallaisle · The Evertides Mall. Job layer: mallaisle-site.xml (owned by the job 5 agent).
# Starter spec written during the architecture pass: the stock-controller
# removals are checked against the imported map (career_scene.py --check).
# TODO(job 5): set the arrival spawn point, then build with
#   python3 tools/career_scene.py mallaisle.xml
SCENE = {
    "file": "mallaisle.xml",
    "map": "evertidesmall",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-36\.3 9\.7 50\.1" rot="0\.0 -110\.0 0\.0"/>'},
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},
        {"append": [
            # '<spawnpoint name="Arrival" pos="x y z" rot="0 0 0"/>',  # TODO(job 5)
            '<instance file="MOD/mallaisle-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=mallaisle"/>',
        ]},
    ],
}
