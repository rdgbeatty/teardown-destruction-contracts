# Job 1 · marinaclearance · West Point Marina. Job layer: marina-yard.xml.
# Job 7 (marinaboatdoor) will need its own scene file and spec; gate the
# marina-yard.xml instance to job 1 then (docs/missions/implementation.md, step 2).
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
        # The arrival spawn and job layer go at the end of the world group. The
        # multiplayer group is kept, as in the original hand-made copy.
        {"insert_before": r'^\t<group name="multiplayer">', "offset": -1, "lines": [
            '\t\t<spawnpoint name="Clearance yard arrival" pos="54 6.7 49" rot="0 180 0"/>',
            '\t\t<instance file="MOD/marina-yard.xml"/>',
        ]},
        {"append": ['<script file="MOD/scripts/career.lua" param0="scene=marinaclearance"/>']},
    ],
}
