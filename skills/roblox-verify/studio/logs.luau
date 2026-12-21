--[[
	Console gate for scripted playtests: run with execute_luau in "Server", then
	again in "Client", while a playtest is running. Returns the errors and warnings
	in that side's log history, with Studio's own noise filtered out, plus the last
	few lines. A milestone that says "zero console errors" passes when both sides
	return errors = [].
]]

local HttpService = game:GetService("HttpService")
local LogService = game:GetService("LogService")

local RECENT = 8
local MAX = 20
-- Studio and plugin messages that are not the game's fault.
local IGNORE = {
	"^Plugin",
	"sabuiltin_",
	"AssistantUI",
	"^Studio",
	"CoreGui",
	"^Infinite yield possible on 'Players%.%w+:WaitForChild%(\"PlayerGui\"%)'",
}

local function ignored(message: string): boolean
	for _, pattern in IGNORE do
		if message:find(pattern) then
			return true
		end
	end
	return false
end

local out = {
	side = if game:GetService("RunService"):IsServer() then "server" else "client",
	errors = {},
	warnings = {},
	recent = {},
}
local history = LogService:GetLogHistory()
for _, entry in history do
	if ignored(entry.message) then
		continue
	end
	if entry.messageType == Enum.MessageType.MessageError and #out.errors < MAX then
		table.insert(out.errors, entry.message)
	elseif entry.messageType == Enum.MessageType.MessageWarning and #out.warnings < MAX then
		table.insert(out.warnings, entry.message)
	end
end
for i = math.max(1, #history - RECENT + 1), #history do
	table.insert(out.recent, history[i].message)
end
out.lines = #history
return HttpService:JSONEncode(out)
