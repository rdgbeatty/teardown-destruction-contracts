"""Job 11 · Quilez safe factory. The conveyors stay in their stock compounds."""
SCENE = {
    "file": "quilezbypass.xml",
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
        # #1488, #1513, #1514 are independent plain vox elements.
        {"tag": r'<vox pos="0\.1 0\.1 0\.0" [^>]*object="machine_press"', "tags": "dc_qb_press"},
        {"tag": r'<vox pos="-1\.8 0\.1 2\.6" [^>]*object="small_press_3"', "tags": "dc_qb_press"},
        {"tag": r'<vox pos="1\.9 0\.1 2\.7" [^>]*object="small_press_3"', "tags": "dc_qb_press"},
        {"append": [
            '<spawnpoint name="Factory aisle" pos="-59 21.8 12.4" rot="0 180 0"/>',
            '<instance file="MOD/quilezbypass-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=quilezbypass"/>',
        ]},
    ],
}
