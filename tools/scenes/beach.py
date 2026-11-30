# Job 2 · beachshade · Muratori Beach. Job layer: beach-shade.xml.
SCENE = {
    "file": "beach.xml",
    "map": "muratoribeach",
    "edits": [
        # Stock sandbox controllers and the sandbox spawn point.
        {"remove_line": r'<script file="sandbox\.lua"/>'},
        {"remove_line": r'<script [^>]*file="main\.lua"/>'},
        {"remove_line": r'<spawnpoint pos="-47\.5 5\.3 16\.8" rot="0\.0 -70\.0 0\.0"/>'},
        # Multiplayer ammo pickups and deathmatch spawns.
        {"remove_block": r'<group name="multiplayer">'},
        {"append": [
            '<spawnpoint name="Jetty arrival" pos="67.9 4.2 46.3" rot="0 0 0"/>',
            '<instance file="MOD/beach-shade.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=beachshade"/>',
        ]},
    ],
}
