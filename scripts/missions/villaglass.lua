-- villaglass: see docs/missions/villaglass.md. Job layer: villaglass-site.xml.
-- The target is the stock greenhouse furniture in two planting areas; the bonus
-- seals are stock planters tagged by tools/scenes/villaglass.py. The footprint
-- grids are generated into the layer by tools/footprint_grid.py villaglass.
CareerCatalog = CareerCatalog or {}
CareerCatalog.villaglass = {
	sceneId = "demolitioncareervillaglass",
	file = "MOD/villaglass.xml",
	title = "Villa Gordon",
	sender = "Gordon Estate Grounds",
	subject = "Glass allowance",
	message = "We need the north beds and the first three tables along the south wall cleared for planting. Leave the other two south tables alone. We pay extra if the four planters on the middle table stay put.",
	instructions = "Clear 85% of each marked area above 0.4 m. Break up the tables or haul them through the west door. Watch where the pieces land. A pile in either row can undo your work. Torch fuel is by the door.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_villa_fuel", name = "Garden entrance cabinet", items = { blowtorch = 10 } },
	},
	awards = {
		{ name = "Clear both planting areas", required = true, points = 4, conditions = {
			{ kind = "footprint", name = "North beds", zone = "dc_villa_beds", ground = "dc_villa_beds_floor",
				cutoff = 0.4, share = 0.85, cell = 0.4 },
			{ kind = "footprint", name = "South starter row", zone = "dc_villa_starter", ground = "dc_villa_starter_floor",
				cutoff = 0.4, share = 0.85, cell = 0.4 },
		} },
		{ name = "Gardener's planters", required = false, points = 2, conditions = {
			{ kind = "seal", name = "Middle-table planters", seals = "dc_villa_keep", count = 4, keep = 4 },
		} },
	},
}
