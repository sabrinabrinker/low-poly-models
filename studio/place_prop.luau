--!strict
-- Repairs a freshly inserted low-poly prop and files it in the place.
-- Run with the Roblox Studio MCP's execute_luau (datamodel_type "Edit") after
-- insert_asset. Fill in CONFIG first (values come from the prop's .json
-- sidecar, the insert result and games/<game>/game.json).
--
-- What it does:
--   * drops the package link and the extra nested Model the importer adds
--   * every MeshPart: shared palette texture, white Color, the game's material,
--     no SurfaceAppearance, single-sided, anchored, cheap collision
--   * recolourable furniture (CONFIG.tint): parts named Primary or Accent get a
--     TintMask SurfaceAppearance instead, and the model its colour attributes
--     (studio/FurnitureColors.luau). Setting a map to an asset ID makes Studio
--     upload a texture pack by itself, so this needs the user's yes first. A
--     SurfaceAppearance with the same maps in the library is copied instead of
--     made anew: place one piece, then the rest, and there is one pack at most.
--   * furniture (CONFIG.physics): the meshes stop colliding; boxes, placement
--     bounds and surfaces come from studio/FurniturePhysics.luau, which has to
--     be in ReplicatedStorage as the ModuleScript FurniturePhysics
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
	yawCorrection = 0, -- extra degrees around Y after the insert's own turn is cleared; 0 so far
	pivotOffset = nil :: { x: number, y: number, z: number }?, -- sidecar pivot_offset_studs (a grip, hinge or wall bracket); nil = bottom center
	attachments = {} :: { [string]: { x: number, y: number, z: number } }, -- sidecar attachments (seat, tabletop, shelf slots); measured from the pivot for furniture (physics), else from the box centre
	material = "SmoothPlastic", -- game.json style.material; "Plastic" shows no sharp glints on painted food
	-- two-channel furniture: { colorMap = "rbxassetid://..", roughnessMap = "rbxassetid://.." or "",
	-- primary = Color3, accent = Color3? }; nil = ordinary palette prop
	tint = nil :: { colorMap: string, roughnessMap: string, primary: Color3, accent: Color3? }?,
	physics = nil :: any, -- the sidecar's "physics" as a Luau table; nil = one collision shape for the mesh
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

-- Uploaded models come back as packages (a PackageLink) with the mesh one Model
-- deeper. Unlink, so an "undo changes" or package update can't wipe the repair,
-- and lift the parts to the top.
for _, d in model:GetDescendants() do
	if d:IsA("PackageLink") then
		d:Destroy()
	end
end
for _, p in parts do
	p.Parent = model
end
for _, d in model:GetChildren() do
	if d:IsA("Model") and #d:GetChildren() == 0 then
		d:Destroy()
	end
end

-- With CONFIG.physics the meshes never collide, so they get the cheapest shape too.
local fidelity = if CONFIG.sizeClass == "small" or CONFIG.physics
	then Enum.CollisionFidelity.Box
	else Enum.CollisionFidelity.Hull
local warnings = {}

-- One SurfaceAppearance per pair of maps, copied from the library when it has one.
local sharedSurface: SurfaceAppearance? = nil
local surfaceCopied = false
if CONFIG.tint then
	local props = ServerStorage:FindFirstChild("LowPolyProps")
	for _, d in if props then props:GetDescendants() else {} do
		if
			d:IsA("SurfaceAppearance")
			and d.ColorMap == CONFIG.tint.colorMap
			and d.RoughnessMap == CONFIG.tint.roughnessMap
		then
			sharedSurface = d:Clone()
			surfaceCopied = true
			break
		end
	end
	if not sharedSurface then
		local surface = Instance.new("SurfaceAppearance")
		surface.AlphaMode = Enum.AlphaMode.TintMask;
		-- the maps are writable for plugins and this script, not for game scripts
		(surface :: any).ColorMap = CONFIG.tint.colorMap;
		(surface :: any).RoughnessMap = CONFIG.tint.roughnessMap
		sharedSurface = surface
	end
end
for _, p in parts do
	for _, child in p:GetChildren() do
		if child:IsA("SurfaceAppearance") then
			child:Destroy()
		end
	end
	local tint = CONFIG.tint
	local channelColor: Color3? = nil
	if tint then
		for word in string.gmatch(p.Name, "[^_%.%s]+") do
			if word == "Primary" then
				channelColor = tint.primary
			elseif word == "Accent" then
				channelColor = tint.accent
			end
		end
	end
	if sharedSurface and channelColor then
		p.TextureID = ""
		local surface = sharedSurface:Clone()
		surface.Color = channelColor
		surface.Parent = p
	else
		if tint then
			table.insert(warnings, p.Name .. " is neither Primary nor Accent; it keeps its own colour")
		end
		p.TextureID = CONFIG.paletteTextureId
	end
	p.Color = Color3.new(1, 1, 1)
	p.Material = (Enum.Material :: any)[CONFIG.material]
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
-- insert_asset turns the whole model to face the camera. The geometry is authored
-- upright and every part carries the same turn, so take it out of all of them.
local turn = parts[1].CFrame.Rotation
local origin = CFrame.new(parts[1].Position)
local unturn = origin * CFrame.Angles(0, math.rad(CONFIG.yawCorrection), 0) * turn:Inverse() * origin:Inverse()
for _, p in parts do
	local off = turn:ToObjectSpace(p.CFrame.Rotation)
	if (off.LookVector - Vector3.new(0, 0, -1)).Magnitude > 0.001 or off.UpVector.Y < 0.999999 then
		table.insert(warnings, p.Name .. " is turned against " .. parts[1].Name)
	end
	p.CFrame = unturn * p.CFrame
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
local pivotPosition = Vector3.new(center.X, lo.Y, center.Z)
if pivotOffset then
	pivotPosition = center
		+ CFrame.Angles(0, math.rad(CONFIG.yawCorrection), 0)
			* Vector3.new(pivotOffset.x, pivotOffset.y, pivotOffset.z)
end
local pivotAboveBottom = pivotPosition.Y - lo.Y
local yaw = CFrame.Angles(0, math.rad(CONFIG.yawCorrection), 0)
local biggest = parts[1]
for _, p in parts do
	if p.Size.Magnitude > biggest.Size.Magnitude then
		biggest = p
	end
end
model.PrimaryPart = biggest
-- With a PrimaryPart the model pivots around that part's pivot and ignores
-- WorldPivot, so the offset has to live on the part (else props sink by half).
biggest.PivotOffset = biggest.CFrame:ToObjectSpace(CFrame.new(pivotPosition))
-- Named attachment points (offsets from the bounding-box center), on the biggest part.
local attachmentNames = {}
local attachmentOrigin = if CONFIG.physics then pivotPosition else center
for name, o in CONFIG.attachments do
	local old = biggest:FindFirstChild(name)
	if old and old:IsA("Attachment") then
		old:Destroy()
	end
	local att = Instance.new("Attachment")
	att.Name = name
	att.Position = biggest.CFrame:PointToObjectSpace(attachmentOrigin + yaw * Vector3.new(o.x, o.y, o.z))
	att.Parent = biggest
	table.insert(attachmentNames, name)
end
model:SetAttribute("LowPolyGame", CONFIG.game)
model:SetAttribute("LowPolyRecipe", CONFIG.recipe)
model:SetAttribute("LowPolySeed", CONFIG.seed)
model:SetAttribute("LowPolyTris", CONFIG.tris)
model:SetAttribute("LowPolyAssetId", CONFIG.assetId)
if CONFIG.tint then
	model:SetAttribute("PrimaryColor", CONFIG.tint.primary)
	if CONFIG.tint.accent then
		model:SetAttribute("AccentColor", CONFIG.tint.accent)
	end
end

if CONFIG.physics then
	local module = game:GetService("ReplicatedStorage"):FindFirstChild("FurniturePhysics", true)
	assert(module, "put studio/FurniturePhysics.luau in ReplicatedStorage first")
	local FurniturePhysics = (require :: any)(module)
	FurniturePhysics.build(model, CONFIG.physics)
	for _, problem in FurniturePhysics.problems(model) do
		table.insert(warnings, problem)
	end
end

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
	-- Studio cooks a new CollisionFidelity in the background: a clone made in the
	-- same step falls back to Default. Clone again until it matches the original.
	local function matches(copy: Model): boolean
		for _, d in copy:GetDescendants() do
			if d:IsA("MeshPart") and d.CollisionFidelity ~= parts[1].CollisionFidelity then
				return false
			end
		end
		return true
	end
	local copy = model:Clone()
	for _ = 1, 50 do
		if matches(copy) then
			break
		end
		copy:Destroy()
		task.wait(0.1)
		copy = model:Clone()
	end
	if not matches(copy) then
		table.insert(warnings, "placed copy lost its CollisionFidelity")
	end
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
	surfaceCopied = surfaceCopied,
	placedAt = placedAt and tostring(placedAt) or "not placed",
	attachments = attachmentNames,
	warnings = warnings,
}
