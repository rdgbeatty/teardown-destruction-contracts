# Job 5 · mallaisle · The Evertides Mall. Job layer: mallaisle-site.xml.
# The contract is set in the grocery's stock room (the "loading bay" group,
# floor y 6.2). The target (the stock pallet rack and the clutter in front of
# it) stays as the map has it; see the layer's header comment.
SCENE = {
    "file": "mallaisle.xml",
    "map": "evertidesmall",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-36\.3 9\.7 50\.1" rot="0\.0 -110\.0 0\.0"/>'},
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},
        {"append": [
            # Inside the stock room's south-west corner, west of the doorway,
            # facing the room (+z).
            '<spawnpoint name="Stock room arrival" pos="-21.0 6.2 39.8" rot="0 180 0"/>',
            '<instance file="MOD/mallaisle-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=mallaisle"/>',
        ]},
    ],
}
