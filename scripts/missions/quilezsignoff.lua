-- The night shift. Both stock rows must remain clear at the same handoff.
CareerCatalog = CareerCatalog or {}
CareerCatalog.quilezsignoff = {
	sceneId = "demolitioncareerquilezsignoff", file = "MOD/quilezsignoff.xml",
	title = "Quilez Security", sender = "Quilez Plant Engineering", subject = "The night shift",
	message = "Hand back the warehouse. Strip the office under the racks, drop the high stock, "
		.. "clear receiving and empty the side stack. Save our first consignment for the full premium.",
	instructions = "Move the marked container from receiving to the yellow square inside the entrance. "
		.. "Leave it there intact for the bonus. Watch where the high load falls. "
		.. "Clear the stock underneath, keep the centre free of fire and check both rows again before leaving. "
		.. "The entrance cabinet holds 25 fuel, 6 wires and 4 bombs.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_night_supply", name = "Entrance cabinet", items = { blowtorch = 25, wire = 6, bomb = 4 } },
	},
	awards = {
		{ name = "Warehouse handoff", required = true, points = 12, conditions = {
			{ kind = "height", name = "Office", zone = "dc_night_office", ground = "dc_night_office_floor", limit = 0.6 },
			{ kind = "height", name = "High stock", zone = "dc_night_high", ground = "dc_night_high_floor", limit = 3 },
			{ kind = "footprint", name = "Lower stock", zone = "dc_night_low", ground = "dc_night_low_floor",
				cutoff = 0.4, share = 0.85, cell = 0.25 },
			{ kind = "footprint", name = "Receiving", zone = "dc_night_in", ground = "dc_night_in_floor",
				cutoff = 0.4, share = 0.9, cell = 0.25 },
			{ kind = "height", name = "Side stack", zone = "dc_night_side", ground = "dc_night_side_floor", limit = 0.4 },
			{ kind = "fire", name = "Office and rack", zones = "dc_night_fire" },
		} },
		{ name = "First consignment", required = false, points = 6, conditions = {
			{ kind = "deliver", name = "Container", item = "dc_night_box", core = "dc_night_core",
				destination = "dc_night_pad", place = "the entrance square", dwell = 2,
				points = {
					{ -1.35, 0.05, -0.45 }, { 1.35, 0.05, -0.45 }, { -1.35, 0.05, 0.35 }, { 1.35, 0.05, 0.35 },
					{ -1.35, 1.85, -0.45 }, { 1.35, 1.85, -0.45 }, { -1.35, 1.85, 0.35 }, { 1.35, 1.85, 0.35 },
				} },
		} },
	},
}
