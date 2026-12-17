"""Job 17 · Market morning (Frustrum industrial yard). Keep the tower, spur, fence and
flat scaffold where they stand; tag the house9 window beside the tower and move the
green dumpster out of the fence strip."""
SCENE = {
    "file": "frustmarket.xml",
    "map": "frustrum",
    "edits": [
        # Controller removals as tools/scenes/fruststage.py (same map).
        {"remove_line": r'<script pos="-33\.6 10\.2 25\.0" rot="0\.0 0\.0 0\.0" file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="113\.3 0\.5 -10\.9" rot="0\.0 -134\.0 0\.0"/>'},
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},
        # #1469 house9 west window ("doors and windows" object 4), beside the tower: the
        # Neighbour seal. The other house with this pose has child elements (">", not "/>").
        {"tag": r'<vox pos="-8\.1 0\.7 -3\.6" rot="0\.0 90\.0 0\.0" '
                r'file="BUILT-IN/vox/building/window/brick_clear_set\.vox" object="4"/>',
         "tags": "dc_market_window"},
        # #491 green dumpster in yard #489, x -63.12..-61.59: 1.5 m west, out of the fence
        # strip (x -61.85..-61.15) to x about -64.6..-63.1, same height and turn (A224).
        {"replace": r'<vox pos="32\.4514 0\.00005 0\.44115" (rot="9\.9 84\.2 -1\.0" prop="true" '
                    r'file="BUILT-IN/vox/prop/industrial/dumpster_plastic_green\.vox"/>)',
         "with": r'<vox pos="30.9514 0.00005 0.44115" \1'},
        {"append": [
            '<spawnpoint name="Yard beside the fence" pos="-66.5 5.6 -4" rot="0 -12 0"/>',
            '<instance file="MOD/frustmarket-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=frustmarket"/>',
        ]},
    ],
}
