-- Job 19 · Evertides. See docs/missions/mallreopen.md.
CareerCatalog = CareerCatalog or {}
CareerCatalog.mallreopen = {
	sceneId = "demolitioncareermallreopen", file = "MOD/mallreopen.xml",
	title = "The Evertides Mall", sender = "Evertides Management", subject = "Open before the doors do",
	message = "Three tenants are moving out on the same day. Strip the café, the showroom and the computer displays below. "
		.. "We pay extra for the TV wall and both little screens left in place.",
	instructions = "Upstairs, strip the café counter and seating. On this floor clear the showroom furniture and sales counter. "
		.. "Downstairs lower both the computer island and the window row. Check for falling rubble before handing in. "
		.. "The cabinet outside the showroom holds 20 fuel and 6 bombs.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_reopen_supply", name = "Mall cabinet", items = { blowtorch = 20, bomb = 6 } },
	},
	awards = {
		{ name = "Strip three shops", required = true, points = 11, conditions = {
			{ kind = "footprint", name = "Café", zone = "dc_reopen_cafe", ground = "dc_reopen_cafe_floor",
				cutoff = 0.35, share = 0.9, cell = 0.25 },
			{ kind = "footprint", name = "Show flat", zone = "dc_reopen_flat", ground = "dc_reopen_flat_floor",
				cutoff = 0.4, share = 0.85, cell = 0.25 },
			{ kind = "height", name = "Computer island", zone = "dc_reopen_island", ground = "dc_reopen_island_floor", limit = 0.3 },
			{ kind = "height", name = "Window display", zone = "dc_reopen_window", ground = "dc_reopen_window_floor", limit = 0.3 },
		} },
		{ name = "Keep broadcasting", required = false, points = 4, conditions = {
			{ kind = "seal", name = "TVs", seals = "dc_reopen_tv", count = 3, keep = 3 },
		} },
	},
}
