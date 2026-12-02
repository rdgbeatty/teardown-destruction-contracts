-- leeboatslot: see docs/missions/leeboatslot.md. Job layer: leeboatslot-site.xml.
-- The crew opens either striped bay of the rebuilt fishing house (bays kind);
-- the window frames of the bay they leave standing are the bonus.
CareerCatalog = CareerCatalog or {}

-- Both conditions read the same bays, west to east.
local bays = {
	{ name = "Red bay", short = "Red", lane = "dc_lee_red_lane", frames = "dc_lee_red_frame" },
	{ name = "Blue bay", short = "Blue", lane = "dc_lee_blue_lane", frames = "dc_lee_blue_frame" },
}

CareerCatalog.leeboatslot = {
	sceneId = "demolitioncareerleeboatslot",
	file = "MOD/leeboatslot.xml",
	title = "Lee Chemicals",
	sender = "Lee Chemicals Fishing Club",
	subject = "Gone fishing",
	message = "We need a boat opening through the fishing house. Take out either striped bay and clear the approach behind it. Our window frames in the other bay are worth keeping.",
	instructions = "The torch cuts the steel straps and the winch bar fast; the sledge frees them by breaking the heavy posts. No fuel refill on site.",
	earnedTools = true,
	-- First torch job: the crew stock from earnedTools only (20 fuel at base
	-- capacity), no field refill and so no cabinet.
	supplies = {},
	awards = {
		{ name = "Boat opening", required = true, points = 4, conditions = {
			{ kind = "bays", mode = "open", name = "Boat opening", bays = bays, frames = 2, width = 2, headroom = 2, length = 3 },
		} },
		{ name = "Window frames", required = false, points = 1, conditions = {
			{ kind = "bays", mode = "spare", name = "Window frames", bays = bays, frames = 2, width = 2, headroom = 2, length = 3 },
		} },
	},
}
