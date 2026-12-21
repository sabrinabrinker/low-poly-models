--[[
	Place audit for the Roblox Studio MCP: run with execute_luau (datamodel_type
	"Edit", or "Server" during a playtest). Returns compact JSON:
		stats     numbers worth tracking between builds (save as a baseline)
		settings  workspace settings the development model cares about
		warnings  rule violations: { rule, severity, count, examples }
	Reads only; changes nothing. Yields every few thousand instances so Studio
	stays responsive on big places.
]]

local HttpService = game:GetService("HttpService")
local Workspace = game:GetService("Workspace")

local SMALL_PART = 2 -- studs: parts smaller than this rarely need shadows
local EXAMPLES = 5
local YIELD_EVERY = 4000

local warnings = {}
local function warnRule(rule: string, severity: string, inst: Instance?, note: string?)
	local w = warnings[rule]
	if not w then
		w = { rule = rule, severity = severity, count = 0, examples = {} }
		warnings[rule] = w
	end
	w.count += 1
	if #w.examples < EXAMPLES then
		local text = if inst then inst:GetFullName() else ""
		if note then
			text = if text ~= "" then `{text} ({note})` else note
		end
		table.insert(w.examples, text)
	end
end

local function prop(inst: Instance, name: string): any
	local ok, value = pcall(function()
		return (inst :: any)[name]
	end)
	return if ok then value else nil
end

local function insideHumanoidModel(inst: Instance): boolean
	local model = inst:FindFirstAncestorWhichIsA("Model")
	while model do
		if model:FindFirstChildWhichIsA("Humanoid") or model:FindFirstChildWhichIsA("AnimationController") then
			return true
		end
		model = model:FindFirstAncestorWhichIsA("Model")
	end
	return false
end

local stats = {
	instances = 0,
	workspace_parts = 0,
	workspace_meshparts = 0,
	mesh_groups = 0,
	unanchored_parts = 0,
	precise_collision = 0,
	shadowed_small_parts = 0,
	humanoids = 0,
	shadow_lights = 0,
	decals_textures = 0,
	surface_appearances = 0,
	unique_textures = 0,
	replicated_storage_instances = 0,
	scripts = 0,
	script_lines = 0,
}

local meshGroups: { [string]: number } = {}
local textures: { [string]: boolean } = {}
local seen = 0

local function tick()
	seen += 1
	if seen % YIELD_EVERY == 0 then
		task.wait()
	end
end

-- Source patterns that the best-practices list replaces or the model warns about.
local SOURCE_RULES = {
	{ "legacy-wait", "info", "%f[%w_%.]wait%s*%(", "use task.wait" },
	{ "legacy-spawn", "info", "%f[%w_%.]spawn%s*%(", "use task.spawn" },
	{ "legacy-delay", "info", "%f[%w_%.]delay%s*%(", "use task.delay" },
	{ "context-action-service", "warn", "ContextActionService", "use the Input Action System" },
	{
		"network-owner-anticheat",
		"info",
		":SetNetworkOwner%s*%(",
		"Server Authority replaces network-owner anti-cheat",
	},
	{
		"motor6d-c0-write",
		"warn",
		"%.C[01]%s*=[^=]",
		"R15 joints become AnimationConstraints on 18 Feb 2027; C0/C1 writes will error",
	},
	{ "touch-enabled-check", "info", "TouchEnabled", "use UserInputService.PreferredInput" },
	{ "server-tween", "info", "TweenService", "tween on the client unless it must replicate" },
}

local function auditScript(s: LuaSourceContainer)
	stats.scripts += 1
	local ok, source = pcall(function()
		return (s :: any).Source :: string
	end)
	if not ok or type(source) ~= "string" then
		return
	end
	local _, lines = source:gsub("\n", "\n")
	stats.script_lines += lines + 1
	if not source:find("^%s*%-%-!strict") then
		warnRule("not-strict", "info", s, "add --!strict")
	end
	for _, rule in SOURCE_RULES do
		local name, severity, pattern, advice = rule[1], rule[2], rule[3], rule[4]
		if
			(name ~= "server-tween" or s:IsA("Script") and (s :: any).RunContext ~= Enum.RunContext.Client)
			and source:find(pattern)
		then
			warnRule(name, severity, s, advice)
		end
	end
	if s:IsDescendantOf(Workspace) and not s:IsA("ModuleScript") then
		warnRule("script-in-workspace", "warn", s, "attach behaviour with CollectionService tags instead")
	end
end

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
	"MaterialService",
}
local everything = {}
for _, name in SERVICES do
	local ok, service = pcall(game.GetService, game, name)
	if ok and service then
		for _, inst in service:GetDescendants() do
			table.insert(everything, inst)
		end
	end
end

for _, inst in everything do
	tick()
	stats.instances += 1
	if inst:IsA("LuaSourceContainer") then
		auditScript(inst)
	end
	if inst:IsDescendantOf(game:GetService("ReplicatedStorage")) then
		stats.replicated_storage_instances += 1
	end
	if not inst:IsDescendantOf(Workspace) then
		continue
	end
	if inst:IsA("BasePart") then
		stats.workspace_parts += 1
		if not inst.Anchored and not insideHumanoidModel(inst) then
			local assembly = prop(inst, "AssemblyRootPart")
			if assembly == inst or assembly == nil then
				stats.unanchored_parts += 1
				warnRule("unanchored-static", "info", inst, "anchor static art")
			end
		end
		local size = inst.Size
		if inst.CastShadow and math.max(size.X, size.Y, size.Z) < SMALL_PART then
			stats.shadowed_small_parts += 1
		end
		if inst:IsA("MeshPart") then
			stats.workspace_meshparts += 1
			local meshId = tostring(prop(inst, "MeshId") or "")
			local texId = tostring(prop(inst, "TextureID") or "")
			local sa = inst:FindFirstChildWhichIsA("SurfaceAppearance")
			if sa then
				stats.surface_appearances += 1
				texId = "SA:" .. tostring(prop(sa, "ColorMap") or prop(sa, "ColorMapContent") or "")
			end
			local key = meshId .. "|" .. texId
			meshGroups[key] = (meshGroups[key] or 0) + 1
			if texId ~= "" then
				textures[texId] = true
			end
			local fidelity = inst.CollisionFidelity
			if fidelity == Enum.CollisionFidelity.PreciseConvexDecomposition then
				stats.precise_collision += 1
				warnRule("precise-collision", "warn", inst, "Box or Hull is usually enough")
			end
			if
				not inst.CanCollide
				and fidelity ~= Enum.CollisionFidelity.Box
				and fidelity ~= Enum.CollisionFidelity.Hull
			then
				warnRule("noncolliding-heavy-collision", "info", inst, "collision geometry is kept in memory: use Box")
			end
		end
	elseif inst:IsA("Humanoid") then
		stats.humanoids += 1
	elseif inst:IsA("Light") then
		if inst.Shadows then
			stats.shadow_lights += 1
		end
	elseif inst:IsA("Decal") then -- Texture is a subclass of Decal
		stats.decals_textures += 1
	end
end

for _ in meshGroups do
	stats.mesh_groups += 1
end
for _ in textures do
	stats.unique_textures += 1
end
if stats.shadowed_small_parts > 50 then
	warnRule(
		"small-part-shadows",
		"info",
		nil,
		`{stats.shadowed_small_parts} parts under {SMALL_PART} studs cast shadows`
	)
end
if stats.replicated_storage_instances > 5000 then
	warnRule(
		"big-replicated-storage",
		"warn",
		nil,
		`{stats.replicated_storage_instances} instances replicate on join; move large models to ServerStorage`
	)
end

local settings = {
	StreamingEnabled = prop(Workspace, "StreamingEnabled"),
	SignalBehavior = tostring(prop(Workspace, "SignalBehavior")),
	LuauTypeCheckMode = tostring(prop(Workspace, "LuauTypeCheckMode")),
	AuthorityMode = tostring(prop(Workspace, "AuthorityMode")),
	PlayerCharacterDestroyBehavior = tostring(prop(Workspace, "PlayerCharacterDestroyBehavior")),
	ModelStreamingBehavior = tostring(prop(Workspace, "ModelStreamingBehavior")),
}
if settings.StreamingEnabled == false then
	warnRule("streaming-off", "warn", Workspace, "instance streaming is the biggest memory and join-time lever")
end
if settings.PlayerCharacterDestroyBehavior ~= "nil" and not settings.PlayerCharacterDestroyBehavior:find("Enabled") then
	warnRule("characters-not-destroyed", "info", Workspace, "enable PlayerCharacterDestroyBehavior to avoid leaks")
end

local list = {}
for _, w in warnings do
	table.insert(list, w)
end
table.sort(list, function(a, b)
	if a.severity ~= b.severity then
		return a.severity == "warn"
	end
	return a.count > b.count
end)

stats.instancing_ratio = if stats.mesh_groups > 0
	then math.floor(stats.workspace_meshparts / stats.mesh_groups * 100) / 100
	else 0

return HttpService:JSONEncode({
	place = game.Name,
	placeId = game.PlaceId,
	stats = stats,
	settings = settings,
	warnings = list,
})
