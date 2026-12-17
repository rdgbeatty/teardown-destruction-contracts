"""Job 13. Keep the factory intact and tag both green office walls (#1558, #1559)."""
SCENE = {
    "file": "leeoffice.xml",
    "map": "leechemicals",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-48\.8 36\.9 62\.4" rot="0\.0 129\.0 0\.0"/>'},
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},
        {"tag": r'<voxbox [^>]*size="(132|44) 32 1" [^>]*object="green_wall"', "tags": "dc_office_green", "count": 2},
        {"append": [
            '<spawnpoint name="Platform stairs" pos="61.5 2.1 -8.6" rot="0 180 0"/>',
            '<instance file="MOD/leeoffice-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=leeoffice"/>',
        ]},
    ],
}
