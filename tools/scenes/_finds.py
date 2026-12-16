"""Career finds: valuables placed on loose stock props, shared by every scene
built from the same official map (docs/ECONOMY.md, exploration budget).

Each find wraps one stock prop in a dynamic body tagged
`valuable=<id> value=<cash>` with a description, the way the stock Marina
painting is declared (career_scene.py "find" edit). Identity is the ID here,
never a handle, scene order or job. A later job on the same map (job 7 at the
marina, job 12 at the beach) adds `*find_edits("<map>")` to its spec and shares
the pool: a find collected on one visit is gone on every visit.

Keep scripts/finds.lua in step (tools/tests/test_finds.py checks it): IDs,
values and names here, clues there.

`line` is a regex for the prop's line in maps/<map>/main.xml (one match).
`pos` is the prop's world position (maptools.py), for the offline layout check
that no find sits in a job's measured volume, and for the test stand-ins.

Every placement is offline only: approach, visibility, clue and access have
not been seen in game (docs/assumptions/economy.md, A104 to A106).
"""

FINDS = {
    "westpointmarina": [
        # Stock: the painting in the yacht club (main.xml, already tagged).
        {"id": "marina_painting1", "value": 35, "stock": True, "pos": None},
        {"id": "dc_westpointmarina_computer", "value": 50, "name": "Harbour office computer",
         "where": "ground floor of the harbour office by the south quay, on the first desk",
         "line": r'<vox pos="-0\.2 0\.0 -0\.5" rot="0\.0 -90\.0 0\.0" prop="true" file="BUILT-IN/vox/furniture/office/office_supplies_set\.vox" object="computer"/>',
         "pos": [-7.2, 5.1, -49.7]},
        {"id": "dc_westpointmarina_vase", "value": 100, "name": "Community hall vase",
         "where": "a side room of the community hall (folketshus), on the living-room shelf",
         "line": r'object="vase_1"/>',
         "pos": [-103.8, 8.7, 26.7]},
        {"id": "dc_westpointmarina_records", "value": 150, "name": "Box of harbour records",
         "where": "upstairs in the harbour office, the top box of the stack by the whiteboard",
         "line": r'<vox pos="4\.2 0\.4 -3\.8" rot="0\.0 0\.0 0\.0" prop="true" file="BUILT-IN/vox/furniture/office/office_supplies_set\.vox" object="paperbox"/>',
         "pos": [-0.1, 8.2, -47.2]},
        {"id": "dc_westpointmarina_drill", "value": 200, "name": "Cordless drill",
         "where": "the east boatworks, the first of the two drills on the workbench",
         "line": r'<vox pos="-2\.85 1\.7 3\.6" rot="0\.0 75\.0 0\.0" prop="true" file="MOD/maps/westpointmarina/assets/vox/prop/drill\.vox" object="drill"/>',
         "pos": [129.8, 6.0, -66.5]},
    ],
    "muratoribeach": [
        {"id": "dc_muratoribeach_lifering", "value": 50, "name": "Vintage life ring",
         "where": "on its hook at the bungalow's east wall, below the sun deck",
         "line": r'object="buoyancy_ring"/>',
         "pos": [65.6, 4.2, 59.6]},
        {"id": "dc_muratoribeach_lamp", "value": 100, "name": "Designer bedside lamp",
         "where": "the bungalow bedroom, the lamp at the head of the bed nearest the kitchen",
         "line": r'<vox pos="23\.7 0\.2 1\.0" rot="0\.0 90\.0 0\.0" prop="true" file="BUILT-IN/vox/furniture/livingroom/livingroom_modern_set\.vox" object="lamp_1">',
         "pos": [56.9, 6.1, 63.4]},
        {"id": "dc_muratoribeach_snorkel", "value": 150, "name": "Diver's snorkel",
         "where": "the diver's kit on the western rocks, beside the fins",
         "line": r'object="snorkel"/>',
         "pos": [-56.76, 5.22, 78.07]},
        {"id": "dc_muratoribeach_megaphone", "value": 200, "name": "Lifeguard megaphone",
         "where": "on top of the scrap pile on the rocks north of the jetty",
         "line": r'object="megaphone"/>',
         "pos": [-22.16, 8.55, 95.46]},
    ],
}


def find_edits(map_name):
    """The scene-spec edits that place a map's finds."""
    return [{"find": f["line"], "id": f["id"], "value": f["value"], "name": f["name"]}
            for f in FINDS[map_name] if not f.get("stock")]
