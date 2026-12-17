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
	message = "Take down the hut, open the boat slip and remove the far screen and its inland upright so we can cast from the end. We pay extra for keeping the fish sign and both waterside posts in place.",
	instructions = "Cut the screen short of the sign post. A stub beside the post can stay. Pull the boards away from the slip. No fuel refill on site.",
	earnedTools = true,
	-- First torch job: the crew stock from earnedTools only (20 fuel at base
	-- capacity), no field refill and so no cabinet. The stock house is timber.
	supplies = {},
	awards = {
		{ name = "Boat slip", required = true, points = 4, conditions = {
			{ kind = "height", name = "Fishing hut", zone = "dc_lee_hut_zone", ground = "dc_lee_floor", limit = 0.8 },
			{ kind = "lane", name = "Boat slip", cells = "dc_lee_slip", width = 2, headroom = 2 },
			{ kind = "height", name = "Casting end", zone = "dc_casting_zone", ground = "dc_casting_ground", limit = 0.6 },
		} },
		{ name = "Club sign and posts", required = false, points = 1, conditions = {
			{ kind = "seal", name = "Sign and slip posts", seals = "dc_lee_keep", count = 3, keep = 3 },
		} },
	},
}
