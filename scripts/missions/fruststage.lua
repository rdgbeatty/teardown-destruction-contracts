-- Job 9, fruststage: see docs/missions/fruststage.md. Job layer: fruststage-site.xml.
-- The stock stage, rig and front row stay where they stand. The scene spec tags the
-- pool table and wraps amp #2555 in its own dynamic body (cargo edit).
CareerCatalog = CareerCatalog or {}
CareerCatalog.fruststage = {
	sceneId = "demolitioncareerfruststage", file = "MOD/fruststage.xml",
	title = "Frustrum", sender = "Frustrum Nightclub", subject = "Load out the band",
	message = "The band has gone home. Take out the stage, clear the front row and save our amp if you can. The pool table is booked for tonight.",
	instructions = "Bring the lighting rig down below the 2.7 m line: the hanging light bar, both uprights and the crossbar. "
		.. "The gauge is measured from the club floor, even over the stage. Strip the raised timber deck and clear the "
		.. "front-row chairs and table down to 0.35 m. The backcloth and the side wall can stay. "
		.. "For extra pay, carry the amp off the stage, leave it intact inside the yellow square beside the pool table "
		.. "for two seconds, and keep the pool table where it stands. The club cabinet holds 10 fuel and 6 shells.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_stage_supply", name = "Club cabinet", items = { blowtorch = 10, shotgun = 6 } },
	},
	awards = {
		{ name = "Load out the band", required = true, points = 7, conditions = {
			{ kind = "height", name = "Lighting rig", zone = "dc_stage_rig", ground = "dc_stage_rig_floor", limit = 2.7 },
			{ kind = "footprint", name = "Stage deck", zone = "dc_stage_deck", ground = "dc_stage_deck_floor",
				cutoff = 0.25, share = 0.85, cell = 0.25 },
			{ kind = "height", name = "Front row", zone = "dc_stage_front", ground = "dc_stage_front_floor", limit = 0.35 },
		} },
		{ name = "Encore", required = false, points = 3, conditions = {
			-- #2555 amp, stage_and_instruments.vox. Body-local box x -0.4..0.5, y 0..1.1,
			-- z -0.3..0.3, derived from the survey bounds and the -5.4 degree stock turn
			-- (A141); the marks sit 0.05 m inside it.
			{ kind = "deliver", name = "Band amp", item = "dc_stage_amp", core = "dc_stage_amp_core",
				destination = "dc_stage_pad", place = "the yellow square", dwell = 2,
				points = { { -0.35, 0.05, -0.25 }, { 0.45, 0.05, 0.25 }, { -0.35, 1.05, 0.25 }, { 0.45, 1.05, -0.25 } } },
			{ kind = "seal", name = "Pool table", seals = "dc_stage_pool", count = 1, keep = 1 },
		} },
	},
}
