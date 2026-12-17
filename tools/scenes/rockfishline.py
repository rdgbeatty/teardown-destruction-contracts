"""Hollowrock fish hall. Keep the conveyor, its joints and the stock forklift."""
SCENE = {
    "file": "rockfishline.xml",
    "map": "hollowrockisland",
    "edits": [
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        {"remove_block": r'<group name="scripts" pos="-11\.7 0\.0 2\.8">'},
        {"replace": r'<group name="Sandbox" pos="-24\.7 2\.9 36\.8">',
         "with": '<group name="Additional vehicles" pos="-24.7 2.9 36.8">'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="3\.7 5\.3 -51\.2" rot="0\.0 70\.0 0\.0"/>'},
        {"remove_block": r'^\t<group name="multiplayer">'},
        {"tag": r'<voxbox pos="24\.1 8\.0 -55\.6" rot="0\.0 0\.0 0\.0" prop="true" size="31 3 399" ',
         "tags": "dc_fish_deck"},
        {"append": [
            '<spawnpoint name="Fish hall yard" pos="-57 3.1 -39" rot="0 -90 0"/>',
            '<instance file="MOD/rockfishline-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=rockfishline"/>',
        ]},
    ],
}
