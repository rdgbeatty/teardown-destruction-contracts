-- Job 18. Both upper crates use their original stock origins. The fish
-- crate's voxel model is offset 0.1 m along X relative to its origin.
local function crateCorners(left, right)
	local points = {}
	for _, x in ipairs({ left, right }) do
		for _, y in ipairs({ 0, 1 }) do
			for _, z in ipairs({ -0.6, 0.6 }) do
				points[#points + 1] = { x, y, z }
			end
		end
	end
	return points
end

CareerCatalog = CareerCatalog or {}
CareerCatalog.rockthreeshifts = {
	sceneId = "demolitioncareerrockthreeshifts", file = "MOD/rockthreeshifts.xml",
	title = "Hollowrock Island", sender = "Hollowrock Warehouse", subject = "Three shifts at Hollowrock",
	message = "One crew left the awnings up, one left pallets under them and one blocked dispatch. Clear all three messes. We can still sell two marked crates if they arrive intact.",
	instructions = "Bring both awnings below 2.6 m. The top red container crosses the high stripe too. "
		.. "Clear the two end stacks and dispatch down to 0.35 m. For extra pay, park the marked fish crate "
		.. "inside the blue square and the other top crate inside the yellow square. Leave both at rest for two seconds.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_shift_supply", name = "Dock cabinet", items = { blowtorch = 20, wire = 6 } },
	},
	awards = {
		{ name = "Clear the dock", required = true, points = 10, conditions = {
			{ kind = "height", name = "Low awning", zone = "dc_shift_low", ground = "dc_shift_low_floor", limit = 2.6 },
			{ kind = "height", name = "High awning", zone = "dc_shift_high", ground = "dc_shift_high_floor", limit = 2.6 },
			{ kind = "height", name = "Pallet bank", zone = "dc_shift_bank", ground = "dc_shift_bank_floor", limit = 0.35 },
			{ kind = "height", name = "East stack", zone = "dc_shift_east", ground = "dc_shift_east_floor", limit = 0.35 },
			{ kind = "height", name = "Dispatch", zone = "dc_shift_dispatch", ground = "dc_shift_dispatch_floor", limit = 0.35 },
		} },
		{ name = "Cold chain", required = false, points = 4, conditions = {
			{ kind = "deliver", name = "Fish crate", item = "dc_shift_fish", core = "dc_shift_fish_core",
				destination = "dc_shift_blue", place = "the blue square", dwell = 2, points = crateCorners(-0.6, 0.8) },
			{ kind = "deliver", name = "Medium crate", item = "dc_shift_medium", core = "dc_shift_medium_core",
				destination = "dc_shift_yellow", place = "the yellow square", dwell = 2, points = crateCorners(-0.7, 0.7) },
		} },
	},
}
