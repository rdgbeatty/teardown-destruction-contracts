"""Job 18. Wrap only the two upper crates. Retain both awnings and container stacks."""
SCENE = {
    "file": "rockthreeshifts.xml",
    "map": "hollowrockisland",
    "edits": [
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        {"remove_block": r'<group name="scripts" pos="-11\.7 0\.0 2\.8">'},
        {"replace": r'<group name="Sandbox" pos="-24\.7 2\.9 36\.8">',
         "with": '<group name="Additional vehicles" pos="-24.7 2.9 36.8">'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="3\.7 5\.3 -51\.2" rot="0\.0 70\.0 0\.0"/>'},
        {"remove_block": r'^\t<group name="multiplayer">'},
        {"cargo": r'<vox pos="4\.9 1\.2 -3\.7" rot="0\.0 93\.0 0\.0" prop="true" '
                  r'file="MOD/maps/hollowrockisland/assets/vox/crate_medium_fish_bluepop\.vox"/>',
         "body": "dc_shift_fish", "core": "dc_shift_fish_core"},
        {"cargo": r'<vox pos="1\.7 1\.5 8\.1" rot="0\.0 0\.0 0\.0" prop="true" '
                  r'file="BUILT-IN/vox/prop/crate_set\.vox" object="medium"/>',
         "body": "dc_shift_medium", "core": "dc_shift_medium_core"},
        {"append": [
            '<spawnpoint name="Dispatch arrival" pos="-43.8 4.2 15.3" rot="0 -35 0"/>',
            '<instance file="MOD/rockthreeshifts-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=rockthreeshifts"/>',
        ]},
    ],
}
