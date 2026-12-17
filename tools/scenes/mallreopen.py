"""Job 19 · Evertides. Keep the shop interiors, slabs and stair flights intact."""
SCENE = {
    "file": "mallreopen.xml",
    "map": "evertidesmall",
    "edits": [
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-36\.3 9\.7 50\.1" rot="0\.0 -110\.0 0\.0"/>'},
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        {"remove_block": r'^\t<group name="multiplayer">'},
        # #1742 keeps its joint. #1751 and #2161 are static plain vox elements.
        {"tag": r'<vox pos="6\.7 1\.5 3\.7" [^>]*object="tv_7_mini"', "tags": "dc_reopen_tv"},
        {"tag": r'<vox pos="-0\.7 1\.6 3\.2" [^>]*object="tv_7_mini"', "tags": "dc_reopen_tv"},
        {"tag": r'<vox pos="0\.7 0\.3 8\.9" [^>]*object="tv_wall"', "tags": "dc_reopen_tv"},
        {"append": [
            '<spawnpoint name="Showroom entrance" pos="-35 14 33.6" rot="0 -90 0"/>',
            '<instance file="MOD/mallreopen-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=mallreopen"/>',
        ]},
    ],
}
