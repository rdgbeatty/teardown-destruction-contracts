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
	message = "The old picnic shed in the harbour park has to go before the summer market moves in. Please take it down to its floor. If you have time, clear the rubble off the floor as well.",
	instructions = "Your sledge breaks the timber walls and the roof; the concrete floor stays. Heaps left standing on the floor count against the clean floor.",
	awards = {
		{ name = "Picnic shed", required = true, points = 2, conditions = {
			{ kind = "height", name = "Picnic shed", zone = "dc_shed_zone", ground = "dc_shed_ground", limit = 0.8 },
		} },
		{ name = "Clean floor", required = false, points = 1, conditions = {
			{ kind = "footprint", name = "Shed floor", zone = "dc_shed_floor", ground = "dc_shed_ground",
				cutoff = 0.4, share = 0.9, cell = 0.5 },
		} },
	},
}
