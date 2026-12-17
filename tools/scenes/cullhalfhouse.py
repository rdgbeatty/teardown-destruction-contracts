"""Job 15 · Half a house. Keep the stock timber compounds and tag work light #1753."""
SCENE = {
    "file": "cullhalfhouse.xml",
    "map": "cullington",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint name="Spawnpoint" pos="-1\.8 4\.6 0\.5" rot="0\.0 -70\.0 0\.0"/>'},

        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},

        {"tag": r'<vox pos="-2\.0 0\.2 -4\.0" [^>]*file="BUILT-IN/vox/light/floor_spotlight_industrial_small\.vox"',
         "tags": "dc_half_light"},
        {"append": [
            '<spawnpoint name="Timber shell arrival" pos="3.5 12.6 -10.5" rot="0 -90 0"/>',
            '<instance file="MOD/cullhalfhouse-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=cullhalfhouse"/>',
        ]},
    ],
}
