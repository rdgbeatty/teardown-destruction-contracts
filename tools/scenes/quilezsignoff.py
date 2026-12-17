"""Job 20. Quilez warehouse, root yaw 180. Preserve every rack and stock load."""
SCENE = {
    "file": "quilezsignoff.xml",
    "map": "quilezsecurity",
    "edits": [
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<script [^>]*file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-49\.60001 31\.6 -0\.8" rot="0\.0 127\.0 0\.0"/>'},
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        {"remove_block": r'^\t<group name="multiplayer">'},
        # The prototype turret's unqualified lightsoff.lua is absent from the
        # import. Use the map's own light switch and the tag it looks for.
        {"replace": r'file="lightsoff\.lua"', "with": 'file="MOD/maps/quilezsecurity/assets/script/nolight.lua"'},
        {"replace": r'<light tags="turnoff"', "with": '<light tags="turnoff eye"'},
        # Four containers share the same local transform. Only pallet #2143
        # has the 82 degree turn under the receiving group.
        {"cargo": r'<vox pos="0\.0 0\.2 0\.1" rot="0\.0 -17\.0 0\.0" [^>]*object="Container"/>',
         "parent": r'<group name="Minicontainer on pallet" pos="2\.1 0\.1 0\.2" rot="0\.0 82\.0 0\.0">',
         "body": "dc_night_box", "core": "dc_night_core"},
        {"append": [
            '<spawnpoint name="Warehouse entrance" pos="-38 9.8 -21" rot="0 0 0"/>',
            '<instance file="MOD/quilezsignoff-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=quilezsignoff"/>',
        ]},
    ],
}
