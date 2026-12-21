--!strict
--[[
	Cleanup: collects things to undo and undoes them together, newest first.
	Accepts functions, connections, instances and threads.

		local scope = Cleanup.new()
		scope:add(part.Touched:Connect(onTouched))
		scope:add(function() print("done") end)
		scope:clean()
]]

export type Item = (() -> ()) | RBXScriptConnection | Instance | thread

local Cleanup = {}
Cleanup.__index = Cleanup

export type Cleanup = typeof(setmetatable({} :: { items: { Item } }, Cleanup))

function Cleanup.new(): Cleanup
	return setmetatable({ items = {} :: { Item } }, Cleanup)
end

function Cleanup.add(self: Cleanup, item: Item): Item
	table.insert(self.items, item)
	return item
end

function Cleanup.clean(self: Cleanup)
	local items = self.items
	self.items = {}
	for i = #items, 1, -1 do
		local item = items[i]
		if type(item) == "function" then
			local ok, err = pcall(item)
			if not ok then
				warn(`[Cleanup] {err}`)
			end
		elseif type(item) == "thread" then
			pcall(task.cancel, item)
		elseif typeof(item) == "RBXScriptConnection" then
			item:Disconnect()
		elseif typeof(item) == "Instance" then
			item:Destroy()
		end
	end
end

return Cleanup
