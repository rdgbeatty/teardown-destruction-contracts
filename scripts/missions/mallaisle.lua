-- mallaisle: see docs/missions/mallaisle.md. Job layer: mallaisle-site.xml.
-- The target is the stock pallet rack and the clutter in the stock room;
-- the layer adds the triggers, the cart, the bay tape and the cabinet.
CareerCatalog = CareerCatalog or {}
CareerCatalog.mallaisle = {
	sceneId = "demolitioncareermallaisle",
	file = "MOD/mallaisle.xml",
	title = "The Evertides Mall",
	sender = "Evertides Grocery",
	subject = "Aisle six is moving",
	message = "We are merging the two aisles of the grocery stock room. Take down the pallet rack that splits the west side, and open a cart route from the doorway through where it stood to the new end bay at the back. Then park our orange stock cart inside the yellow outline.",
	instructions = "The rack is steel: cut or shoot its uprights, and anything left piled above 0.6 m still counts. The pallet trucks, the tank and the fallen crates block the route until they are moved; the tank spills when broken. The forklift parked by the pillar can help. Shells are in the red cabinet by the door.",
	earnedTools = true,
	supplies = {
		{ tag = "dc_mall_shells", name = "Shell cabinet", items = { shotgun = 6 } },
	},
	awards = {
		{ name = "Merge the aisles", required = true, points = 5, conditions = {
			{ kind = "height", name = "Pallet rack", zone = "dc_mall_rack_zone", ground = "dc_mall_rack_floor", limit = 0.6 },
			{ kind = "lane", name = "Cart route", cells = "dc_mall_lane", width = 2, headroom = 2 },
		} },
		{ name = "Park the stock cart", required = false, points = 2, conditions = {
			-- Points are in the cart body's frame (mallaisle-site.xml): the four
			-- deck corners and the top of the handle.
			{ kind = "deliver", name = "Stock cart", item = "dc_mall_cart", destination = "dc_mall_bay",
				place = "the end bay", core = "dc_mall_cart_core", dwell = 2, tilt = 25,
				points = { { -0.5, 0.15, -0.3 }, { 0.5, 0.15, -0.3 }, { -0.5, 0.15, 0.3 }, { 0.5, 0.15, 0.3 }, { 0.45, 1.2, 0 } } },
		} },
	},
}
