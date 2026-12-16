# Job 7 · marinaboatdoor · West Point Marina. Job layer: marinaboatdoor-site.xml.
# Build with: python3 tools/career_scene.py marinaboatdoor.xml
# The targets (the stock Boathouse, its hanging frame and props) stay as the map
# has them. The one change is the stock small motorboat on the Boathouse
# slipway: it is inlined from its prefab so its body and hull carry the job's
# tags (A120). See marinaboatdoor-site.xml.
from _finds import find_edits

SCENE = {
    "file": "marinaboatdoor.xml",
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
        # Multiplayer ammo pickups and deathmatch spawns (one stands on the slipway).
        {"remove_block": r'^\t<group name="multiplayer">'},
        # The boat to launch: Smallboat D "In boat house", on the slipway.
        {"inline": r'<instance pos="0\.3 1\.4 0\.0" rot="-20\.0 90\.0 0\.0" '
                   r'file="BUILT-IN/prefab/vehicle/sea/motorboat_small_blue_light\.xml"/>',
         "body": "dc_mbd_boat", "vox": "dc_mbd_hull"},
        # Career finds on loose stock props, shared with job 1 on this map.
        *find_edits("westpointmarina"),
        {"append": [
            # On the landward apron (y 3.8) north of the Boathouse door, facing it.
            '<spawnpoint name="Boathouse apron arrival" pos="47.2 3.8 51.4" rot="0 0 0"/>',
            '<instance file="MOD/marinaboatdoor-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=marinaboatdoor"/>',
        ]},
    ],
}
