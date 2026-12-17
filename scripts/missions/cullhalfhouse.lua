-- Job 15 · Half a house. See docs/missions/cullhalfhouse.md and cullhalfhouse-site.xml.
CareerCatalog = CareerCatalog or {}
CareerCatalog.cullhalfhouse = {
	sceneId = "demolitioncareercullhalfhouse", file = "MOD/cullhalfhouse.xml",
	title = "Cullington", sender = "Cullington Builders", subject = "Half a house",
	message = "Remove two sides of the timber shell and clear the slab for a new footprint. "
		.. "Shift the crates off the outside corner. Leave the hired work light intact and in place for extra pay.",
	instructions = "Cut the high planks and lower both marked wall runs. The short ends outside the marks can stay. "
		.. "Keep the central slab open. Heavy obstructions and loose piles over 45 cm count. "
		.. "The cabinet outside the house holds 4 wires and 4 boosters.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_half_supply", name = "Site cabinet", items = { wire = 4, booster = 4 } },
	},
	awards = {
		{ name = "Open the shell", required = true, points = 9, conditions = {
			{ kind = "height", name = "End wall", zone = "dc_half_end", ground = "dc_half_end_floor", limit = 0.55 },
			{ kind = "height", name = "Long return", zone = "dc_half_return", ground = "dc_half_return_floor", limit = 0.55 },
			-- The gauge starts 10 cm above concrete. Allow 45 cm from the slab surface.
			{ kind = "lane", name = "Slab", cells = "dc_half_slab", width = 6.15, headroom = 6.2, rubble = 0.35 },
			{ kind = "height", name = "Corner pile", zone = "dc_half_pile", ground = "dc_half_pile_floor", limit = 0.35 },
		} },
		{ name = "Work light", required = false, points = 4, conditions = {
			{ kind = "seal", name = "Site light", seals = "dc_half_light", count = 1, keep = 1 },
		} },
	},
}
