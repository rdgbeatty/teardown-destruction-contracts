-- Job 13 · Down one floor. See docs/missions/leeoffice.md and leeoffice-site.xml.
CareerCatalog = CareerCatalog or {}
CareerCatalog.leeoffice = {
	sceneId = "demolitioncareerleeoffice", file = "MOD/leeoffice.xml",
	title = "Lee Chemicals", sender = "Lee Chemicals Facilities", subject = "Down one floor",
	message = "Take the long wall off the platform office and empty the lab. Clear the tank shelves underneath. "
		.. "Keep both green walls for the next tenant if you can.",
	instructions = "Cut the long wall and its metal liner. Strip the upstairs fittings and clear the shelves and "
		.. "explosive tanks below. If you drop anything through the floor, check below again for rubble and fires. "
		.. "The cabinet by the stairs holds 20 fuel and 4 wires. Leave both green walls in place for extra pay.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_office_supply", name = "Stair cabinet", items = { blowtorch = 20, wire = 4 } },
	},
	awards = {
		{ name = "Strip both floors", required = true, points = 8, conditions = {
			{ kind = "height", name = "Long wall", zone = "dc_office_wall", ground = "dc_office_wall_floor", limit = 0.55 },
			{ kind = "footprint", name = "Office fittings", zone = "dc_office_lab", ground = "dc_office_lab_floor",
				cutoff = 0.35, share = 0.90, cell = 0.25 },
			{ kind = "height", name = "Understorey", zone = "dc_office_lower", ground = "dc_office_lower_floor", limit = 0.45 },
			{ kind = "fire", name = "Lower shelves", zones = "dc_office_fire" },
		} },
		{ name = "Green return", required = false, points = 4, conditions = {
			{ kind = "seal", name = "Green walls", seals = "dc_office_green", count = 2, keep = 2 },
		} },
	},
}
