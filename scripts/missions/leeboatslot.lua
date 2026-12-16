-- leeboatslot: see docs/missions/leeboatslot.md. Job layer: leeboatslot-site.xml.
-- The target is the stock fishing house (turned 258 degrees): its triggers sit
-- in the house's own frame; the bonus seals are stock shapes tagged by
-- tools/scenes/leeboatslot.py.
CareerCatalog = CareerCatalog or {}
CareerCatalog.leeboatslot = {
	sceneId = "demolitioncareerleeboatslot",
	file = "MOD/leeboatslot.xml",
	title = "Lee Chemicals",
	sender = "Lee Chemicals Fishing Club",
	subject = "Gone fishing",
	message = "We are putting a boat slip through the old fishing house. Take the hut end off the platform, and open a slip from the water through the sign end to the land. Our fish sign and the two posts either side of the slip are worth keeping.",
	instructions = "The posts flanking the slip stand right at its edges, and the net hangs from the sign's beam: cut carefully. No fuel refill on site.",
	earnedTools = true,
	-- First torch job: the crew stock from earnedTools only (20 fuel at base
	-- capacity), no field refill and so no cabinet. The stock house is timber.
	supplies = {},
	awards = {
		{ name = "Boat slip", required = true, points = 4, conditions = {
			{ kind = "height", name = "Fishing hut", zone = "dc_lee_hut_zone", ground = "dc_lee_floor", limit = 0.8 },
			{ kind = "lane", name = "Boat slip", cells = "dc_lee_slip", width = 2, headroom = 2 },
		} },
		{ name = "Club sign and posts", required = false, points = 1, conditions = {
			{ kind = "seal", name = "Sign and slip posts", seals = "dc_lee_keep", count = 3, keep = 3 },
		} },
	},
}
