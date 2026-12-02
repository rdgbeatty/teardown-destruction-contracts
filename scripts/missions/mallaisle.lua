-- mallaisle: see docs/missions/mallaisle.md. Job layer: mallaisle-site.xml.
CareerCatalog = CareerCatalog or {}
CareerCatalog.mallaisle = {
	sceneId = "demolitioncareermallaisle",
	file = "MOD/mallaisle.xml",
	title = "The Evertides Mall",
	sender = "Evertides Grocery",
	subject = "Aisle six is moving",
	message = "We are merging two aisles in the grocery stock room. Take out the two marked shelf runs and open a cart route from the doorway, through both runs and around the pillar, to the new end bay. Then park our orange stock cart inside the yellow outline.",
	instructions = "Shelving and cartons piled above knee height on a run still count, and debris in the corners blocks the cart route. Keep the cart clear of falling shelves. Shells are in the red cabinet by the door. Submit at the green handoff post.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_mall_shells", name = "Shell cabinet", items = { shotgun = 6 } },
	},
	awards = {
		{ name = "Merge the aisles", required = true, points = 5, conditions = {
			{ kind = "footprint", name = "Shelf run A", zone = "dc_mall_run_a", ground = "dc_mall_floor_a",
				cutoff = 0.4, share = 0.8, cell = 0.25 },
			{ kind = "footprint", name = "Shelf run B", zone = "dc_mall_run_b", ground = "dc_mall_floor_b",
				cutoff = 0.4, share = 0.8, cell = 0.25 },
			{ kind = "lane", name = "Cart dogleg", cells = "dc_mall_lane", width = 2, headroom = 2 },
		} },
		{ name = "Park the stock cart", required = false, points = 2, conditions = {
			-- Points are in the cart body's frame (mallaisle-site.xml): the four
			-- deck corners and the top of the handle.
			{ kind = "deliver", name = "Stock cart", item = "dc_mall_cart", destination = "dc_mall_bay",
				place = "the end bay", core = "dc_mall_cart_core", dwell = 2, tilt = 25,
				points = { { -0.5, 0.15, -0.3 }, { 0.5, 0.15, -0.3 }, { -0.5, 0.15, 0.3 }, { 0.5, 0.15, 0.3 }, { 0.45, 1.2, 0 } } },
		} },
	},
}
