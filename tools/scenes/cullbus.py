# Job 6 · cullbus · Cullington. Job layer: cullbus-site.xml.
# Build with: python3 tools/career_scene.py cullbus.xml
# The targets (the stock bus shelter and the Beige house garage) stay as the
# map has them; this spec only tags the stock seals. See cullbus-site.xml.
SCENE = {
    "file": "cullbus.xml",
    "map": "cullington",
    "edits": [
        # The map's main.lua and the sandbox controller and spawn point.
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<spawnpoint name="Spawnpoint" pos="-1\.8 4\.6 0\.5" rot="0\.0 -70\.0 0\.0"/>'},

        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'^\t<group name="multiplayer">'},

        # Required seal: the bus stop sign's pole (a plain voxbox; the sign plates
        # on top are a compound, whose children cannot be tagged, A61).
        {"tag": r'<voxbox name="sign pole" pos="-0\.1 0\.0 -0\.1" ', "tags": "dc_cullbus_sign"},
        # Bonus seals: the power pole south of the garage, whose line to the house
        # runs over the garage, and the two Beige house side fences: the west
        # return #1272 (x -55.1..-54.7, z 1.2..10.1) and the east run #1270
        # (z 14.2..21). The south run #1271 between them carries the side gate,
        # so it is deliberately left untagged.
        {"tag": r'<vox pos="-23\.9 4\.3 1\.8" rot="0\.0 0\.0 0\.0" file="BUILT-IN/vox/prop/industrial/electric_pole1\.vox">',
         "tags": "dc_cullbus_pole"},
        {"tag": r'<voxbox pos="-13\.3 0\.0 13\.6" rot="0\.0 0\.0 0\.0" size="89 24 4" ', "tags": "dc_cullbus_fence"},
        {"tag": r'<voxbox pos="6\.5 -0\.0 -2\.8" rot="0\.0 -180\.0 0\.0" size="68 24 4" ', "tags": "dc_cullbus_fence"},

        {"append": [
            # North end of the bus stop pad (top y 12.5), facing south (-Z) along
            # the curb towards the shelter. See cullbus-site.xml for the derivation.
            '<spawnpoint name="Bus stop arrival" pos="-39.6 12.5 -2.6" rot="0 0 0"/>',
            '<instance file="MOD/cullbus-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=cullbus"/>',
        ]},
    ],
}
