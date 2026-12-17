-- Job 10, islatents: see docs/missions/islatents.md. Job layer: islatents-site.xml.
-- The refiner stands under the west end of the fly; its height is below the fly limit.
CareerCatalog = CareerCatalog or {}
CareerCatalog.islatents = {
	sceneId = "demolitioncareerislatents", file = "MOD/islatents.xml",
	title = "Isla Estocastica", sender = "Isla Estocastica Works", subject = "Under one roof",
	message = "We need the field lab open to the sky. Clear the benches and drums, put out any fires "
		.. "and leave the refiner where it stands for extra pay.",
	instructions = "Both green roof halves and their support bars come down below the gauge. "
		.. "Strip the lab tables and empty the drum strip along the south side. Any fire under the tent, "
		.. "deck included, must be out before handoff. The refiner tanks at the west end are explosive. "
		.. "The deck cabinet holds 10 fuel and 2 pipe bombs.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_tents_supply", name = "Deck cabinet", items = { blowtorch = 10, pipebomb = 2 } },
	},
	awards = {
		{ name = "Open the field lab", required = true, points = 7, conditions = {
			{ kind = "height", name = "Tent fly", zone = "dc_tents_fly", ground = "dc_tents_fly_ground", limit = 2.55 },
			{ kind = "footprint", name = "Lab island", zone = "dc_tents_lab", ground = "dc_tents_lab_ground",
				cutoff = 0.35, share = 0.9, cell = 0.25 },
			{ kind = "height", name = "Drum strip", zone = "dc_tents_drums", ground = "dc_tents_drums_ground", limit = 0.45 },
			{ kind = "fire", name = "Tent", zones = "dc_tents_fire" },
		} },
		{ name = "Cold shutdown", required = false, points = 3, conditions = {
			{ kind = "seal", name = "Refiner tanks", seals = "dc_tents_refiner", count = 1, keep = 1 },
		} },
	},
}
