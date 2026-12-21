--!strict
-- Client entry point (Script with RunContext Client): starts every system in Client/Systems.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Loader = require(ReplicatedStorage.Shared.Loader)

Loader.startAll(script.Systems)
