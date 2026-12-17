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
	message = "Clear the veranda seating for breakfast. On the lower deck take out the shade, lamp, furniture and both screens. Leave a path to the water. We pay extra if both roof posts stay put.",
	instructions = "Move the sofa, table and sunbed before clearing the lower walk. The beam hangs from a protected post. Watch where it falls.",
	awards = {
		{ name = "Open the sun deck", required = true, points = 3, conditions = {
			{ kind = "height", name = "Sun deck", zone = "dc_beach_shade_zone", ground = "dc_beach_deck", limit = 0.8 },
			{ kind = "lane", name = "Deck walkway", cells = "dc_beach_lane", width = 1.5, headroom = 2 },
			{ kind = "height", name = "Veranda", zone = "dc_veranda_zone", ground = "dc_veranda_ground", limit = 0.5 },
		} },
		{ name = "Roof posts", required = false, points = 1, conditions = {
			{ kind = "seal", name = "Roof posts", seals = "dc_beach_post", count = 2, keep = 2 },
		} },
	},
}
