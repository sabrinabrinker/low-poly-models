--!strict
--[[
	Goes into StarterPlayer.StarterCharacterScripts as a LocalScript.

	A Humanoid takes a thin board with air under it for a ladder rung: with exact
	collision boxes, players climb straight up a table's edge or the front of a
	shelf (measured 2026-12-21). A shop has no ladders, so climbing is off. For an
	NPC, call the same SetStateEnabled on the server. In a game with ladders, turn
	it on only while someone is at one.
]]

local character = script.Parent :: Model
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
humanoid:SetStateEnabled(Enum.HumanoidStateType.Climbing, false)
