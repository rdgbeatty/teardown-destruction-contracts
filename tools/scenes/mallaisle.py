# Job 5 · mallaisle · The Evertides Mall. Job layer: mallaisle-site.xml.
# The contract is set in the grocery's stock room (the "loading bay" group,
# floor y 6.2), where the map's shelf_row groups stand. See the layer's header
# comment for the derived coordinates.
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
        # Clear the stock room for the marked runs and the cart dogleg:
        # the storage shelf standing across run B (x -22.9 to -17.5, z 46.7 to 47.8),
        {"remove_line": r'<voxbox pos="-2\.5 0\.1 -5\.9" rot="0\.0 270\.0 0\.0" size="11 33 54" '},
        # the pallet pile with the crates and barrels on the storage shelves,
        {"remove_block": r'<group name="pile_pallets" pos="13\.0 0\.8 3\.3" rot="0\.0 -92\.0 0\.0">'},
        # the two pallet trucks inside the room (-15.3, 42.0) and (-21.2, 45.3),
        {"remove_line": r'<vox pos="11\.1 0\.8 3\.9" rot="0\.0 85\.0 0\.0" prop="true" file="BUILT-IN/vox/prop/industrial/pallettruck\.vox"/>'},
        {"remove_line": r'<vox pos="5\.2 0\.8 7\.2" rot="0\.0 -91\.0 0\.0" prop="true" file="BUILT-IN/vox/prop/industrial/pallettruck\.vox"/>'},
        # the liquid container in the dogleg's first corner (-21.8, 45.2),
        {"remove_line": r'pos="4\.6 1\.1 7\.1" rot="0\.0 -175\.0 0\.0" prop="true" file="BUILT-IN/vox/prop/industrial/liquidcontainer_white_large\.vox"'},
        # and the electric forklift parked across the aisle (-15.2, 46.4).
        {"remove_line": r'<instance pos="-35\.4 0\.8 -94\.8" rot="0\.0 -177\.5 0\.0" file="BUILT-IN/prefab/vehicle/land/forklift_small_yellow_electric\.xml"/>'},
        {"append": [
            # Inside the stock room doorway, facing the shelf runs (+z).
            '<spawnpoint name="Stock room arrival" pos="-16.6 6.2 39.0" rot="0 180 0"/>',
            '<instance file="MOD/mallaisle-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=mallaisle"/>',
        ]},
    ],
}
