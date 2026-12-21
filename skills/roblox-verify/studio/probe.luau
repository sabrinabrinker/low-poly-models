--[[
	Playtest probe: run with execute_luau (datamodel_type "Server") while a
	playtest is running, after start_stop_play. Returns players with position,
	health and attributes, the instances carrying WATCH_TAGS with their attributes,
	and server health numbers. Use it to assert a milestone's outcome, such as
	"attribute Score on the player became 1". Reads only.
]]

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local Stats = game:GetService("Stats")

local WATCH_TAGS: { string } = {} -- e.g. { "Harvestable", "Enemy" }
local MAX_PER_TAG = 10

local function round(v: number): number
	return math.floor(v * 100 + 0.5) / 100
end

local function attrs(inst: Instance): { [string]: any }
	local out = {}
	for k, v in inst:GetAttributes() do
		out[k] = if typeof(v) == "Vector3" then { round(v.X), round(v.Y), round(v.Z) } else tostring(v)
	end
	return out
end

local players = {}
for _, player in Players:GetPlayers() do
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildWhichIsA("Humanoid")
	local p = if root and root:IsA("BasePart") then root.Position else nil
	table.insert(players, {
		name = player.Name,
		position = if p then { round(p.X), round(p.Y), round(p.Z) } else nil,
		health = if humanoid then round(humanoid.Health) else nil,
		attributes = attrs(player),
		character_attributes = if character then attrs(character) else nil,
	})
end

local tagged = {}
for _, tag in WATCH_TAGS do
	local list = {}
	for i, inst in CollectionService:GetTagged(tag) do
		if i > MAX_PER_TAG then
			break
		end
		table.insert(list, { path = inst:GetFullName(), attributes = attrs(inst) })
	end
	tagged[tag] = { count = #CollectionService:GetTagged(tag), first = list }
end

local function try(f: () -> any): any
	local ok, v = pcall(f)
	return if ok then v else nil
end

return HttpService:JSONEncode({
	time = round(workspace.DistributedGameTime),
	players = players,
	tagged = tagged,
	server = {
		memory_mb = try(function()
			return round(Stats:GetTotalMemoryUsageMb())
		end),
		physics_fps = try(function()
			return round(workspace:GetRealPhysicsFPS())
		end),
		heartbeat_ms = try(function()
			return round(Stats.HeartbeatTimeMs)
		end),
		instances = try(function()
			return Stats.InstanceCount
		end),
		workspace_instances = #workspace:GetDescendants(),
	},
})
