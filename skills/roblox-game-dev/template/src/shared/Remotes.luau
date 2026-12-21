--!strict
--[[
	Remotes: named remotes in ReplicatedStorage.Remotes. The server creates them;
	clients wait for them. Remotes.listen adds the server-side rate limit and
	validation every handler needs, because clients can send anything.

		-- server
		Remotes.listen("Buy", { rate = 2, validate = function(player, itemId)
			return type(itemId) == "string" and #itemId < 40
		end }, function(player, itemId) ... end)

		-- client
		Remotes.event("Buy"):FireServer("sword")
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local RateLimit = require(script.Parent.RateLimit)

local FOLDER_NAME = "Remotes"
local CLIENT_TIMEOUT = 30

local Remotes = {}

local function folder(): Instance
	if RunService:IsServer() then
		local existing = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
		if existing then
			return existing
		end
		local created = Instance.new("Folder")
		created.Name = FOLDER_NAME
		created.Parent = ReplicatedStorage
		return created
	end
	local found = ReplicatedStorage:WaitForChild(FOLDER_NAME, CLIENT_TIMEOUT)
	assert(found, "Remotes folder never replicated; is the server creating remotes?")
	return found
end

local function client(name: string): Instance
	local found = folder():WaitForChild(name, CLIENT_TIMEOUT)
	assert(found, `Remote {name} never replicated`)
	return found
end

function Remotes.event(name: string): RemoteEvent
	if not RunService:IsServer() then
		return client(name) :: RemoteEvent
	end
	local f = folder()
	local existing = f:FindFirstChild(name)
	if existing and existing:IsA("RemoteEvent") then
		return existing
	end
	local remote = Instance.new("RemoteEvent")
	remote.Name = name
	remote.Parent = f
	return remote
end

function Remotes.unreliable(name: string): UnreliableRemoteEvent
	if not RunService:IsServer() then
		return client(name) :: UnreliableRemoteEvent
	end
	local f = folder()
	local existing = f:FindFirstChild(name)
	if existing and existing:IsA("UnreliableRemoteEvent") then
		return existing
	end
	local remote = Instance.new("UnreliableRemoteEvent")
	remote.Name = name
	remote.Parent = f
	return remote
end

function Remotes.func(name: string): RemoteFunction
	if not RunService:IsServer() then
		return client(name) :: RemoteFunction
	end
	local f = folder()
	local existing = f:FindFirstChild(name)
	if existing and existing:IsA("RemoteFunction") then
		return existing
	end
	local remote = Instance.new("RemoteFunction")
	remote.Name = name
	remote.Parent = f
	return remote
end

export type ListenOptions = {
	rate: number?, -- calls per second per player (default 10)
	burst: number?, -- allowed burst (default = rate)
	validate: ((player: Player, ...any) -> boolean)?,
}

local limiters: { RateLimit.RateLimit } = {}
local forgetting = false

function Remotes.listen(
	name: string,
	options: ListenOptions,
	handler: (player: Player, ...any) -> ()
): RBXScriptConnection
	assert(RunService:IsServer(), "Remotes.listen is server-only")
	local limiter = RateLimit.new(options.rate or 10, options.burst)
	table.insert(limiters, limiter)
	if not forgetting then
		forgetting = true
		Players.PlayerRemoving:Connect(function(player)
			for _, l in limiters do
				l:forget(player)
			end
		end)
	end
	local validate = options.validate
	return Remotes.event(name).OnServerEvent:Connect(function(player: Player, ...: any)
		if not limiter:allow(player) then
			return
		end
		if validate then
			local ok, valid = pcall(validate, player, ...)
			if not ok or not valid then
				return
			end
		end
		handler(player, ...)
	end)
end

return Remotes
