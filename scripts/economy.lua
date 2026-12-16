-- Career economy rules (docs/ECONOMY.md). Pure: no engine calls, no registry.
-- Callers read the career record, pass it in, and write it back once.
--
--   Contract cash   paid.<id>: 0 unpaid, 1 fee paid, 2 fee and bonus paid
--   Rank cash       rankcash.<score>: 1 once the gRanks cash award is credited
--   Upgrades        upgrade.<tool>.<property>: purchased steps (not the value)
--   Shop revision   shoprev: +1 on every successful purchase
--
-- Requires contracts.lua and record.lua, and gRanks/gTools from the stock game.lua.
assert(Contracts and CareerRecord, "economy.lua: include contracts.lua and record.lua first")
local contractOrder = Contracts.order
local careerScore = CareerRecord.score
local contracts = Contracts.catalog
local contractPoints = Contracts.points

-- Dollars per contract, keyed by stable ID. Frozen once released: changing an
-- amount changes what an old save is owed. tools/core_tests/economy.py checks
-- that every contract has exactly one row.
local payouts = {
	marinaclearance = { fee = 50, bonus = 25 },
	beachshade = { fee = 50, bonus = 25 },
	leeboatslot = { fee = 100, bonus = 50 },
	villaglass = { fee = 100, bonus = 50 },
	mallaisle = { fee = 100, bonus = 50 },
	cullbus = { fee = 100, bonus = 50 },
	marinaboatdoor = { fee = 200, bonus = 100 },
	rockfishline = { fee = 200, bonus = 100 },
	fruststage = { fee = 200, bonus = 100 },
	islatents = { fee = 200, bonus = 100 },
	quilezbypass = { fee = 200, bonus = 100 },
	beachbar = { fee = 300, bonus = 150 },
	leeoffice = { fee = 300, bonus = 150 },
	villapitlane = { fee = 300, bonus = 150 },
	cullhalfhouse = { fee = 300, bonus = 150 },
	islaslipway = { fee = 300, bonus = 150 },
	frustmarket = { fee = 500, bonus = 250 },
	rockthreeshifts = { fee = 500, bonus = 250 },
	mallreopen = { fee = 500, bonus = 250 },
	quilezsignoff = { fee = 500, bonus = 250 },
}

-- Upgrade properties whose runtime effect the career applies. Others are listed
-- read-only until their effect is verified in game (docs/assumptions/economy.md).
local supportedProperties = { ammo = true }

local function isCount(value)
	return type(value) == "number" and value >= 0 and value % 1 == 0
end

-- The cash tier a contract's best has earned: 0 none, 1 fee, 2 fee and bonus.
local function eligibleTier(record, id)
	local contract = contracts[id]
	local payout = payouts[id]
	if not contract or not payout then
		return 0
	end
	local required, bonus = contractPoints(contract)
	local best = record["best." .. id] or 0
	if not (isCount(required) and required > 0 and isCount(bonus)) or best <= 0 then
		return 0
	end
	if best >= required + bonus and bonus > 0 then
		return 2
	elseif best >= required then
		return 1
	end
	return 0
end

-- Purchasable rows in a stable order: rank order, then each tool's upgrade
-- order. Row numbers index this list.
local function catalogRows()
	local rows = {}
	for _, rank in ipairs(gRanks) do
		local tool = rank.tool and gTools[rank.tool]
		if tool then
			for _, upgrade in ipairs(tool.upgrades or {}) do
				rows[#rows + 1] = { tool = rank.tool, toolName = tool.name, rankScore = rank.score,
					property = upgrade.id, name = upgrade.name, default = upgrade.default, max = upgrade.max,
					step = upgrade.step, price = upgrade.price }
			end
		end
	end
	return rows
end

local function maxSteps(row)
	if not (isCount(row.step) and row.step > 0 and isCount(row.default) and isCount(row.max)) then
		return 0
	end
	return math.max(0, math.ceil((row.max - row.default) / row.step))
end

local function upgradeKey(tool, property)
	return "upgrade." .. tool .. "." .. property
end

local function findRow(tool, property)
	for _, row in ipairs(catalogRows()) do
		if row.tool == tool and row.property == property then
			return row
		end
	end
end

local function rowValue(row, steps)
	return math.min(row.max, row.default + steps * row.step)
end

-- The economy fields of a record are consistent. Returns nil, or a reason.
-- Unknown well-formed fields are left alone (preserved by the writer).
local function check(record)
	for key, value in pairs(record) do
		local paidId = key:match("^paid%.(.+)$")
		if paidId then
			if not payouts[paidId] or not isCount(value) or value > 2 then
				return "The career record has an unknown contract payment (" .. key .. ")."
			end
		end
		local tool, property = key:match("^upgrade%.([a-z0-9_]+)%.([a-z0-9_]+)$")
		if key:match("^upgrade%.") then
			local row = tool and findRow(tool, property)
			if not row or not isCount(value) or value > maxSteps(row) then
				return "The career record has an impossible upgrade (" .. key .. ")."
			end
		end
	end
	if record.cash ~= nil and not isCount(record.cash) then
		return "The career record has an invalid cash amount."
	end
	return nil
end

-- Credits every contract tier and cash rank the record has earned but not been
-- paid. Mutates `record`. `currentId` is the contract just handed in (or nil at
-- HQ): its lines are kept apart from arrears. Returns the receipt:
--   { fee, bonus, rank, arrears, total, ranks = { { name, score, cash } } }
local function settle(record, currentId)
	local receipt = { fee = 0, bonus = 0, rank = 0, arrears = 0, total = 0, ranks = {} }
	for _, id in ipairs(contractOrder) do
		local payout = payouts[id]
		local paid = record["paid." .. id] or 0
		local tier = eligibleTier(record, id)
		if payout and tier > paid then
			local fee = (paid < 1 and tier >= 1) and payout.fee or 0
			local bonus = (paid < 2 and tier >= 2) and payout.bonus or 0
			if id == currentId then
				receipt.fee = receipt.fee + fee
				receipt.bonus = receipt.bonus + bonus
			else
				receipt.arrears = receipt.arrears + fee + bonus
			end
			record["paid." .. id] = tier
		end
	end
	local score = careerScore(record)
	for _, rank in ipairs(gRanks) do
		local key = "rankcash." .. rank.score
		if isCount(rank.cash) and rank.cash > 0 and rank.score <= score and record[key] ~= 1 then
			record[key] = 1
			receipt.rank = receipt.rank + rank.cash
			receipt.ranks[#receipt.ranks + 1] = { name = rank.name, score = rank.score, cash = rank.cash }
		end
	end
	receipt.total = receipt.fee + receipt.bonus + receipt.rank + receipt.arrears
	if receipt.total > 0 then
		record.cash = (record.cash or 0) + receipt.total
	end
	return receipt
end

-- Cash still on offer for a contract: the unpaid fee and unpaid bonus.
local function outstanding(record, id)
	local payout = payouts[id]
	if not payout then
		return 0, 0
	end
	local paid = record["paid." .. id] or 0
	return paid < 1 and payout.fee or 0, paid < 2 and payout.bonus or 0
end

local function ownedSteps(record, tool, property)
	return record[upgradeKey(tool, property)] or 0
end

-- The runtime capacity of a finite tool: default plus purchased steps, capped.
-- nil for a tool with no ammo upgrade.
local function capacity(record, toolId)
	local tool = gTools[toolId]
	for _, upgrade in ipairs(tool and tool.upgrades or {}) do
		if upgrade.id == "ammo" then
			local steps = record and ownedSteps(record, toolId, "ammo") or 0
			return math.min(upgrade.max, upgrade.default + steps * upgrade.step)
		end
	end
end

-- Shop rows for display, with the state of each:
--   locked (rank not reached), unavailable (effect not supported), maxed,
--   unaffordable, available.
local function offers(record)
	local score = careerScore(record)
	local cash = record.cash or 0
	local result = {}
	for index, row in ipairs(catalogRows()) do
		local steps = ownedSteps(record, row.tool, row.property)
		local offer = { row = index, tool = row.tool, toolName = row.toolName, property = row.property,
			name = row.name, rankScore = row.rankScore, price = row.price, value = rowValue(row, steps),
			steps = steps, maxSteps = maxSteps(row) }
		if steps < offer.maxSteps then
			offer.nextValue = rowValue(row, steps + 1)
		end
		if row.rankScore > score then
			offer.state = "locked"
		elseif not supportedProperties[row.property] then
			offer.state = "unavailable"
		elseif not offer.nextValue then
			offer.state = "maxed"
		elseif not (isCount(row.price) and row.price > 0) then
			offer.state = "unavailable"
		elseif cash < row.price then
			offer.state = "unaffordable"
		else
			offer.state = "available"
		end
		result[index] = offer
	end
	return result
end

local refusals = {
	stale = "Prices changed. Check the quote and try again.",
	row = "That equipment is not in the catalog.",
	locked = "Reach the rank for this tool first.",
	unavailable = "This upgrade is not available yet.",
	maxed = "This upgrade is already at its maximum.",
	unaffordable = "Not enough cash for this upgrade.",
}

-- Validates a purchase of one step of `row` quoted at shop revision `revision`
-- and applies it to `record`. Returns the offer bought, or nil and a reason.
-- On refusal the record is unchanged.
local function purchase(record, row, revision)
	if (record.shoprev or 0) ~= revision then
		return nil, refusals.stale
	end
	local offer = type(row) == "number" and offers(record)[row]
	if not offer then
		return nil, refusals.row
	end
	if offer.state ~= "available" then
		return nil, refusals[offer.state]
	end
	record.cash = (record.cash or 0) - offer.price
	record[upgradeKey(offer.tool, offer.property)] = offer.steps + 1
	record.shoprev = (record.shoprev or 0) + 1
	return offer
end

-- Public interface (module pattern: see contracts.lua).
Economy = {
	payouts = payouts,
	supported = supportedProperties,
	eligibleTier = eligibleTier,
	check = check,
	settle = settle,
	outstanding = outstanding,
	capacity = capacity,
	offers = offers,
	purchase = purchase,
	upgradeKey = upgradeKey,
}
