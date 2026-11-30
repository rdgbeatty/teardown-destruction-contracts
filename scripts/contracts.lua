local officeSceneId = "demolitioncareerhq"
local officeFile = "MOD/main.xml"
local officeKey = "level.democareer.office."

-- Tools every contract starts with. Contracts with earnedTools also enable the
-- rank tools the host career has reached.
local starterKit = { sledge = true, spraycan = true, extinguisher = true }

-- Mail order is career order. Each contract unlocks after the previous one is
-- completed, which always records a best of at least its required points.
local contractOrder = {
	"marinaclearance", "beachshade", "leeboatslot", "villaglass", "mallaisle",
	"cullbus", "marinaboatdoor", "rockfishline", "fruststage", "islatents",
	"quilezbypass", "beachbar", "leeoffice", "villapitlane", "cullhalfhouse",
	"islaslipway", "frustmarket", "rockthreeshifts", "mallreopen", "quilezsignoff",
}

-- Condition kinds:
--   height  zone trigger, ground location, limit (m above ground)
--   lane    cells (trigger tag, ordered by tag value), width, headroom
--   seal    seals (shape tag), count (authored), keep (minimum intact)
--   fire    zones (trigger tag), all must be free of fire
-- A contract without a scene file is listed in the inbox once unlocked, but
-- cannot be launched yet. Its required and bonus budgets come from the catalog.
local contracts = {
	marinaclearance = {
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
	},
	beachshade = {
		sceneId = "demolitioncareerbeachshade",
		file = "MOD/beach.xml",
		title = "Muratori Beach",
		sender = "Muratori Beach Concessions",
		subject = "Last shade of summer",
		message = "The old sunshade on the bungalow jetty has to come down, and guests need a walkway through the timber screen to the end of the pier. Please keep the painted jetty rails in one piece.",
		instructions = "Watch where the canopy lands. It can block the walkway you just opened. Submit at the green handoff post.",
		awards = {
			{ name = "Open the jetty approach", required = true, points = 3, conditions = {
				{ kind = "height", name = "Sunshade", zone = "dc_beach_shade_zone", ground = "dc_beach_deck", limit = 0.8 },
				{ kind = "lane", name = "Jetty walkway", cells = "dc_beach_lane", width = 1.5, headroom = 2 },
			} },
			{ name = "Jetty rails", required = false, points = 1, conditions = {
				{ kind = "seal", name = "Rail seals", seals = "dc_beach_rail", count = 2, keep = 2 },
			} },
		},
	},

	-- Briefed contracts that still need their editable map import and job layer.
	leeboatslot = { title = "Lee Chemicals", sender = "Lee Chemicals Fishing Club", subject = "Gone fishing",
		message = "We need a boat opening through the fishing house. Take out either striped bay and clear the approach behind it. Our window frames in the other bay are worth keeping.",
		required = 4, bonus = 1, earnedTools = true },
	villaglass = { title = "Villa Gordon", sender = "Gordon Estate Grounds", subject = "Glass allowance",
		message = "Strip the marked side of the greenhouse while the gardener keeps working in the other half. Mind the three panes on the side we keep.",
		required = 4, bonus = 2, earnedTools = true },
	mallaisle = { title = "The Evertides Mall", sender = "Evertides Grocery", subject = "Aisle six is moving",
		message = "We are merging two aisles. Clear the marked shelf runs and open a cart route between them, then park our stock cart in the new end bay.",
		required = 5, bonus = 2, earnedTools = true },
	cullbus = { title = "Cullington", sender = "Cullington Transit", subject = "Keep the bus running",
		message = "The old shelter at the bus stop comes down, the boarding strip opens up, and the stop flag stays where passengers can find it.",
		required = 5, bonus = 2, earnedTools = true },
	marinaboatdoor = { title = "West Point Marina", sender = "Marina Operations", subject = "A boat needs daylight",
		message = "Open the boathouse water door, lower the old cradle, and float our boat out to the berth. Its varnished trim is the owner's pride.",
		required = 6, bonus = 2, earnedTools = true },
	rockfishline = { title = "Hollowrock Island", sender = "Hollowrock Fish Sorting", subject = "Catch of the day",
		message = "Retire the end of the fish conveyor. Bring the marked roller sections down into the painted pen in one piece if you can.",
		required = 6, bonus = 3, earnedTools = true },
	fruststage = { title = "Frustrum", sender = "Frustrum Nightclub", subject = "Load out the band",
		message = "Roll the band's speaker cabinet out to the street pad first, then tear out the stage deck and open a backstage exit.",
		required = 7, bonus = 3, earnedTools = true },
	islatents = { title = "Isla Estocastica", sender = "Isla Estocastica Works", subject = "Two roofs in the rain",
		message = "Close both work tents and put out the tray fires in each yard. Our workbenches would be nice to keep.",
		required = 7, bonus = 3, earnedTools = true },
	quilezbypass = { title = "Quilez Security", sender = "Quilez Plant Engineering", subject = "The press stays",
		message = "Retire the main conveyor and open a forklift bypass around the press. The press itself stays in service.",
		required = 8, bonus = 3, earnedTools = true },
	beachbar = { title = "Muratori Beach", sender = "Muratori Beach Concessions", subject = "Landward, please",
		message = "The tiki bar roof comes down, the jetty reopens, and the carved sign goes to the recovery pen in one piece.",
		required = 8, bonus = 3, earnedTools = true },
	leeoffice = { title = "Lee Chemicals", sender = "Lee Chemicals Facilities", subject = "Down one floor",
		message = "Strip the raised platform office in the factory, but keep the landing bay below usable when you are done.",
		required = 8, bonus = 4, earnedTools = true },
	villapitlane = { title = "Villa Gordon", sender = "Gordon Estate Garage", subject = "The last lap",
		message = "Open three pit gates for one last drive through the racing garage, then park the car in the finish box.",
		required = 9, bonus = 4, earnedTools = true },
	cullhalfhouse = { title = "Cullington", sender = "Cullington Builders", subject = "Half a house",
		message = "Take down the red walls and the scaffolding, but keep the green sample wall standing for buyers.",
		required = 9, bonus = 4, earnedTools = true },
	islaslipway = { title = "Isla Estocastica", sender = "Isla Estocastica Boatworks", subject = "The tide can come in",
		message = "Reopen the slipway from the boat workshop to the water and release our launch into the berth.",
		required = 10, bonus = 4, earnedTools = true },
	frustmarket = { title = "Frustrum", sender = "Frustrum Market Crew", subject = "Market morning",
		message = "Clear the square for market day. The monument base stays as it is.",
		required = 10, bonus = 4, earnedTools = true },
	rockthreeshifts = { title = "Hollowrock Island", sender = "Hollowrock Warehouse", subject = "Three shifts at Hollowrock",
		message = "We want the yard back one shift at a time: Shed 1, then Shed 2, then the loading dock.",
		required = 10, bonus = 4, earnedTools = true },
	mallreopen = { title = "The Evertides Mall", sender = "Evertides Management", subject = "Open before the doors do",
		message = "Work down from the top café to the car stage and out through the loading bay before opening time.",
		required = 11, bonus = 4, earnedTools = true },
	quilezsignoff = { title = "Quilez Security", sender = "Quilez Plant Engineering", subject = "Hand back the factory",
		message = "Recommission the safe factory from the receiving dock inward and bring the test pallet back through.",
		required = 12, bonus = 6, earnedTools = true },
}

local function contractIndex(id)
	for index, candidate in ipairs(contractOrder) do
		if candidate == id then
			return index
		end
	end
end

local function previousContract(id)
	local index = contractIndex(id)
	return index and index > 1 and contractOrder[index - 1] or nil
end

local function contractPlayable(contract)
	return contract.file ~= nil and contract.awards ~= nil
end

local function contractPoints(contract)
	if not contract.awards then
		return contract.required, contract.bonus
	end
	local required, bonus = 0, 0
	for _, award in ipairs(contract.awards) do
		if award.required then
			required = required + award.points
		else
			bonus = bonus + award.points
		end
	end
	return required, bonus
end

local function contractBudget(contract)
	local required, bonus = contractPoints(contract)
	return required + bonus
end

local function conditionSummary(condition)
	if condition.kind == "height" then
		return string.format("Lower %s to %.1f m", condition.name, condition.limit)
	elseif condition.kind == "lane" then
		return string.format("Open %s %.1f × %.1f m", condition.name, condition.width, condition.headroom)
	elseif condition.kind == "seal" then
		if condition.keep < condition.count then
			return string.format("Keep %d of %d %s", condition.keep, condition.count, condition.name)
		end
		return string.format("Keep all %d %s intact", condition.count, condition.name)
	elseif condition.kind == "fire" then
		return "Put out all fires: " .. condition.name
	end
	return condition.name
end

-- Public interface. Teardown runs each #include as its own chunk sharing only
-- globals, so the locals above stay private and this table is the module.
Contracts = {
	officeSceneId = officeSceneId,
	officeFile = officeFile,
	officeKey = officeKey,
	starterKit = starterKit,
	order = contractOrder,
	catalog = contracts,
	index = contractIndex,
	previous = previousContract,
	playable = contractPlayable,
	points = contractPoints,
	budget = contractBudget,
	conditionSummary = conditionSummary,
}
