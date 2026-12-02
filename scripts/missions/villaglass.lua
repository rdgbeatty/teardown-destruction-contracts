-- villaglass: see docs/missions/villaglass.md. Job layer: villaglass-site.xml.
-- The planting-bay footprint grid is generated into the layer by
-- tools/footprint_grid.py villaglass.
CareerCatalog = CareerCatalog or {}
CareerCatalog.villaglass = {
	sceneId = "demolitioncareervillaglass",
	file = "MOD/villaglass.xml",
	title = "Villa Gordon",
	sender = "Gordon Estate Grounds",
	subject = "Glass allowance",
	message = "Strip the marked north side of the greenhouse: the potting benches, cold frames and glazed racks in the planting bay, and the orange dividing screen. The gardener keeps working in the other half, so mind the three gold panes on the side we keep.",
	instructions = "Falling racks and frames can cover ground you already cleared. A torch fuel cabinet stands by the door. Submit at the green handoff post by the door.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_villa_fuel", name = "Garden entrance cabinet", items = { blowtorch = 10 } },
	},
	awards = {
		{ name = "Strip the planting bay", required = true, points = 4, conditions = {
			{ kind = "footprint", name = "Planting bay", zone = "dc_villa_bay", ground = "dc_villa_bay_floor",
				cutoff = 0.4, share = 0.75, cell = 0.25 },
			{ kind = "height", name = "Dividing screen", zone = "dc_villa_screen_zone", ground = "dc_villa_screen_floor", limit = 1 },
		} },
		{ name = "Gardener's panes", required = false, points = 2, conditions = {
			{ kind = "seal", name = "retained panes", seals = "dc_villa_pane", count = 3, keep = 3 },
		} },
	},
}
