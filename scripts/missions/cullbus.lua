-- cullbus: see docs/missions/cullbus.md. Job layer: cullbus-site.xml.
-- The guaranteed route uses the blowtorch on the steel posts and timetable
-- legs and the sledge on the timber and glass. Balanced at the job 6 minimum
-- (18 points: sledge, spray can, extinguisher, 20-fuel blowtorch, shotgun,
-- planks) plus the 10-fuel cabinet across the street.
CareerCatalog = CareerCatalog or {}
CareerCatalog.cullbus = {
	sceneId = "demolitioncareercullbus",
	file = "MOD/cullbus.xml",
	title = "Cullington",
	sender = "Cullington Transit",
	subject = "Keep the bus running",
	message = "The old shelter at the Cullington bus stop has to come down so we can rebuild the stop. "
		.. "Clear the painted boarding strip along the curb for the buses, "
		.. "and leave the yellow stop flag exactly where it is. Passengers still need to find it.",
	instructions = "The shelter posts and timetable legs are steel: cut them with the blowtorch. "
		.. "Break the timber and glass with the sledge. Cut the posts inside the strip flush with the pavement. "
		.. "A 10-fuel cabinet stands across the street. If the stop flag is damaged or knocked loose, "
		.. "the job cannot be completed. Submit at the green handoff post.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_cullbus_fuel", name = "Fuel cabinet", items = { blowtorch = 10 } },
	},
	awards = {
		{ name = "Rebuild the stop", required = true, points = 5, conditions = {
			{ kind = "height", name = "Shelter", zone = "dc_cullbus_shelter_zone", ground = "dc_cullbus_ground", limit = 0.6 },
			{ kind = "lane", name = "Boarding strip", cells = "dc_cullbus_strip", width = 2, headroom = 2.5 },
			{ kind = "seal", name = "Stop flag", seals = "dc_cullbus_flag", count = 1, keep = 1 },
		} },
		{ name = "Shelter footprint", required = false, points = 2, conditions = {
			{ kind = "footprint", name = "Shelter footprint", zone = "dc_cullbus_footprint", ground = "dc_cullbus_ground",
				cutoff = 0.2, share = 0.9, cell = 0.25 },
		} },
	},
}
