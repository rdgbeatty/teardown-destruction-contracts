-- Job 16 · Keep her dry. See docs/missions/islaslipway.md and islaslipway-site.xml.
CareerCatalog = CareerCatalog or {}
CareerCatalog.islaslipway = {
	sceneId = "demolitioncareerislaslipway", file = "MOD/islaslipway.xml",
	title = "Isla Estocastica", sender = "Isla Estocastica Boatworks", subject = "Keep her dry",
	message = "Take the roof off above the blue boat, dismantle the engine shed and clear the old lounge and loose parts. "
		.. "Extra pay if the hull stays intact on its stand.",
	instructions = "Clear the canopy centre, including the lantern and high supports. Leave the wall pins alone. "
		.. "Unload the engine shed before dropping its roof. Move the armchair and couch out of the marked lounge. "
		.. "The tall yard light stands between the shed and the parts strip. The deck cabinet holds 20 fuel and 6 wires.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_slip_supply", name = "Deck cabinet", items = { blowtorch = 20, wire = 6 } },
	},
	awards = {
		{ name = "Strip the workshop", required = true, points = 10, conditions = {
			{ kind = "height", name = "Boat roof", zone = "dc_slip_roof", ground = "dc_slip_roof_floor", limit = 2.2 },
			{ kind = "height", name = "Engine shed", zone = "dc_slip_shed", ground = "dc_slip_shed_floor", limit = 0.65 },
			{ kind = "footprint", name = "Lounge", zone = "dc_slip_lounge", ground = "dc_slip_lounge_floor",
				cutoff = 0.3, share = 0.9, cell = 0.25 },
			{ kind = "height", name = "Parts yard", zone = "dc_slip_parts", ground = "dc_slip_parts_floor", limit = 0.45 },
		} },
		{ name = "Dry berth", required = false, points = 4, conditions = {
			{ kind = "seal", name = "Blue hull", seals = "dc_slip_hull", count = 1, keep = 1 },
		} },
	},
}
