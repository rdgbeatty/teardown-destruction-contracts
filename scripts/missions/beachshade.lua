-- beachshade: see docs/missions/beachshade.md. Job layer: beach-shade.xml.
-- The target is the stock bungalow sun deck; the roof-post seals are stock
-- shapes tagged by tools/scenes/beach.py.
CareerCatalog = CareerCatalog or {}
CareerCatalog.beachshade = {
	sceneId = "demolitioncareerbeachshade",
	file = "MOD/beach.xml",
	title = "Muratori Beach",
	sender = "Muratori Beach Concessions",
	subject = "Last shade of summer",
	message = "The old sunshade over the bungalow's sun deck has to come down, along with the deck furniture and the privacy screens, so guests can walk from the deck stair straight out to the water. Please leave the two roof posts beside the deck standing: they hold up the bungalow roof.",
	instructions = "The shade hangs from a beam off the roof post. Watch where it lands: it can block the walkway you just opened, and a swing at the beam can hit the post.",
	awards = {
		{ name = "Open the sun deck", required = true, points = 3, conditions = {
			{ kind = "height", name = "Sun deck", zone = "dc_beach_shade_zone", ground = "dc_beach_deck", limit = 0.8 },
			{ kind = "lane", name = "Deck walkway", cells = "dc_beach_lane", width = 1.5, headroom = 2 },
		} },
		{ name = "Roof posts", required = false, points = 1, conditions = {
			{ kind = "seal", name = "Roof posts", seals = "dc_beach_post", count = 2, keep = 2 },
		} },
	},
}
