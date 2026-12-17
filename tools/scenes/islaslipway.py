"""Job 16. The blue workshop hull #1061 is a loose prop on the stock timber stand."""
SCENE = {
    "file": "islaslipway.xml",
    "map": "islaestocastica",
    "edits": [
        {"remove_line": r'<spawnpoint name="spawn" pos="183\.0 2\.7 24\.6" rot="0\.0 -140\.0 0\.0"/>'},
        {"remove_line": r'<script pos="57\.7 0\.2 25\.2" rot="0\.0 0\.0 0\.0" file="sandbox\.lua"/>'},
        {"remove_line": r'<script pos="61\.30001 0\.2 8\.5" rot="0\.0 0\.0 0\.0" file="main\.lua"/>'},
        {"remove_block": r'^\t<group name="multiplayer">'},
        {"tag": r'<vox pos="-4\.668 9\.1 -8\.751" [^>]*file="BUILT-IN/vox/vehicle/sea/motorboat_small_blue_light\.vox"',
         "tags": "dc_slip_hull"},
        {"append": [
            '<spawnpoint name="Workshop deck" pos="-23.55 10.6 -75.6" rot="0 90 0"/>',
            '<instance file="MOD/islaslipway-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=islaslipway"/>',
        ]},
    ],
}
