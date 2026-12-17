"""Isla Estocastica field lab tent. Keep the refiner tanks and the deck; tag the refiner."""
SCENE = {
    "file": "islatents.xml",
    "map": "islaestocastica",
    "edits": [
        {"remove_line": r'<spawnpoint name="spawn" pos="183\.0 2\.7 24\.6" rot="0\.0 -140\.0 0\.0"/>'},
        {"remove_line": r'<script pos="57\.7 0\.2 25\.2" rot="0\.0 0\.0 0\.0" file="sandbox\.lua"/>'},
        {"remove_line": r'<script pos="61\.30001 0\.2 8\.5" rot="0\.0 0\.0 0\.0" file="main\.lua"/>'},
        {"remove_block": r'^\t<group name="multiplayer">'},
        # #1983 lab_refiner_tanks, a static vox under "carib_destroy_target". Its stock
        # "explosive" tag stays; the seal tag is appended after it.
        {"tag": r'<vox tags="explosive" pos="23\.99999 5\.0 -23\.15003" [^>]*object="lab_refiner_tanks"',
         "tags": "dc_tents_refiner"},
        {"append": [
            '<spawnpoint name="Field lab deck edge" pos="-93.6 3.2 24" rot="0 90 0"/>',
            '<instance file="MOD/islatents-site.xml"/>',
            '<script file="MOD/scripts/career.lua" param0="scene=islatents"/>',
        ]},
    ],
}
