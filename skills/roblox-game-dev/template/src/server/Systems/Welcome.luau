--!strict
-- Example server system. Replace or delete it once the game has real systems.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PlayerScope = require(ReplicatedStorage.Shared.PlayerScope)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local Welcome = {}

function Welcome.start()
	Remotes.listen("Hello", {
		rate = 1,
		validate = function(_player, message)
			return type(message) == "string" and #message <= 50
		end,
	}, function(player, message)
		print(`[Welcome] {player.Name} says {message}`)
	end)

	PlayerScope.observe(function(player, _scope)
		print(`[Welcome] {player.Name} joined`)
	end)
end

return Welcome
