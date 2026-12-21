--!strict
-- Repairs a freshly inserted low-poly prop and files it in the place.
-- Run with the Roblox Studio MCP's execute_luau (datamodel_type "Edit") after
-- insert_asset. Fill in CONFIG first (values come from the prop's .json
-- sidecar, the insert result and games/<game>/game.json).
--
-- What it does:
--   * every MeshPart: shared palette texture, white Color, SmoothPlastic,
--     no SurfaceAppearance, single-sided, anchored, cheap collision
--   * upright, unrotated, and scaled to the expected height
--   * master copy in ServerStorage.LowPolyProps.<Game> (replaces one with the same name)
--   * one copy placed on the ground in front of the camera
-- Returns a small report table.

local CONFIG = {
	insertedPath = "game.Workspace.PineTree_0", -- insert_asset's insertedInstances[1].fullPath
	name = "PineTree_0",
	game = "default",
	paletteTextureId = "rbxassetid://0",
	expectedHeight = 13.39, -- studs, sidecar expected_size_studs.y
	sizeClass = "medium", -- small | medium | large
	assetId = "0",
	recipe = "pine_tree",
	seed = 0,
	tris = 0,
	yawCorrection = 0, -- degrees around Y if the importer turns props; measured once, see SKILL.md
	pivotOffset = nil :: { x: number, y: number, z: number }?, -- sidecar pivot_offset_studs (a grip, hinge or wall bracket); nil = bottom center
	placeCopy = true,
}

local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local function resolve(path: string): Instance?
	local node: Instance? = game
	for segment in string.gmatch(path, "[^%.]+") do
		if segment ~= "game" and node then
			node = node:FindFirstChild(segment)
		end
	end
	return node
end

local inserted = resolve(CONFIG.insertedPath)
assert(inserted, "inserted prop not found at " .. CONFIG.insertedPath)

-- Normalise to a Model holding the MeshParts.
local model: Model
if inserted:IsA("Model") then
	model = inserted
else
	model = Instance.new("Model")
	model.Parent = inserted.Parent
	inserted.Parent = model
end
model.Name = CONFIG.name

local parts: { MeshPart } = {}
for _, d in model:GetDescendants() do
	if d:IsA("MeshPart") then
		table.insert(parts, d)
	end
end
assert(#parts > 0, "no MeshParts in the inserted prop")

local fidelity = if CONFIG.sizeClass == "small" then Enum.CollisionFidelity.Box else Enum.CollisionFidelity.Hull
local warnings = {}
for _, p in parts do
	for _, child in p:GetChildren() do
		if child:IsA("SurfaceAppearance") then
			child:Destroy()
		end
	end
	p.TextureID = CONFIG.paletteTextureId
	p.Color = Color3.new(1, 1, 1)
	p.Material = Enum.Material.SmoothPlastic
	p.Anchored = true
	p.CastShadow = true
	local ok = pcall(function()
		p.DoubleSided = false
	end)
	if not ok then
		table.insert(warnings, "could not set DoubleSided")
	end
	ok = pcall(function()
		p.CollisionFidelity = fidelity
	end)
	if not ok then
		table.insert(warnings, "could not set CollisionFidelity")
	end
	pcall(function()
		p.RenderFidelity = Enum.RenderFidelity.Automatic
	end)
end
if #parts == 1 then
	-- The importer may turn the part; the geometry is authored upright, so clear it.
	local p = parts[1]
	p.CFrame = CFrame.new(p.Position) * CFrame.Angles(0, math.rad(CONFIG.yawCorrection), 0)
end

local function worldBounds(): (Vector3, Vector3)
	local lo = Vector3.new(math.huge, math.huge, math.huge)
	local hi = -lo
	for _, p in parts do
		local h = p.Size / 2
		for _, sx in { -1, 1 } do
			for _, sy in { -1, 1 } do
				for _, sz in { -1, 1 } do
					local w = p.CFrame:PointToWorldSpace(Vector3.new(h.X * sx, h.Y * sy, h.Z * sz))
					lo = lo:Min(w)
					hi = hi:Max(w)
				end
			end
		end
	end
	return lo, hi
end

-- Scale to the expected height (the importer's unit conversion varies).
local lo, hi = worldBounds()
local factor = CONFIG.expectedHeight / (hi.Y - lo.Y)
if math.abs(factor - 1) > 0.02 then
	model:ScaleTo(model:GetScale() * factor)
	lo, hi = worldBounds()
end

-- Pivot at bottom center, unrotated, or at the authored grip/hinge/bracket.
local center = (lo + hi) / 2
local pivotOffset = CONFIG.pivotOffset
if pivotOffset then
	local o = CFrame.Angles(0, math.rad(CONFIG.yawCorrection), 0)
		* Vector3.new(pivotOffset.x, pivotOffset.y, pivotOffset.z)
	model.WorldPivot = CFrame.new(center + o)
else
	model.WorldPivot = CFrame.new(center.X, lo.Y, center.Z)
end
local pivotAboveBottom = model.WorldPivot.Position.Y - lo.Y
local biggest = parts[1]
for _, p in parts do
	if p.Size.Magnitude > biggest.Size.Magnitude then
		biggest = p
	end
end
model.PrimaryPart = biggest
model:SetAttribute("LowPolyGame", CONFIG.game)
model:SetAttribute("LowPolyRecipe", CONFIG.recipe)
model:SetAttribute("LowPolySeed", CONFIG.seed)
model:SetAttribute("LowPolyTris", CONFIG.tris)
model:SetAttribute("LowPolyAssetId", CONFIG.assetId)

-- File the master copy.
local library = ServerStorage:FindFirstChild("LowPolyProps") or Instance.new("Folder")
library.Name = "LowPolyProps"
library.Parent = ServerStorage
local gameFolder = library:FindFirstChild(CONFIG.game) or Instance.new("Folder")
gameFolder.Name = CONFIG.game
gameFolder.Parent = library
local replaced = false
local old = gameFolder:FindFirstChild(CONFIG.name)
if old then
	old:Destroy()
	replaced = true
end

-- Place one copy on the ground in front of the camera.
local placedAt: Vector3? = nil
if CONFIG.placeCopy then
	local copy = model:Clone()
	local cam = workspace.CurrentCamera
	local look = cam.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
	local size = hi - lo
	local target = cam.CFrame.Position + flat * (math.max(size.X, size.Z) * 1.5 + 12)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { model, copy }
	local hit = workspace:Raycast(target + Vector3.new(0, 500, 0), Vector3.new(0, -1000, 0), params)
	local groundY = if hit then hit.Position.Y else 0
	copy:PivotTo(CFrame.new(target.X, groundY + pivotAboveBottom, target.Z))
	copy.Parent = workspace
	placedAt = copy:GetPivot().Position
end

model.Parent = gameFolder

ChangeHistoryService:SetWaypoint("Insert low-poly prop " .. CONFIG.name)

return {
	name = CONFIG.name,
	parts = #parts,
	sizeStuds = {
		x = math.round((hi - lo).X * 100) / 100,
		y = math.round((hi - lo).Y * 100) / 100,
		z = math.round((hi - lo).Z * 100) / 100,
	},
	scaleFactorApplied = if math.abs(factor - 1) > 0.02 then factor else 1,
	master = model:GetFullName(),
	replacedOldMaster = replaced,
	placedAt = placedAt and tostring(placedAt) or "not placed",
	warnings = warnings,
}
