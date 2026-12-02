-- beachshade: see docs/missions/beachshade.md.
CareerCatalog = CareerCatalog or {}
CareerCatalog.beachshade = {
	sceneId = "demolitioncareerbeachshade",
	file = "MOD/beach.xml",
	title = "Muratori Beach",
	sender = "Muratori Beach Concessions",
	subject = "Last shade of summer",
	message = "The old sunshade on the bungalow jetty has to come down, and guests need a walkway through the timber screen to the end of the pier. Please keep the painted jetty rails in one piece.",
	instructions = "Watch where the canopy lands. It can block the walkway you just opened. Submit at the green handoff post.",
	awards = {
		{ name = "Open the jetty approach", required = true, points = 3, conditions = {
			{ kind = "height", name = "Sunshade", zone = "dc_beach_shade_zone", ground = "dc_beach_deck", limit = 0.8 },
			{ kind = "lane", name = "Jetty walkway", cells = "dc_beach_lane", width = 1.5, headroom = 2 },
		} },
		{ name = "Jetty rails", required = false, points = 1, conditions = {
			{ kind = "seal", name = "Rail seals", seals = "dc_beach_rail", count = 2, keep = 2 },
		} },
	},
}
