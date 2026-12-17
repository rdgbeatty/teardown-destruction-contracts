-- marinaboatdoor: see docs/missions/marinaboatdoor.md. Job layer: marinaboatdoor-site.xml.
-- Targets are official West Point Marina geometry: the stock Boathouse (red
-- metal walls on a slipway), its jointed boat hanging frame, the props on its
-- walkways and repair bay, and the stock small motorboat on the slipway, which
-- tools/scenes/marinaboatdoor.py inlines so the job can tag it (A120).
-- Balanced at the job 7 minimum (23 points: sledge, spray can, extinguisher,
-- 20-fuel blowtorch, shotgun, planks, pipe bombs) plus the 15-fuel cabinet on
-- the landward apron. Layout and engine beliefs: docs/assumptions/job-marinaboatdoor.md.
CareerCatalog = CareerCatalog or {}
CareerCatalog.marinaboatdoor = {
	sceneId = "demolitioncareermarinaboatdoor",
	file = "MOD/marinaboatdoor.xml",
	title = "West Point Marina",
	sender = "Marina Operations",
	subject = "A boat needs daylight",
	message = "Our boat has sat on the slipway in the old Boathouse all winter. "
		.. "Cut a proper water door through the frontage, take down the rotten hanging frame over the slip, "
		.. "and float the boat out to the berth west of the slipway. Clear the walkways and repair bay, "
		.. "then haul the scrap away from the west wall. Extra pay if the hull stays intact.",
	instructions = "The frontage is red sheet metal: cut the door with the blowtorch or blast it, from the waterline up to the trim. "
		.. "Whatever falls into the slip blocks the launch channel, and wood floats. "
		.. "Try launching before dropping the frame. Park the boat upright in the berth and step off. "
		.. "Keep the outside scrap pile at or below half a metre. A 15-fuel cabinet stands on the landward apron by the door. "
		.. "If the boat sinks or breaks up, the job cannot be completed: abandon and accept it again. "
		.. "Bonus: bring the boat to the berth with its hull intact.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_mbd_fuel", name = "Fuel cabinet", items = { blowtorch = 15 } },
	},
	awards = {
		{ name = "Water door", required = true, points = 2, conditions = {
			{ kind = "lane", name = "Water door", cells = "dc_mbd_door", width = 3, headroom = 4.7 },
			{ kind = "height", name = "Hanging frame", zone = "dc_mbd_frame_zone", ground = "dc_mbd_frame_ground", limit = 0.1 },
		} },
		{ name = "Launch the boat", required = true, points = 2, conditions = {
			{ kind = "lane", name = "Launch channel", cells = "dc_mbd_channel", width = 2.6, headroom = 2.5 },
			{ kind = "deliver", name = "Boat", item = "dc_mbd_boat", destination = "dc_mbd_berth",
				place = "the berth", dwell = 2, tilt = 25,
				points = { { 0.1, -0.3, -2.7 }, { -0.85, -0.3, 2.1 }, { 1.05, -0.3, 2.1 }, { 0.1, 0.9, -0.3 } } },
		} },
		{ name = "Repair", required = true, points = 2, conditions = {
			{ kind = "footprint", name = "Bay and walkways", zone = "dc_mbd_bay", ground = "dc_mbd_bay_ground",
				cutoff = 0.4, share = 0.85, cell = 0.25 },
			{ kind = "height", name = "West scrap", zone = "dc_mbd_scrap_zone", ground = "dc_mbd_scrap_ground", limit = 0.5 },
		} },
		{ name = "Owner's pride", required = false, points = 2, conditions = {
			{ kind = "deliver", name = "Hull intact", item = "dc_mbd_boat", destination = "dc_mbd_berth",
				place = "the berth", core = "dc_mbd_hull", dwell = 2, tilt = 25,
				points = { { 0.1, -0.3, -2.7 }, { -0.85, -0.3, 2.1 }, { 1.05, -0.3, 2.1 }, { 0.1, 0.9, -0.3 } } },
		} },
	},
}
