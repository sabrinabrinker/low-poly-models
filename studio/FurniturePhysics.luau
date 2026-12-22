--!strict
--[[
	FurniturePhysics: gives a furniture Model four separate things.

	1. What you see      the MeshParts; they no longer collide
	2. What you bump     invisible boxes "Solid" in the folder "Physics"
	3. What it occupies  the box "PlacementBounds": its footprint on the building
	                     grid and its height; never collides, never found by queries
	4. Where things go   Attachments "Surface_<name>" on the bounds, with the
	                     attributes Size (Vector2) and Clearance (0 = open above)

	Every offset is measured from the model's pivot (floor, middle of the
	footprint, front towards -Z, as the importer brings it in) and moves with Model:PivotTo. ScaleTo doesn't
	scale the Size and Clearance attributes: build again after scaling.

		FurniturePhysics.build(shelf, spec) -- spec = "physics" in the export's .json
		FurniturePhysics.decor(plush) -- a small thing players put on furniture
		local ok, why = FurniturePhysics.placeOn(plush, shelf, "Upper", Vector2.new(-0.8, 0), 0, decorations)
		local free = FurniturePhysics.isFree(shelf, target, otherFurniture)

	Picking: rays hit the Solid boxes, not the mesh, so a click goes through a
	table's legs or between two shelves. find(part) returns the model hit.
	Run placement checks on the server; a client may only preview them.
	Characters: also install studio/NoLadderClimb.client.luau, or players climb
	the thin tabletop and shelf boards like ladders. Avatars step onto anything
	up to 1.9 studs high (chair seats, the basket); 2.1 and more stops them.
]]

export type Spec = {
	footprint: { number }, -- width, depth in studs
	height: number,
	wall: boolean?,
	boxes: { { number } }, -- x, y, z of the centre, then width, height, depth
	surfaces: { { any } }, -- name, x, y, z, width, depth, clearance (0 = open)
}

local FurniturePhysics = {}

FurniturePhysics.Tag = "Furniture"
local EPS = 0.01

local function ghost(name: string, size: Vector3, cframe: CFrame): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cframe
	p.Anchored = true
	p.Transparency = 1
	p.CastShadow = false
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	return p
end

local function boundsOf(model: Model): BasePart?
	local folder = model:FindFirstChild("Physics")
	local bounds = folder and folder:FindFirstChild("PlacementBounds")
	return if bounds and bounds:IsA("BasePart") then bounds else nil
end

-- Replaces what a former build made. The meshes keep their look and stop colliding.
function FurniturePhysics.build(model: Model, spec: Spec): Folder
	local old = model:FindFirstChild("Physics")
	if old then
		old:Destroy()
	end
	local pivot = model:GetPivot()
	local folder = Instance.new("Folder")
	folder.Name = "Physics"
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide = false
			d.CanTouch = false
			-- a thing without boxes is picked by its own mesh
			d.CanQuery = #spec.boxes == 0
		end
	end
	for _, b in spec.boxes do
		local solid = ghost("Solid", Vector3.new(b[4], b[5], b[6]), pivot * CFrame.new(b[1], b[2], b[3]))
		solid.CanCollide = true
		solid.CanQuery = true
		solid.Parent = folder
	end
	local size = Vector3.new(spec.footprint[1], spec.height, spec.footprint[2])
	local bounds = ghost("PlacementBounds", size, pivot * CFrame.new(0, spec.height / 2, 0))
	for _, s in spec.surfaces do
		local a = Instance.new("Attachment")
		a.Name = "Surface_" .. s[1]
		a.Position = Vector3.new(s[2], s[3] - spec.height / 2, s[4])
		a:SetAttribute("Size", Vector2.new(s[5], s[6]))
		a:SetAttribute("Clearance", s[7])
		a.Parent = bounds
	end
	bounds:SetAttribute("Wall", spec.wall == true)
	bounds.Parent = folder
	folder.Parent = model
	model:AddTag(FurniturePhysics.Tag)
	return folder
end

-- A small decoration: never blocks anyone, can still be picked, has its own bounds.
function FurniturePhysics.decor(model: Model): Folder
	local old = model:FindFirstChild("Physics")
	if old then
		old:Destroy()
	end
	local pivot = model:GetPivot()
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			local toPivot = pivot:ToObjectSpace(d.CFrame)
			local h = d.Size / 2
			local r, u, b = toPivot.RightVector * h.X, toPivot.UpVector * h.Y, toPivot.LookVector * h.Z
			local reach = r:Abs() + u:Abs() + b:Abs()
			lo = lo:Min(toPivot.Position - reach)
			hi = hi:Max(toPivot.Position + reach)
		end
	end
	local width = 2 * math.max(math.abs(lo.X), hi.X)
	local depth = 2 * math.max(math.abs(lo.Z), hi.Z)
	return FurniturePhysics.build(model, { footprint = { width, depth }, height = hi.Y, boxes = {}, surfaces = {} })
end

-- The furniture or decoration a picked part belongs to.
function FurniturePhysics.find(part: Instance?): Model?
	local node = part
	while node do
		if node:IsA("Model") and node:HasTag(FurniturePhysics.Tag) then
			return node
		end
		node = node.Parent
	end
	return nil
end

-- Do two upright boxes share space? Touching sides don't count.
local function overlap(a: CFrame, sa: Vector3, b: CFrame, sb: Vector3): boolean
	if math.abs(a.Y - b.Y) >= (sa.Y + sb.Y) / 2 - EPS then
		return false
	end
	local gap = b.Position - a.Position
	for _, axis in { a.RightVector, a.LookVector, b.RightVector, b.LookVector } do
		local reach = (
			math.abs(axis:Dot(a.RightVector)) * sa.X
			+ math.abs(axis:Dot(a.LookVector)) * sa.Z
			+ math.abs(axis:Dot(b.RightVector)) * sb.X
			+ math.abs(axis:Dot(b.LookVector)) * sb.Z
		) / 2
		if math.abs(axis:Dot(gap)) >= reach - EPS then
			return false
		end
	end
	return true
end

-- Would the model, with its pivot at target, keep clear of the others?
function FurniturePhysics.isFree(model: Model, target: CFrame, others: { Model }): (boolean, Model?)
	local bounds = boundsOf(model)
	assert(bounds, model.Name .. " has no PlacementBounds; call build first")
	local at = target * CFrame.new(0, bounds.Size.Y / 2, 0)
	for _, other in others do
		local theirs = boundsOf(other)
		if other ~= model and theirs and overlap(at, bounds.Size, theirs.CFrame, theirs.Size) then
			return false, other
		end
	end
	return true, nil
end

-- The nearest pose whose footprint edges lie on grid lines, turned in quarter steps.
function FurniturePhysics.snap(model: Model, position: Vector3, quarterTurns: number, step: number): CFrame
	local bounds = boundsOf(model)
	assert(bounds, model.Name .. " has no PlacementBounds; call build first")
	local odd = quarterTurns % 2 == 1
	local w = if odd then bounds.Size.Z else bounds.Size.X
	local d = if odd then bounds.Size.X else bounds.Size.Z
	local x = math.round((position.X - w / 2) / step) * step + w / 2
	local z = math.round((position.Z - d / 2) / step) * step + d / 2
	return CFrame.new(x, position.Y, z) * CFrame.Angles(0, quarterTurns * math.pi / 2, 0)
end

-- Puts item on a surface of furniture, offset (x, z) from the surface's middle,
-- yaw in radians against the furniture. others: the decorations already there, not the
-- furniture itself. Moves the item only if it fits.
function FurniturePhysics.placeOn(
	item: Model,
	furniture: Model,
	surfaceName: string,
	offset: Vector2,
	yaw: number,
	others: { Model }?
): (boolean, string?)
	local bounds, mine = boundsOf(furniture), boundsOf(item)
	local surface = bounds and bounds:FindFirstChild("Surface_" .. surfaceName)
	if not surface or not surface:IsA("Attachment") then
		return false, "no such surface"
	end
	if not mine then
		return false, "item has no bounds"
	end
	local size = surface:GetAttribute("Size") :: Vector2
	local clearance = surface:GetAttribute("Clearance") :: number
	if clearance > 0 and mine.Size.Y > clearance + EPS then
		return false, "too tall"
	end
	local c, s = math.abs(math.cos(yaw)), math.abs(math.sin(yaw))
	local half = Vector2.new(mine.Size.X * c + mine.Size.Z * s, mine.Size.X * s + mine.Size.Z * c) / 2
	if math.abs(offset.X) + half.X > size.X / 2 + EPS or math.abs(offset.Y) + half.Y > size.Y / 2 + EPS then
		return false, "past the edge"
	end
	local target = surface.WorldCFrame * CFrame.new(offset.X, 0, offset.Y) * CFrame.Angles(0, yaw, 0)
	if others then
		local free = FurniturePhysics.isFree(item, target, others)
		if not free then
			return false, "occupied"
		end
	end
	item:PivotTo(target)
	return true, nil
end

-- Everything that is wrong with a built model. Empty means fine.
function FurniturePhysics.problems(model: Model): { string }
	local found: { string } = {}
	local folder, bounds = model:FindFirstChild("Physics"), boundsOf(model)
	if not folder or not bounds then
		return { "no Physics folder or no PlacementBounds" }
	end
	if bounds.CanCollide or bounds.CanQuery or bounds.CanTouch then
		table.insert(found, "PlacementBounds takes part in physics or queries")
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			if d.Parent ~= folder and d.CanCollide then
				table.insert(found, d.Name .. ": the visible mesh still collides")
			end
			if not d.Anchored then
				table.insert(found, d.Name .. ": not anchored")
			end
			if d.Name == "Solid" and d.Parent == folder then
				local at, h = bounds.CFrame:ToObjectSpace(d.CFrame).Position, d.Size / 2
				local over = (at:Abs() + h - bounds.Size / 2)
				if math.max(over.X, over.Y, over.Z) > 0.05 then
					table.insert(found, "a Solid box reaches past the placement bounds")
				end
			end
		end
	end
	local foot = (bounds.CFrame * CFrame.new(0, -bounds.Size.Y / 2, 0)).Position
	if (foot - model:GetPivot().Position).Magnitude > 0.05 then
		table.insert(found, "the bounds don't stand on the pivot")
	end
	return found
end

return FurniturePhysics
