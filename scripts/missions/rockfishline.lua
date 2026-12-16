-- rockfishline: see docs/missions/rockfishline.md (redesigned from the map 2026-12-16).
-- Catalog stub: listed in the inbox once unlocked, not launchable until it has
-- a scene file and awards.
CareerCatalog = CareerCatalog or {}
CareerCatalog.rockfishline = { title = "Hollowrock Island", sender = "Hollowrock Fish Sorting", subject = "Catch of the day",
	message = "The last catch is in and the sorting line is finished. Take it out end to end: the feed and riser in the hall, "
		.. "the run across the roof, and the chute over the quay. The harbour master wants the boardwalk under the chute "
		.. "left open, and in one piece if you can.",
	required = 6, bonus = 3, earnedTools = true }
