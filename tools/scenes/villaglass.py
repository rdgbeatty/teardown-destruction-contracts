# Job 4 · villaglass · Villa Gordon. Job layer: villaglass-site.xml.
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
        # Greenhouse props in the marked (north) half and across the dividing line:
        # the mid_2 and mid_3 table rows and both edge_2 rows along the side walls.
        # The job layer's planting bay, screen, posts and cabinet take their place.
        {"remove_block": r'^\t+<group name="mid_2" pos="0\.0 0\.0 1\.5">'},
        {"remove_block": r'^\t+<group name="mid_3" pos="0\.0 0\.0 6\.5">'},
        {"remove_block": r'^\t+<group name="edge_2" pos="9\.0 0\.0 -0\.6" rot="0\.0 -90\.0 0\.0">'},
        {"remove_block": r'^\t+<group name="edge_2" pos="-9\.0 0\.0 -0\.6" rot="0\.0 -90\.0 0\.0">'},
        {"append": [
            # Villa Gordon puts the whole map inside a moved and turned "Everything"
            # group, and the job layer's numbers are in that group's frame (the
            # Greenhouse group's own pos is 59.0 27.1 81.8 there). Without this group
            # the greenhouse layer and arrival float about 20 m up, away from the map.
            '<group name="Glass allowance frame" pos="46.3 -19.3 98.7" rot="0.0 -180.0 0.0">',
            # Inside the greenhouse by its west door, facing the screen and the aisle
            # into the marked half (see villaglass-site.xml).
            '\t<spawnpoint name="Greenhouse arrival" pos="51.2 27.4 81.4" rot="0 -135 0"/>',
            '\t<instance file="MOD/villaglass-site.xml"/>',
            '</group>',
            '<script file="MOD/scripts/career.lua" param0="scene=villaglass"/>',
        ]},
    ],
}
