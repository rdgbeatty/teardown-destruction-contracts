-- cullbus: see docs/missions/cullbus.md. Job layer: cullbus-site.xml.
-- Targets are official Cullington geometry: the stock bus shelter (jointed
-- metal and glass props) and the Beige house garage (wood and plaster on a
-- masonry slab). The guaranteed route uses the blowtorch on the shelter's four
-- steel supports and the sledge on the glass and the garage. Balanced at the
-- job 6 minimum (18 points: sledge, spray can, extinguisher, 20-fuel blowtorch,
-- shotgun, planks) plus the 10-fuel cabinet across the street.
CareerCatalog = CareerCatalog or {}
CareerCatalog.cullbus = {
	sceneId = "demolitioncareercullbus",
	file = "MOD/cullbus.xml",
	title = "Cullington",
	sender = "Cullington Transit",
	subject = "Keep the bus running",
	message = "We have bought the garage lot behind the Cullington bus stop to widen the stop. "
		.. "Take down the old shelter and the garage, clear the painted boarding strip along the curb for the buses, "
		.. "and leave the bus stop sign exactly where it is. Passengers still need to find it.",
	instructions = "The shelter supports are steel: cut them with the blowtorch, flush with the pavement inside the strip. "
		.. "Break the glass and the timber and plaster garage with the sledge. "
		.. "The owner's car is still in the garage. A 10-fuel cabinet stands across the street. "
		.. "If the bus stop sign is damaged or knocked loose, the job cannot be completed. "
		.. "Bonus: clear the garage slab and leave the power pole and the neighbour's fence standing.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_cullbus_fuel", name = "Fuel cabinet", items = { blowtorch = 10 } },
	},
	awards = {
		{ name = "Clear the stop and the lot", required = true, points = 5, conditions = {
			{ kind = "height", name = "Shelter", zone = "dc_cullbus_shelter_zone", ground = "dc_cullbus_ground", limit = 0.6 },
			{ kind = "lane", name = "Boarding strip", cells = "dc_cullbus_strip", width = 2, headroom = 2.5 },
			{ kind = "height", name = "Garage", zone = "dc_cullbus_garage_zone", ground = "dc_cullbus_lot_ground", limit = 0.6 },
			{ kind = "seal", name = "Bus stop sign", seals = "dc_cullbus_sign", count = 1, keep = 1 },
		} },
		{ name = "Clean handover", required = false, points = 2, conditions = {
			{ kind = "footprint", name = "Garage slab", zone = "dc_cullbus_lot_footprint", ground = "dc_cullbus_lot_ground",
				cutoff = 0.2, share = 0.9, cell = 0.5 },
			{ kind = "seal", name = "Power pole", seals = "dc_cullbus_pole", count = 1, keep = 1 },
			{ kind = "seal", name = "Fence runs", seals = "dc_cullbus_fence", count = 2, keep = 2 },
		} },
	},
}
