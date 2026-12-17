# Job 12 · Last orders. Preserve the two hanging joints on the small sign.
from _finds import find_edits

SCENE = {
    "file": "beachbar.xml",
    "map": "muratoribeach",
    "edits": [
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-47\.5 5\.3 16\.8" rot="0\.0 -70\.0 0\.0"/>'},
        {"remove_block": r'<group name="multiplayer">'},
        {"cargo": r'<vox [^>]*object="scurvy_tom_small">', "joints": 2,
         "body": "dc_bar_sign", "core": "dc_bar_core"},
        *find_edits("muratoribeach"),
        {"append": [
            '<spawnpoint name="Beach path" pos="-45.3 5.1 37.4" rot="0 125 0"/>',
            '<instance file="MOD/beachbar-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=beachbar"/>',
        ]},
    ],
}
