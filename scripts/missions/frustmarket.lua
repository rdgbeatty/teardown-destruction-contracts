-- Job 17, frustmarket: see docs/missions/frustmarket.md. Job layer: frustmarket-site.xml.
-- The stock tower, brick spur, fence and flat scaffold stay where they stand. The scene
-- spec tags the house9 window beside the tower and moves dumpster #491 off the fence line.
CareerCatalog = CareerCatalog or {}
CareerCatalog.frustmarket = {
	sceneId = "demolitioncareerfrustmarket", file = "MOD/frustmarket.xml",
	title = "Frustrum", sender = "Frustrum Market Crew", subject = "Market morning",
	message = "The old industrial yard is becoming a market. Take down the scaffold tower, open the boundary and clear the stack of scaffold parts. The neighbour would like their window back in one piece.",
	instructions = "Bring the scaffold tower down to 0.55 m, with the brick and fence ends under it. "
		.. "Lower the rest of the black brick spur to 0.5 m and the whole timber fence along the yard to 0.45 m. "
		.. "Strip the flat scaffold between the yellow corner posts and put out any fire there before handoff. "
		.. "The red gas tanks west of the posts are not part of the job. "
		.. "For extra pay, keep the house window beside the tower intact: a tower falling east will hit it. "
		.. "The yard cabinet holds 20 fuel and 6 wires.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_market_supply", name = "Yard cabinet", items = { blowtorch = 20, wire = 6 } },
	},
	awards = {
		{ name = "Open the market yard", required = true, points = 10, conditions = {
			{ kind = "height", name = "Scaffold tower", zone = "dc_market_tower", ground = "dc_market_tower_floor", limit = 0.55 },
			{ kind = "height", name = "Brick spur", zone = "dc_market_spur", ground = "dc_market_spur_floor", limit = 0.5 },
			{ kind = "height", name = "Boundary fence", zone = "dc_market_fence", ground = "dc_market_fence_floor", limit = 0.45 },
			{ kind = "footprint", name = "Flat pack", zone = "dc_market_flat", ground = "dc_market_flat_floor",
				cutoff = 0.25, share = 0.85, cell = 0.25 },
			{ kind = "fire", name = "Flat pack", zones = "dc_market_fire" },
		} },
		{ name = "Neighbour", required = false, points = 4, conditions = {
			{ kind = "seal", name = "Neighbour's window", seals = "dc_market_window", count = 1, keep = 1 },
		} },
	},
}
