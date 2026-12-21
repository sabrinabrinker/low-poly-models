--!strict
-- Example client system. Replace or delete it once the game has real systems.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local Hello = {}

function Hello.start()
	Remotes.event("Hello"):FireServer("hello from the client")
end

return Hello
