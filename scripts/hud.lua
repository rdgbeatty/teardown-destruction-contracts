-- Job site HUD: the checklist panel, the completion banner, world markers, the
-- result card and the respawn countdown. Client only; reads the shared
-- snapshot that job.lua publishes.
assert(Contracts and OfficeUi, "hud.lua: include contracts.lua and office-ui.lua first")
local contractBudget = Contracts.budget
local officeText = OfficeUi.text

-- Colours: done green, open amber, panel dark.
local green = { 0.22, 0.62, 0.36 }
local greenText = { 0.60, 0.90, 0.71 }
local amber = { 1, 0.83, 0.54 }
local panel = { 0.07, 0.12, 0.13 }

-- Seconds a row glows after it first passes, and the banner stays large after
-- the required work is first done.
local flashDuration = 1.5
local bannerLargeDuration = 6
-- Markers on screen and nearer than this are drawn where they are; open
-- objectives further away or off screen are pinned to the screen edge.
local markerRange = 70
local edgeMargin = 70

-- Client-side memory of what passed last frame, to time the flashes.
local seen = { rows = {}, flash = {}, requiredAt = nil }

local function color(c, alpha)
	UiColor(c[1], c[2], c[3], alpha or 1)
end

local function label(text, size, textColor, boxAlpha)
	UiFont("bold.ttf", size)
	local width = UiGetTextSize(text)
	color(panel, boxAlpha or 0.9)
	UiRoundedRect(width + 23, size + 12, 5)
	color(textColor)
	UiText(text)
end

-- A world marker. Open objectives that are off screen, behind the camera or
-- far away stay visible, pinned to the screen edge with an arrow and distance.
local function drawMarker(position, text, complete)
	local x, y, depth = UiWorldToPixel(position)
	local width, height = UiWidth(), UiHeight()
	local onScreen = depth > 0 and x >= edgeMargin and x <= width - edgeMargin
		and y >= edgeMargin and y <= height - edgeMargin
	if complete then
		if not onScreen or depth > markerRange then
			return
		end
		UiPush()
		UiTranslate(x, y)
		UiAlign("center middle")
		label(text, 16, greenText, 0.6)
		UiPop()
		return
	end

	local distance = VecLength(VecSub(position, GetCameraTransform().pos))
	if onScreen then
		UiPush()
		UiTranslate(x, y)
		UiAlign("center middle")
		label(depth > markerRange and string.format("%s  %d m", text, distance) or text, 19, amber)
		UiPop()
		return
	end

	-- Direction from the screen centre; a point behind the camera projects
	-- mirrored, so flip it.
	local dx, dy = x - width / 2, y - height / 2
	if depth <= 0 then
		dx, dy = -dx, -dy
	end
	if math.abs(dx) < 1e-3 and math.abs(dy) < 1e-3 then
		dy = 1
	end
	local scale = math.min((width / 2 - edgeMargin * 2) / math.max(math.abs(dx), 1e-3),
		(height / 2 - edgeMargin) / math.max(math.abs(dy), 1e-3))
	local arrow
	if math.abs(dx) * (height / 2) >= math.abs(dy) * (width / 2) then
		arrow = dx < 0 and "<" or ">"
	else
		arrow = dy < 0 and "^" or "v"
	end
	local message = string.format("%d m  %s", distance, text)
	if arrow == "<" or arrow == "^" then
		message = arrow .. "  " .. message
	else
		message = message .. "  " .. arrow
	end
	UiPush()
	UiTranslate(width / 2 + dx * scale, height / 2 + dy * scale)
	UiAlign("center middle")
	label(message, 18, amber)
	UiPop()
end

-- One row per award, or a header plus one row per condition when an award
-- bundles several conditions. `key` identifies a row for its flash.
local function checklistRows(contract)
	local rows = {}
	for awardIndex, award in ipairs(contract.awards) do
		local status = shared.awards[awardIndex]
		local suffix = award.required and "" or " (bonus)"
		if #award.conditions == 1 then
			rows[#rows + 1] = { key = awardIndex, text = award.name .. suffix .. "  •  " .. status.conditions[1].text,
				pass = status.pass }
		else
			local kind = award.required and "Required" or "Bonus"
			rows[#rows + 1] = { key = awardIndex, text = string.format("%s +%d  %s", kind, award.points, award.name),
				pass = status.pass, bold = true }
			for conditionIndex, condition in ipairs(award.conditions) do
				local conditionStatus = status.conditions[conditionIndex]
				rows[#rows + 1] = { key = awardIndex .. "." .. conditionIndex,
					text = condition.name .. "  •  " .. conditionStatus.text, pass = conditionStatus.pass, indent = 16 }
			end
		end
	end
	return rows
end

-- Remember when each row first passed, so it can glow for a moment.
local function updateFlashes(rows, now)
	for _, row in ipairs(rows) do
		if row.pass and seen.rows[row.key] == false then
			seen.flash[row.key] = now
		end
		seen.rows[row.key] = row.pass and true or false
	end
end

-- A tick mark drawn from two bars, so it does not depend on the font.
local function drawTick(x, y)
	UiPush()
	UiTranslate(x, y)
	UiAlign("left top")
	UiColor(1, 1, 1)
	UiPush()
	UiTranslate(1, 8)
	UiRotate(-45)
	UiRect(6, 3)
	UiPop()
	UiPush()
	UiTranslate(4, 12)
	UiRotate(45)
	UiRect(12, 3)
	UiPop()
	UiPop()
end

local function drawRow(row, y, now)
	local x = 11 + (row.indent or 0)
	if row.pass then
		local flash = seen.flash[row.key]
		local glow = flash and math.max(0, 1 - (now - flash) / flashDuration) or 0
		UiPush()
		UiTranslate(x, y - 2)
		UiAlign("left top")
		UiColor(green[1] + glow * 0.5, green[2] + glow * 0.35, green[3] + glow * 0.5, 0.95)
		UiRoundedRect(448 - (row.indent or 0), 24, 4)
		UiPop()
		drawTick(x + 6, y + 2)
		UiPush()
		UiTranslate(x + 26, y)
		UiAlign("left top")
		UiFont("bold.ttf", 18)
		UiColor(1, 1, 1)
		UiText(row.text)
		UiPop()
	else
		UiPush()
		UiTranslate(x + 26, y)
		UiAlign("left top")
		UiFont(row.bold and "bold.ttf" or "regular.ttf", 18)
		color(amber)
		UiText(row.text)
		UiPop()
		UiPush()
		UiTranslate(x + 6, y + 3)
		UiAlign("left top")
		UiColor(amber[1], amber[2], amber[3], 0.8)
		UiRect(14, 2)
		UiTranslate(0, 12)
		UiRect(14, 2)
		UiTranslate(0, -12)
		UiRect(2, 14)
		UiTranslate(12, 0)
		UiRect(2, 14)
		UiPop()
	end
end

-- The banner at the top centre: the countdown once everything passes, or the
-- hold-to-finish prompt once the required work is done.
local function drawBanner(now)
	local title, detail, large
	if shared.autoFinishIn then
		title = "All objectives complete"
		detail = string.format("Contract complete in %d", shared.autoFinishIn)
		large = true
	elseif shared.requirementsMet then
		title = "Required work done"
		detail = "Hold interact (E) to finish now, or keep going for the bonus"
		large = seen.requiredAt and now - seen.requiredAt < bannerLargeDuration
	else
		return
	end
	local hold = shared.finishHold
	UiPush()
	UiTranslate(UiCenter(), large and 120 or 40)
	UiAlign("center middle")
	local titleSize, detailSize = large and 40 or 22, large and 22 or 17
	local boxWidth = large and 760 or 620
	local boxHeight = (large and 112 or 66) + (hold and 22 or 0)
	UiPush()
	UiTranslate(0, boxHeight / 2 - (large and 34 or 20))
	color(panel, 0.93)
	UiRoundedRect(boxWidth, boxHeight, 9)
	color(green)
	UiTranslate(0, -boxHeight / 2 + 3)
	UiRect(boxWidth - 18, 5)
	UiPop()
	UiFont("bold.ttf", titleSize)
	color(greenText)
	UiText(title)
	UiTranslate(0, large and 44 or 27)
	UiFont("regular.ttf", detailSize)
	UiColor(0.94, 0.96, 0.92)
	UiText(detail)
	if hold then
		UiTranslate(0, large and 30 or 24)
		UiColor(1, 1, 1, 0.25)
		UiRect(300, 8)
		UiTranslate(-150, 0)
		UiAlign("left middle")
		color(greenText)
		UiRect(300 * hold, 8)
	end
	UiPop()
end

-- The cash lines of a handoff receipt (job.lua finish). Finds were banked when
-- they were picked up, so they are not part of it.
local function receiptLines(result)
	local lines = {}
	local parts = {}
	if (result.fee or 0) > 0 then
		parts[#parts + 1] = "Fee $" .. result.fee
	end
	if (result.bonusCash or 0) > 0 then
		parts[#parts + 1] = "Bonus $" .. result.bonusCash
	end
	if (result.arrears or 0) > 0 then
		parts[#parts + 1] = "Earlier work $" .. result.arrears
	end
	if #parts == 0 then
		parts[1] = "No new contract cash"
	end
	lines[1] = table.concat(parts, "   |   ")
	if (result.rankCash or 0) > 0 then
		lines[#lines + 1] = "Rank award $" .. result.rankCash .. "  (career score " .. (result.rankScores or "") .. ")"
	end
	lines[#lines + 1] = "Balance $" .. (result.cash or 0) .. "   |   Finds already banked"
	return lines
end

local function drawResult(contract)
	local result = shared.result
	local budget = contractBudget(contract)
	local cashLines = receiptLines(result)
	local height = (result.finishedBy and 214 or 186) + #cashLines * 28
	UiPush()
	UiTranslate(UiCenter(), UiMiddle())
	UiAlign("center middle")
	color(panel, 0.96)
	UiRoundedRect(640, height, 9)
	UiPush()
	UiTranslate(0, -height / 2 + 3)
	color(green)
	UiRect(622, 6)
	UiPop()
	UiTranslate(0, -height / 2 + 46)
	color(greenText)
	UiFont("bold.ttf", 40)
	UiText(result.allPass and "Contract complete: full marks" or "Contract complete")
	UiTranslate(0, 50)
	UiColor(0.94, 0.96, 0.92)
	UiFont("regular.ttf", 22)
	UiText(string.format("Run %d/%d   |   Best %d/%d   |   +%d career points",
		result.points, budget, result.best, budget, result.gained))
	if result.finishedBy then
		UiTranslate(0, 30)
		UiText("Finished by " .. result.finishedBy)
	end
	UiFont("regular.ttf", 20)
	for _, line in ipairs(cashLines) do
		UiTranslate(0, 28)
		UiText(line)
	end
	UiFont("regular.ttf", 22)
	UiTranslate(0, 40)
	UiText("Returning to headquarters")
	UiPop()
end

local function draw(contract)
	if shared.result then
		drawResult(contract)
		return
	end

	local now = GetTime()
	local rows = shared.awards and not shared.jobError and checklistRows(contract) or {}
	updateFlashes(rows, now)
	if shared.requirementsMet and not seen.requiredAt then
		seen.requiredAt = now
	elseif not shared.requirementsMet then
		seen.requiredAt = nil
	end

	local supplies = shared.supplies or {}
	local height = shared.jobError and 172 or (88 + #rows * 28 + (#supplies + (shared.finds and 1 or 0)) * 22)
	UiPush()
	UiTranslate(27, 28)
	UiAlign("left top")
	color(panel, 0.91)
	UiRoundedRect(470, height, 7)
	officeText(17, 13, 25, contract.title .. "  •  " .. contract.subject, true)
	if shared.jobError then
		UiWordWrap(430)
		officeText(17, 52, 18, shared.jobError, false, true)
	elseif shared.awards then
		local y = 49
		for _, row in ipairs(rows) do
			drawRow(row, y, now)
			y = y + 28
		end
		for _, line in ipairs(supplies) do
			officeText(17, y, 16, line, false, true)
			y = y + 22
		end
		if shared.finds then
			officeText(17, y, 16, string.format("Finds on this site: %d of %d left", shared.finds.left,
				shared.finds.total), false, true)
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
			if shared.autoFinishIn then
				hint = "Everything is green. Keep it that way while the job completes."
			elseif shared.requirementsMet then
				hint = "Hold interact (E) to finish, or go for the bonus."
			else
				hint = "Finish every amber item. The job completes when all are green."
			end
		end
		officeText(17, y + 6, 17, hint, true, true)
	end
	UiPop()

	if not shared.jobError then
		drawBanner(now)
		for _, marker in ipairs(shared.markers or {}) do
			drawMarker(marker.pos, marker.text, marker.pass)
		end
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
