--!strict
-- Server entry point: starts every system in Server/Systems.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Loader = require(ReplicatedStorage.Shared.Loader)

Loader.startAll(script.Systems)
