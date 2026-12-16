-- Career finds per official map: what the inbox and the job HUD count and the
-- broad clue they show. Data only; the money comes from scripts/valuables.lua,
-- which pays only for a tagged body present in the loaded scene.
--
-- IDs, values and names mirror tools/scenes/_finds.py, which places them
-- (tools/tests/test_finds.py keeps the two in step). Every contract on a map
-- shares its pool: a find collected on one visit is gone on every visit.
-- Requires record.lua.
assert(CareerRecord, "finds.lua: include record.lua first")
local valuableRecordKey = CareerRecord.valuableKey

local sites = {
	westpointmarina = {
		contracts = { "marinaclearance", "marinaboatdoor" },
		finds = {
			{ id = "marina_painting1", value = 35, name = "Painting",
				clue = "The yacht club's collection is worth a look." },
			{ id = "dc_westpointmarina_computer", value = 50, name = "Harbour office computer",
				clue = "The harbour office by the south quay left a computer behind." },
			{ id = "dc_westpointmarina_vase", value = 100, name = "Community hall vase",
				clue = "Someone at the community hall keeps fine china in a side room." },
			{ id = "dc_westpointmarina_records", value = 150, name = "Box of harbour records",
				clue = "The harbour master stores old records upstairs." },
			{ id = "dc_westpointmarina_drill", value = 200, name = "Cordless drill",
				clue = "The east boatworks never locks its tool bench." },
		},
	},
	muratoribeach = {
		contracts = { "beachshade", "beachbar" },
		finds = {
			{ id = "dc_muratoribeach_lifering", value = 50, name = "Vintage life ring",
				clue = "An old life ring hangs below the sun deck." },
			{ id = "dc_muratoribeach_lamp", value = 100, name = "Designer bedside lamp",
				clue = "The bungalow bedroom was furnished by a designer." },
			{ id = "dc_muratoribeach_snorkel", value = 150, name = "Diver's snorkel",
				clue = "A diver left their kit on the western rocks." },
			{ id = "dc_muratoribeach_megaphone", value = 200, name = "Lifeguard megaphone",
				clue = "The lifeguard's megaphone ended up on the scrap pile north of the jetty." },
		},
	},
}

local function siteOf(contractId)
	for name, site in pairs(sites) do
		for _, id in ipairs(site.contracts) do
			if id == contractId then
				return name, site
			end
		end
	end
end

-- For a contract's map: finds still to collect, the total, and the clue of the
-- cheapest one left (nil when none are left or the map has none).
local function remaining(record, contractId)
	local _, site = siteOf(contractId)
	if not site then
		return 0, 0, nil
	end
	local left, clue, cheapest = 0, nil, nil
	for _, find in ipairs(site.finds) do
		if record[valuableRecordKey(find.id)] ~= 1 then
			left = left + 1
			if not cheapest or find.value < cheapest then
				cheapest = find.value
				clue = find.clue
			end
		end
	end
	return left, #site.finds, clue
end

-- Public interface (module pattern: see contracts.lua).
Finds = {
	sites = sites,
	siteOf = siteOf,
	remaining = remaining,
}
