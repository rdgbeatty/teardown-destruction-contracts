# Job 14 · villapitlane · Villa Gordon. Job layer: villapitlane-site.xml.
# The targets (the eight trophy shelf runs and the pit straight) stay as the map
# has them; this spec only tags the west race car #3770 for the circuit bonus.
# Build with
#   python3 tools/career_scene.py villapitlane.xml
SCENE = {
    "file": "villapitlane.xml",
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
        # West race car #3770 (world 48.6 2.4 137.2), the first instance in
        # "Racing cars in racing garage". The east car #3771 (pos -16.0) is untagged.
        {"inline": r'<instance pos="0\.0 0\.0 0\.1" rot="0\.0 -140\.0 0\.0" file="BUILT-IN/prefab/vehicle/land/racingcar_red\.xml"',
         "vehicle": "dc_pit_car"},
        {"append": [
            # Villa Gordon's root "Everything" group transform; the layer and the
            # arrival are in that frame (see villapitlane-site.xml).
            '<group name="Pit lane frame" pos="46.3 -19.3 98.7" rot="0.0 -180.0 0.0">',
            # West end of the west display pad (world 44.4 2.4 135.4), facing the garage.
            '\t<spawnpoint name="Pit lane arrival" pos="1.9 21.7 -36.7" rot="0 90 0"/>',
            '\t<instance file="MOD/villapitlane-site.xml"/>',
            '</group>',
            '<script file="MOD/scripts/career.lua" param0="scene=villapitlane"/>',
        ]},
    ],
}
