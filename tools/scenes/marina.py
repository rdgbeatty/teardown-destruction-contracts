# Job 1 · marinaclearance · West Point Marina. Job layer: marina-yard.xml.
# Build with: python3 tools/career_scene.py marina.xml
# Job 7 (marinaboatdoor) will need its own scene file and spec; gate the
# marina-yard.xml instance to job 1 then (docs/missions/implementation.md, step 2).
from _finds import find_edits

SCENE = {
    "file": "marina.xml",
    "map": "westpointmarina",
    "edits": [
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # The map's main.lua and the sandbox controller and spawn point. The
        # sandbox group's vehicles stay.
        {"remove_block": r'<group name="scripts" pos="-24\.7 2\.9 36\.8">'},
        {"replace": r'<group name="Sandbox" pos="-24\.7 2\.9 36\.8">', "with": '<group name="Additional vehicles" pos="-24.7 2.9 36.8">'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="76\.5 3\.8 25\.6" rot="0\.0 -50\.0 0\.0"/>'},
        # The target is the stock picnic shed in the harbour park, where it
        # stands; nothing is removed for it. The arrival spawn and job layer are
        # appended at the scene root in world coordinates (marina-yard.xml). The
        # multiplayer group is kept, as in the original hand-made copy.
        # Career finds on loose stock props, shared with later jobs on this map.
        *find_edits("westpointmarina"),
        {"append": [
            '<spawnpoint name="Harbour park arrival" pos="-51.8 10.9 -7.4" rot="0 50 0"/>',
            '<instance file="MOD/marina-yard.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=marinaclearance"/>',
        ]},
    ],
}
