-- Job 11 · Quilez Security. See docs/missions/quilezbypass.md.
CareerCatalog = CareerCatalog or {}
CareerCatalog.quilezbypass = {
	sceneId = "demolitioncareerquilezbypass", file = "MOD/quilezbypass.xml",
	title = "Quilez Security", sender = "Quilez Plant Engineering", subject = "The press stays",
	message = "We are retiring three short sections of line. Free the feed, cut back the elbow and strip the glass run. We pay extra for all three presses left in place.",
	instructions = "Move the safes first. Leave the belt inside the press and work in from both sides. "
		.. "Across the hall, clear the low glass line and its control edge. The high conveyor can stay. "
		.. "The aisle cabinet holds 20 fuel and 6 shells.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_qb_supply", name = "Aisle cabinet", items = { blowtorch = 20, shotgun = 6 } },
	},
	awards = {
		{ name = "Retire the lines", required = true, points = 8, conditions = {
			{ kind = "height", name = "Feed", zone = "dc_qb_feed", ground = "dc_qb_feed_ground", limit = 0.35 },
			{ kind = "height", name = "Elbow", zone = "dc_qb_elbow", ground = "dc_qb_elbow_ground", limit = 0.35 },
			{ kind = "footprint", name = "Glass line", zone = "dc_qb_glass", ground = "dc_qb_glass_ground",
				cutoff = 0.35, share = 0.9, cell = 0.25 },
		} },
		{ name = "Three presses", required = false, points = 3, conditions = {
			{ kind = "seal", name = "Presses", seals = "dc_qb_press", count = 3, keep = 3 },
		} },
	},
}
