--!strict
--[[
	PlayerScope: per-player setup with automatic cleanup when the player leaves,
	so connections and player-keyed state never leak.

		PlayerScope.observe(function(player, scope)
			scope:add(player.CharacterAdded:Connect(onCharacter))
		end)
]]

local Players = game:GetService("Players")
local Cleanup = require(script.Parent.Cleanup)

local PlayerScope = {}

function PlayerScope.observe(setup: (player: Player, scope: Cleanup.Cleanup) -> ()): () -> ()
	local scopes: { [Player]: Cleanup.Cleanup } = {}

	local function add(player: Player)
		if scopes[player] then
			return
		end
		local scope = Cleanup.new()
		scopes[player] = scope
		local ok, err = pcall(setup, player, scope)
		if not ok then
			warn(`[PlayerScope] setup failed for {player.Name}: {err}`)
		end
	end

	local function remove(player: Player)
		local scope = scopes[player]
		if scope then
			scopes[player] = nil
			scope:clean()
		end
	end

	local joined = Players.PlayerAdded:Connect(add)
	local left = Players.PlayerRemoving:Connect(remove)
	for _, player in Players:GetPlayers() do
		task.spawn(add, player)
	end

	return function()
		joined:Disconnect()
		left:Disconnect()
		for player in table.clone(scopes) do
			remove(player)
		end
	end
end

return PlayerScope
