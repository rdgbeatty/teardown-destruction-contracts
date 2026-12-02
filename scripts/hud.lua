-- Job site HUD: the checklist panel, world markers, the result card and the
-- respawn countdown. Client only; reads the shared snapshot that job.lua
-- publishes.
assert(Contracts and OfficeUi, "hud.lua: include contracts.lua and office-ui.lua first")
local contractBudget = Contracts.budget
local officeText = OfficeUi.text

local function drawMarker(position, text, complete)
	local x, y, depth = UiWorldToPixel(position)
	if depth <= 0 or depth > 70 or x < 80 or x > UiWidth() - 80 or y < 25 or y > UiHeight() - 70 then
		return
	end
	UiPush()
	UiTranslate(x, y)
	UiAlign("center middle")
	UiFont("bold.ttf", 19)
	local width = UiGetTextSize(text)
	UiColor(0.07, 0.12, 0.13, 0.9)
	UiRoundedRect(width + 23, 31, 5)
	if complete then
		UiColor(0.60, 0.90, 0.71)
	else
		UiColor(1, 0.83, 0.54)
	end
	UiText(text)
	UiPop()
end

-- One row per award, or a header plus one row per condition when an award
-- bundles several conditions.
local function checklistRows(contract)
	local rows = {}
	for awardIndex, award in ipairs(contract.awards) do
		local status = shared.awards[awardIndex]
		local suffix = award.required and "" or " (bonus)"
		if #award.conditions == 1 then
			rows[#rows + 1] = { text = award.name .. suffix .. "  •  " .. status.conditions[1].text, pass = status.pass }
		else
			local kind = award.required and "Required" or "Bonus"
			rows[#rows + 1] = { text = string.format("%s +%d  %s", kind, award.points, award.name), pass = status.pass, bold = true }
			for conditionIndex, condition in ipairs(award.conditions) do
				local conditionStatus = status.conditions[conditionIndex]
				rows[#rows + 1] = { text = condition.name .. "  •  " .. conditionStatus.text, pass = conditionStatus.pass, indent = 16 }
			end
		end
	end
	return rows
end

local function drawResult(contract)
	local result = shared.result
	local budget = contractBudget(contract)
	UiPush()
	UiTranslate(UiCenter(), UiMiddle())
	UiAlign("center middle")
	UiColor(0.07, 0.12, 0.13, 0.96)
	UiRoundedRect(480, 178, 9)
	UiTranslate(0, -46)
	UiColor(0.60, 0.90, 0.71)
	UiFont("bold.ttf", 30)
	UiText("Contract complete")
	UiTranslate(0, 41)
	UiColor(0.94, 0.96, 0.92)
	UiFont("regular.ttf", 22)
	UiText(string.format("Run %d/%d   |   Best %d/%d   |   +%d career points",
		result.points, budget, result.best, budget, result.gained))
	UiTranslate(0, 46)
	UiText("Returning to headquarters")
	UiPop()
end

local function draw(contract)
	if shared.result then
		drawResult(contract)
		return
	end

	local rows = shared.awards and not shared.jobError and checklistRows(contract) or {}
	local supplies = shared.supplies or {}
	local height = shared.jobError and 172 or (88 + #rows * 26 + #supplies * 22)
	UiPush()
	UiTranslate(27, 28)
	UiAlign("left top")
	UiColor(0.07, 0.12, 0.13, 0.91)
	UiRoundedRect(470, height, 7)
	officeText(17, 13, 25, contract.title .. "  •  " .. contract.subject, true)
	if shared.jobError then
		UiWordWrap(430)
		officeText(17, 52, 18, shared.jobError, false, true)
	elseif shared.awards then
		local y = 49
		for _, row in ipairs(rows) do
			officeText(17 + (row.indent or 0), y, 18, row.text, row.bold, row.pass)
			y = y + 26
		end
		for _, line in ipairs(supplies) do
			officeText(17, y, 16, line, false, true)
			y = y + 22
		end
		local hint = shared.jobHint
		if not hint and shared.requiredLost then
			local lost = shared.lostName or "A required item"
			if IsMultiplayer() then
				hint = lost .. " was lost. The host can abandon at the red post and retry."
			else
				hint = lost .. " was lost. Abandon from the pause menu and accept the job again."
			end
		elseif not hint then
			hint = shared.requirementsMet and "Submit the job at the green handoff post."
				or "Complete the required work, then submit the job."
		end
		officeText(17, y + 6, 17, hint, true, true)
	end
	UiPop()

	if shared.markers and shared.handoffMarker and not shared.jobError then
		for _, marker in ipairs(shared.markers) do
			drawMarker(marker.pos, marker.text, marker.pass)
		end
		drawMarker(shared.handoffMarker, "Contract handoff", shared.requirementsMet)
	end
end

local function drawRespawn(seconds)
	UiPush()
	UiTranslate(UiCenter(), UiHeight() - 100)
	UiAlign("center middle")
	UiFont("bold.ttf", 24)
	UiText("Respawning in " .. seconds)
	UiPop()
end

-- Public interface (module pattern: see contracts.lua).
Hud = {
	draw = draw,
	drawRespawn = drawRespawn,
}
