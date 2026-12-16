-- villaglass: see docs/missions/villaglass.md. Job layer: villaglass-site.xml.
-- The target is the stock greenhouse furniture in the north half; the bonus
-- seals are stock planters tagged by tools/scenes/villaglass.py. The footprint
-- grid is generated into the layer by tools/footprint_grid.py villaglass.
CareerCatalog = CareerCatalog or {}
CareerCatalog.villaglass = {
	sceneId = "demolitioncareervillaglass",
	file = "MOD/villaglass.xml",
	title = "Villa Gordon",
	sender = "Gordon Estate Grounds",
	subject = "Glass allowance",
	message = "Clear the north half of the greenhouse for new beds: every table, planter and pot north of the aisle, down to the tiles. The gardener keeps the south half, so mind the four planters on the middle table there.",
	instructions = "Break the tables or haul them out by the west door; whatever you knock to the floor still counts against the beds. The house glass is not part of the job. A torch fuel cabinet stands by the door.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_villa_fuel", name = "Garden entrance cabinet", items = { blowtorch = 10 } },
	},
	awards = {
		{ name = "Clear the north beds", required = true, points = 4, conditions = {
			{ kind = "footprint", name = "North beds", zone = "dc_villa_beds", ground = "dc_villa_beds_floor",
				cutoff = 0.4, share = 0.85, cell = 0.4 },
		} },
		{ name = "Gardener's planters", required = false, points = 2, conditions = {
			{ kind = "seal", name = "Middle-table planters", seals = "dc_villa_keep", count = 4, keep = 4 },
		} },
	},
}
