-- Contract catalog core: career order, office constants and catalog helpers.
--
-- Module pattern (A2/A3): Teardown runs each #include as its own chunk, and
-- chunks share only globals. So every shared file keeps its internals local and
-- exports one global table at the bottom. Consumers copy what they use into
-- locals at the top. Register new exported tables in MODULE_EXPORTS in
-- tools/check_globals.py.
--
-- Mission data lives in scripts/missions/<id>.lua, one file per contract,
-- pulled in by scripts/mission-files.lua. Each mission file adds its entry to the
-- CareerCatalog registry global and reads no other module at its top level,
-- so each mission file stands alone (check_globals.py enforces this for
-- manifest members). The registry is created by whichever file runs first:
--     CareerCatalog = CareerCatalog or {}
--     CareerCatalog.<id> = { ... }

local officeSceneId = "demolitioncareerhq"
local officeFile = "MOD/main.xml"
local officeKey = "level.democareer.office."

-- Tools every contract starts with. Contracts with earnedTools also enable the
-- rank tools the host career has reached.
local starterKit = { sledge = true, spraycan = true, extinguisher = true }

-- Mail order is career order. Each contract unlocks after the previous one is
-- completed, which always records a best of at least its required points.
-- Every ID here needs a scripts/missions/<id>.lua file and an include line in
-- scripts/mission-files.lua.
local contractOrder = {
	"marinaclearance", "beachshade", "leeboatslot", "villaglass", "mallaisle",
	"cullbus", "marinaboatdoor", "rockfishline", "fruststage", "islatents",
	"quilezbypass", "beachbar", "leeoffice", "villapitlane", "cullhalfhouse",
	"islaslipway", "frustmarket", "rockthreeshifts", "mallreopen", "quilezsignoff",
}

-- Contract fields (see scripts/missions/beachshade.lua for a complete one):
--   sceneId, file        career scene ID and MOD/ scene file; both are needed to launch
--   title, sender, subject, message, instructions   inbox text
--   earnedTools          enable the rank tools the host career has reached
--   supplies             { { tag = body tag, name = HUD name, items = { toolId = amount } } }
--   awards               { { name, required, points, conditions = { condition, ... } } }
--   required, bonus      point budget of a catalog stub that has no awards yet
-- Each condition has a kind registered in scripts/objectives.lua (one file per
-- kind under scripts/conditions/) and the fields that kind documents.
local contracts = CareerCatalog or {}
CareerCatalog = contracts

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
	return contract.file ~= nil and contract.sceneId ~= nil and contract.awards ~= nil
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

-- Public interface.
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
}
