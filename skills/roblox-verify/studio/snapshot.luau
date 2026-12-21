--[[
	Compact map of the place for orientation, cheaper than walking the tree:
	for each game service, its direct children with class and descendant count,
	plus the CollectionService tags in use. Run with execute_luau (Edit).
	Set DEPTH = 2 to also list grandchildren of folders and models.
]]

local HttpService = game:GetService("HttpService")
local CollectionService = game:GetService("CollectionService")

local DEPTH = 1
local MAX_CHILDREN = 40

local SERVICES = {
	"Workspace",
	"ReplicatedFirst",
	"ReplicatedStorage",
	"ServerScriptService",
	"ServerStorage",
	"StarterGui",
	"StarterPack",
	"StarterPlayer",
	"Lighting",
	"SoundService",
	"Teams",
}

local function describe(inst: Instance, depth: number): any
	local node: { [string]: any } = { n = inst.Name, c = inst.ClassName, d = #inst:GetDescendants() }
	if depth < DEPTH and (inst:IsA("Folder") or inst:IsA("Model") or inst:IsA("LuaSourceContainer")) then
		local kids = {}
		for i, child in inst:GetChildren() do
			if i > MAX_CHILDREN then
				table.insert(kids, { n = `… {#inst:GetChildren() - MAX_CHILDREN} more` })
				break
			end
			table.insert(kids, describe(child, depth + 1))
		end
		node.k = kids
	end
	return node
end

local out: { [string]: any } = {}
for _, name in SERVICES do
	local ok, service = pcall(game.GetService, game, name)
	if ok and service then
		local children = {}
		for i, child in service:GetChildren() do
			if child:IsA("Terrain") or child:IsA("Camera") then
				continue
			end
			if i > MAX_CHILDREN then
				table.insert(children, { n = `… {#service:GetChildren() - MAX_CHILDREN} more` })
				break
			end
			table.insert(children, describe(child, 1))
		end
		out[name] = children
	end
end

local roots = {}
for _, name in SERVICES do
	local ok, service = pcall(game.GetService, game, name)
	if ok and service then
		table.insert(roots, service)
	end
end
local tags = {}
for _, tag in CollectionService:GetAllTags() do
	local count = 0
	for _, inst in CollectionService:GetTagged(tag) do
		for _, root in roots do
			if inst:IsDescendantOf(root) then
				count += 1
				break
			end
		end
	end
	if count > 0 then -- skips tags that only Studio's own UI uses
		tags[tag] = count
	end
end

return HttpService:JSONEncode({ place = game.Name, placeId = game.PlaceId, tree = out, tags = tags })
