"""Job 9 · Load out the band (Frustrum club, house13). Keep the stage where it stands;
tag the pool table and make the stage amp #2555 a deliverable cargo body."""
SCENE = {
    "file": "fruststage.xml",
    "map": "frustrum",
    "edits": [
        {"remove_line": r'<script pos="-33\.6 10\.2 25\.0" rot="0\.0 0\.0 0\.0" file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="113\.3 0\.5 -10\.9" rot="0\.0 -134\.0 0\.0"/>'},
        # Heist alarm lights (no alarms in the career).
        {"remove_block": r'<script [^>]*file="alarmlight\.lua"', "count": "all"},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},
        # #2472 pooltable, a static vox in the club interior: the Encore seal.
        {"tag": r'<vox pos="2\.9 0\.3 -3\.1" rot="0\.0 0\.0 0\.0" file="MOD/maps/frustrum/assets/vox/barset\.vox" object="pooltable"/>',
         "tags": "dc_stage_pool"},
        # #2555 the stage amp (not guitar.vox's "amp" in house16): a loose prop vox with no
        # joints, wrapped in one dynamic body at its stock pose (A140).
        {"cargo": r'<vox [^>]*file="MOD/maps/frustrum/assets/vox/stage_and_instruments\.vox" object="amp"/>',
         "body": "dc_stage_amp", "core": "dc_stage_amp_core"},
        {"append": [
            '<spawnpoint name="Club floor by the seating" pos="-18.9 5.9 -2.4" rot="0 -135 0"/>',
            '<instance file="MOD/fruststage-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=fruststage"/>',
        ]},
    ],
}
