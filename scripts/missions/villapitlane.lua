-- Job 14, villapitlane: see docs/missions/villapitlane.md. Job layer: villapitlane-site.xml.
-- The targets are the stock shelf runs and the pit straight; the bonus car is the
-- stock west race car #3770, tagged dc_pit_car by tools/scenes/villapitlane.py.
CareerCatalog = CareerCatalog or {}
CareerCatalog.villapitlane = {
	sceneId = "demolitioncareervillapitlane", file = "MOD/villapitlane.xml",
	title = "Villa Gordon", sender = "Gordon Estate Garage", subject = "The last lap",
	message = "Strip both banks of trophy shelves. Leave us a clear pit straight and give the west race car "
		.. "one last run through the garage for a bonus.",
	instructions = "Bring all eight shelf runs on both side walls down to the floor, trophies included. "
		.. "Then sweep the pit straight between the displays and the door. Move the cars before the walls come down. "
		.. "For the bonus, drive the west race car through the three numbered gates and park it on the east display pad. "
		.. "Move the other car off that pad first. The cabinet by the west pad holds 20 fuel and 4 wires.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_pit_supply", name = "Pit cabinet", items = { blowtorch = 20, wire = 4 } },
	},
	awards = {
		{ name = "Strip the garage", required = true, points = 9, conditions = {
			{ kind = "height", name = "West shelves", zone = "dc_pit_west", ground = "dc_pit_west_floor", limit = 0.4 },
			{ kind = "height", name = "East shelves", zone = "dc_pit_east", ground = "dc_pit_east_floor", limit = 0.4 },
			{ kind = "lane", name = "Pit straight", cells = "dc_pit_lane", width = 5, headroom = 3, rubble = 0.3 },
		} },
		{ name = "Victory lap", required = false, points = 4, conditions = {
			{ kind = "circuit", name = "the west race car", vehicle = "dc_pit_car", gates = "dc_pit_gate",
				park = "dc_pit_park", place = "on the east display pad" },
		} },
	},
}
