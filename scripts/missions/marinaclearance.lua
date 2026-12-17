-- marinaclearance: see docs/missions/marinaclearance.md. Job layer: marina-yard.xml.
-- The target is the stock picnic shed in the harbour park; the shed floor's
-- footprint grid is generated into the layer by tools/footprint_grid.py marinaclearance.
CareerCatalog = CareerCatalog or {}
CareerCatalog.marinaclearance = {
	sceneId = "demolitioncareermarina",
	file = "MOD/marina.xml",
	title = "West Point Marina",
	sender = "Marina Operations",
	subject = "Make room at the dock",
	message = "The market opens tomorrow. Bring down the blue picnic shed and clear the middle strip for our first row of stalls. We pay extra for the rest of the floor.",
	instructions = "Pull both picnic tables out of the row before dropping the roof, or break them up with the sledge. Keep heaps off the strip.",
	awards = {
		{ name = "Picnic shed", required = true, points = 2, conditions = {
			{ kind = "height", name = "Picnic shed", zone = "dc_shed_zone", ground = "dc_shed_ground", limit = 0.8 },
			{ kind = "height", name = "Market strip", zone = "dc_market_zone", ground = "dc_market_ground", limit = 0.45 },
		} },
		{ name = "Clean floor", required = false, points = 1, conditions = {
			{ kind = "footprint", name = "Shed floor", zone = "dc_shed_floor", ground = "dc_shed_ground",
				cutoff = 0.4, share = 0.9, cell = 0.5 },
		} },
	},
}
