# Job 4 · villaglass · Villa Gordon. Job layer: villaglass-site.xml.
# The target (the stock tables and planters in the greenhouse's north half)
# stays as the map has it; this spec only tags the stock seals.
# Build with
#   python3 tools/career_scene.py villaglass.xml
SCENE = {
    "file": "villaglass.xml",
    "map": "villagordon",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="57\.3 12\.3 -48\.4" rot="0\.0 50\.0 0\.0"/>'},
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},
        # Bonus seals: the four planters on the kept mid_1 table row, south of the
        # north beds (stock props, left where the map has them).
        {"tag": r'<vox pos="-3\.9 0\.7 0\.1" rot="0\.0 180\.0 0\.0" prop="true" file="MOD/maps/villagordon/assets/vox/furniture/greenhouse_props\.vox" object="planter_5"', "tags": "dc_villa_keep"},
        {"tag": r'<vox pos="-2\.7 0\.7 0\.1" rot="0\.0 0\.0 0\.0" prop="true" file="MOD/maps/villagordon/assets/vox/furniture/greenhouse_props\.vox" object="planter_5"', "tags": "dc_villa_keep"},
        {"tag": r'<vox pos="-0\.5 0\.7 0\.1" rot="0\.0 -180\.0 0\.0" prop="true" file="MOD/maps/villagordon/assets/vox/furniture/greenhouse_props\.vox" object="planter_5"', "tags": "dc_villa_keep"},
        {"tag": r'<vox pos="0\.7 0\.7 0\.1" rot="0\.0 0\.0 0\.0" prop="true" file="MOD/maps/villagordon/assets/vox/furniture/greenhouse_props\.vox" object="planter_5"', "tags": "dc_villa_keep"},
        {"append": [
            # Villa Gordon puts the whole map inside a moved and turned "Everything"
            # group, and the job layer's numbers are in that group's frame (the
            # Greenhouse group's own pos is 59.0 27.1 81.8 there). Without this group
            # the greenhouse layer and arrival float about 20 m up, away from the map.
            '<group name="Glass allowance frame" pos="46.3 -19.3 98.7" rot="0.0 -180.0 0.0">',
            # Inside the greenhouse by its west door, in the aisle between the kept
            # half and the north beds (see villaglass-site.xml).
            '\t<spawnpoint name="Greenhouse arrival" pos="51.2 27.4 81.4" rot="0 -135 0"/>',
            '\t<instance file="MOD/villaglass-site.xml"/>',
            '</group>',
            '<script file="MOD/scripts/career.lua" param0="scene=villaglass"/>',
        ]},
    ],
}
