-- Career scene changes. Every level change goes through here, so the server
-- stops acting as soon as one is pending.
assert(Contracts, "transition.lua: include contracts.lua first")
local officeSceneId = Contracts.officeSceneId
local officeFile = Contracts.officeFile

local coopLayer = "careercoop"

local function go(sceneId, file)
	server.transitioning = true
	StartLevel(sceneId, file, IsMultiplayer() and coopLayer or "")
end

local function toOffice()
	go(officeSceneId, officeFile)
end

local function pending()
	return server.transitioning == true
end

-- Public interface (module pattern: see contracts.lua).
Transition = {
	go = go,
	toOffice = toOffice,
	pending = pending,
}
