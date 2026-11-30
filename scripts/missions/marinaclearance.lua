-- marinaclearance: see docs/MISSION_CATALOG.md.
CareerCatalog = CareerCatalog or {}
CareerCatalog.marinaclearance = {
	sceneId = "demolitioncareermarina",
	file = "MOD/marina.xml",
	title = "West Point Marina",
	sender = "Marina Operations",
	subject = "Make room at the dock",
	message = "Please clear the old service shed and dock kiosk so we can reopen the work yard. The timber rack can go too, if you have time.",
	instructions = "Use your sledge or the yard forklift. Submit the work at the green handoff post by the arrival point.",
	awards = {
		{ name = "Service shed", required = true, points = 1, conditions = {
			{ kind = "height", name = "Service shed", zone = "dc_shed_zone", ground = "dc_shed_ground", limit = 0.8 },
		} },
		{ name = "Dock kiosk", required = true, points = 1, conditions = {
			{ kind = "height", name = "Dock kiosk", zone = "dc_kiosk_zone", ground = "dc_kiosk_ground", limit = 0.8 },
		} },
		{ name = "Timber rack", required = false, points = 1, conditions = {
			{ kind = "height", name = "Timber rack", zone = "dc_rack_zone", ground = "dc_rack_ground", limit = 0.6 },
		} },
	},
}
