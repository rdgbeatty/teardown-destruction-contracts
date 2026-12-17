-- Job 12 · Last orders. The stock bar and sign stay at their original poses.
CareerCatalog = CareerCatalog or {}
CareerCatalog.beachbar = {
	sceneId = "demolitioncareerbeachbar", file = "MOD/beachbar.xml",
	title = "Muratori Beach", sender = "Muratori Beach Concessions", subject = "Last orders",
	message = "Close the tiki bar for good. Pull the roof down, strip the bar and clear the chairs from the apron. Save the little Scurvy Tom sign for our new place.",
	instructions = "Clear the roof below the 3 m stripe, then strip the counter and fittings. Keep rubble off the customer apron. "
		.. "For extra pay, free the hanging sign above the counter and leave it intact inside the yellow pad for two seconds. "
		.. "The beach cabinet holds 15 fuel and 3 bombs.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_bar_supply", name = "Beach cabinet", items = { blowtorch = 15, bomb = 3 } },
	},
	awards = {
		{ name = "Close the tiki bar", required = true, points = 8, conditions = {
			{ kind = "height", name = "Roof crown", zone = "dc_bar_roof", ground = "dc_bar_roof_floor", limit = 3 },
			{ kind = "footprint", name = "Bar and fittings", zone = "dc_bar_counter", ground = "dc_bar_counter_floor",
				cutoff = 0.45, share = 0.9, cell = 0.25 },
			{ kind = "lane", name = "Customer apron", cells = "dc_bar_apron", width = 5.5, headroom = 3, rubble = 0.35 },
		} },
		{ name = "Last orders", required = false, points = 3, conditions = {
			-- #679 scurvy_tom_small, local box (-1.2,0,-0.1) to (1.3,1.8,0).
			{ kind = "deliver", name = "Hanging sign", item = "dc_bar_sign", core = "dc_bar_core",
				destination = "dc_bar_pad", place = "the yellow pad", dwell = 2,
				points = { { -1.2, 0, -0.1 }, { 1.3, 0, -0.1 }, { -1.2, 1.8, 0 }, { 1.3, 1.8, 0 } } },
		} },
	},
}
