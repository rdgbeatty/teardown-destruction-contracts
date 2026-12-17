-- Job 8. The harbour deck is optional even when a cut drops the chute on it.
CareerCatalog = CareerCatalog or {}
CareerCatalog.rockfishline = {
	sceneId = "demolitioncareerrockfishline", file = "MOD/rockfishline.xml",
	title = "Hollowrock Island", sender = "Hollowrock Fish Sorting", subject = "Catch of the day",
	message = "The last catch is in. We need the hall for nets. Strip the sorting line from the feed to the harbour, "
		.. "clear the oil drums and take down the west loading canopy. Leave the boardwalk open. "
		.. "The harbour master will pay extra if the deck stays in one piece.",
	instructions = "Use the loading bay to stage the cages before you drop the canopy. Leave the cave feed alone. "
		.. "Follow the belt upstairs and across the roof. Clear the yard, the span above the walk and the end over water. "
		.. "Watch the chute stand on the deck. The yard cabinet holds 15 fuel and 2 pipe bombs.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_fish_supply", name = "Yard cabinet", items = { blowtorch = 15, pipebomb = 2 } },
	},
	awards = {
		{ name = "Hall and loading bay", required = true, points = 2, conditions = {
			{ kind = "footprint", name = "Hall", zone = "dc_fish_hall", ground = "dc_fish_hall_ground",
				cutoff = 0.4, share = 0.85, cell = 0.3 },
			{ kind = "height", name = "Oil corner", zone = "dc_fish_oil", ground = "dc_fish_oil_ground", limit = 0.45 },
			{ kind = "height", name = "Loading canopy", zone = "dc_fish_bay", ground = "dc_fish_bay_ground", limit = 0.6 },
		} },
		{ name = "Upper floor and roof", required = true, points = 2, conditions = {
			{ kind = "height", name = "Upper room", zone = "dc_fish_upper", ground = "dc_fish_upper_ground", limit = 0.4 },
			{ kind = "height", name = "Roof run", zone = "dc_fish_roof", ground = "dc_fish_roof_ground", limit = 0.4 },
			{ kind = "height", name = "Stair-side belt", zone = "dc_fish_stair", ground = "dc_fish_stair_ground", limit = 0.4 },
		} },
		{ name = "Chute", required = true, points = 2, conditions = {
			{ kind = "height", name = "Quay yard", zone = "dc_fish_yard", ground = "dc_fish_yard_ground", limit = 0.6 },
			{ kind = "height", name = "Berth", zone = "dc_fish_berth", ground = "dc_fish_berth_ground", limit = 0.6 },
			{ kind = "lane", name = "Boardwalk", cells = "dc_fish_walk", width = 2, headroom = 2.2 },
			{ kind = "height", name = "High chute", zone = "dc_fish_span", ground = "dc_fish_span_ground", limit = 0.1 },
		} },
		{ name = "Harbour master", required = false, points = 3, conditions = {
			{ kind = "seal", name = "Boardwalk deck", seals = "dc_fish_deck", count = 1, keep = 1 },
		} },
	},
}
