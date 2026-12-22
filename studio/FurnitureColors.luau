--!strict
--[[
	FurnitureColors: recolours furniture through two attributes on its Model,
	PrimaryColor (wood, wicker) and AccentColor (upholstery, fabric), both Color3.

		local FurnitureColors = require(path.to.FurnitureColors)
		local unbind = FurnitureColors.bind(chair) -- applies now, then follows changes
		chair:SetAttribute("PrimaryColor", FurnitureColors.Wood.Walnut)
		chair:SetAttribute("AccentColor", Color3.fromRGB(150, 180, 205))
		unbind()

	Bind on the server and every player sees the colour, because
	SurfaceAppearance.Color replicates. Bind on a client for a private preview.

	How a part finds its channel: one word of its name, split at "_", "." or a
	space, is Primary or Accent ("Primary", "Accent_Seat", "Armchair_Primary").
	Every other part (glass, cream-only pieces) is left alone. A model may have
	one channel only, and an attribute that isn't set changes nothing.

	How a part takes the colour: its SurfaceAppearance.Color. With AlphaMode
	TintMask the texture's alpha says how much of the tint applies:
		shown = texel * (1 - alpha + alpha * tint), on sRGB values
	so shading and grain stay, and cream painted with alpha 0 never changes. A
	part without a SurfaceAppearance or texture gets the colour as its own Color.
]]

local CollectionService = game:GetService("CollectionService")

export type Channel = "PrimaryColor" | "AccentColor"
export type Unbind = () -> ()

local CHANNELS: { [string]: Channel } = {
	Primary = "PrimaryColor",
	Accent = "AccentColor",
}

local FurnitureColors = {}

-- Starting palette, the same values as TINTS in lowpoly/furnish.py. Our
-- recommendation, not a fixed list: any Color3 works.
FurnitureColors.Wood = table.freeze({
	Birch = Color3.fromRGB(240, 214, 170),
	Honey = Color3.fromRGB(217, 167, 108),
	Oak = Color3.fromRGB(192, 138, 84),
	Cherry = Color3.fromRGB(169, 98, 63),
	Walnut = Color3.fromRGB(110, 70, 49),
	Ivory = Color3.fromRGB(246, 236, 218),
})

FurnitureColors.Accent = table.freeze({
	Sage = Color3.fromRGB(147, 188, 151),
	Rose = Color3.fromRGB(235, 160, 168),
	Periwinkle = Color3.fromRGB(142, 159, 214),
	Butter = Color3.fromRGB(235, 196, 108),
	Berry = Color3.fromRGB(168, 71, 92),
	Cocoa = Color3.fromRGB(122, 84, 68),
	Teal = Color3.fromRGB(79, 140, 139),
	Lilac = Color3.fromRGB(181, 154, 208),
})

-- The channel a part belongs to, or nil if it keeps its own colour.
function FurnitureColors.channelOf(part: Instance): Channel?
	if not part:IsA("BasePart") then
		return nil
	end
	for word in string.gmatch(part.Name, "[^_%.%s]+") do
		local channel = CHANNELS[word]
		if channel then
			return channel
		end
	end
	return nil
end

local function readColor(model: Instance, channel: Channel): Color3?
	local value: unknown = model:GetAttribute(channel)
	return if typeof(value) == "Color3" then value else nil
end

local function paint(part: BasePart, color: Color3)
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		if surface.Color ~= color then
			surface.Color = color
		end
	elseif part.Color ~= color then
		part.Color = color
	end
end

-- Colours the model once from its attributes. `only` limits it to one channel.
function FurnitureColors.apply(model: Instance, only: Channel?)
	local colors: { [Channel]: Color3 } = {}
	for _, channel in CHANNELS do
		if only == nil or only == channel then
			local color = readColor(model, channel)
			if color then
				colors[channel] = color
			end
		end
	end
	if next(colors) == nil then
		return
	end
	for _, part in model:GetDescendants() do
		local channel = FurnitureColors.channelOf(part)
		local color = channel and colors[channel]
		if color and part:IsA("BasePart") then
			paint(part, color)
		end
	end
end

-- Applies the attributes now and whenever they change. Parts that arrive later
-- (streaming, a swapped mesh) are coloured too. Returns a function that stops it.
function FurnitureColors.bind(model: Instance): Unbind
	local connections: { RBXScriptConnection } = {}
	for _, channel in CHANNELS do
		table.insert(
			connections,
			model:GetAttributeChangedSignal(channel):Connect(function()
				FurnitureColors.apply(model, channel)
			end)
		)
	end
	table.insert(
		connections,
		model.DescendantAdded:Connect(function(added)
			local part: Instance? = if added:IsA("SurfaceAppearance") then added.Parent else added
			local channel = part and FurnitureColors.channelOf(part)
			local color = channel and readColor(model, channel)
			if color and part and part:IsA("BasePart") then
				paint(part, color)
			end
		end)
	)
	FurnitureColors.apply(model)

	return function()
		for _, connection in connections do
			connection:Disconnect()
		end
		table.clear(connections)
	end
end

-- Binds every model that has the CollectionService tag, now and later.
function FurnitureColors.bindTagged(tag: string): Unbind
	local bound: { [Instance]: Unbind } = {}
	local function add(model: Instance)
		if not bound[model] then
			bound[model] = FurnitureColors.bind(model)
		end
	end
	local function remove(model: Instance)
		local unbind = bound[model]
		if unbind then
			bound[model] = nil
			unbind()
		end
	end
	local added = CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	local removed = CollectionService:GetInstanceRemovedSignal(tag):Connect(remove)
	for _, model in CollectionService:GetTagged(tag) do
		add(model)
	end

	return function()
		added:Disconnect()
		removed:Disconnect()
		for model in table.clone(bound) do
			remove(model)
		end
	end
end

-- Lists what would stop a model from recolouring properly. Empty means fine.
function FurnitureColors.problems(model: Instance): { string }
	local found: { string } = {}
	local parts = 0
	for _, part in model:GetDescendants() do
		if FurnitureColors.channelOf(part) and part:IsA("MeshPart") then
			parts += 1
			local surface = part:FindFirstChildOfClass("SurfaceAppearance")
			if surface and surface.AlphaMode ~= Enum.AlphaMode.TintMask then
				table.insert(
					found,
					`{part.Name}: SurfaceAppearance.AlphaMode is not TintMask, fixed cream would be tinted`
				)
			elseif not surface and part.TextureContent ~= Content.none then
				table.insert(found, `{part.Name}: has a texture but no SurfaceAppearance, so no colour shows`)
			end
		end
	end
	if parts == 0 then
		table.insert(found, "no MeshPart is named Primary or Accent")
	end
	for _, channel in CHANNELS do
		local value: unknown = model:GetAttribute(channel)
		if value ~= nil and typeof(value) ~= "Color3" then
			table.insert(found, `{channel} is a {typeof(value)}, not a Color3`)
		end
	end
	return found
end

return FurnitureColors
