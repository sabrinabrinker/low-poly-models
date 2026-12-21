--!strict
--[[
	Tags: attach behaviour to tagged instances instead of putting scripts in models.

		Tags.observe("Spinner", function(part)
			local scope = Cleanup.new()
			-- set up behaviour, add connections to scope
			return function() scope:clean() end
		end)

	setup runs for instances already tagged and for ones tagged (or streamed in) later.
	The function it returns, if any, runs when the tag is removed or the instance
	leaves the data model (including streaming out). observe returns a function that
	stops observing and cleans up everything.
]]

local CollectionService = game:GetService("CollectionService")

export type Undo = () -> ()

local Tags = {}

function Tags.observe(tag: string, setup: (instance: Instance) -> Undo?): Undo
	local active: { [Instance]: Undo } = {}
	local stopped = false

	local function add(instance: Instance)
		if stopped or active[instance] then
			return
		end
		active[instance] = function() end -- reserve, in case setup yields
		local ok, result = pcall(setup, instance)
		if not ok then
			warn(`[Tags] {tag} setup failed on {instance:GetFullName()}: {result}`)
			active[instance] = nil
			return
		end
		if active[instance] == nil or stopped then
			-- removed while setup was running: undo straight away
			if type(result) == "function" then
				pcall(result)
			end
			return
		end
		active[instance] = if type(result) == "function" then result else function() end
	end

	local function remove(instance: Instance)
		local undo = active[instance]
		if undo then
			active[instance] = nil
			local ok, err = pcall(undo)
			if not ok then
				warn(`[Tags] {tag} cleanup failed: {err}`)
			end
		end
	end

	local added = CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	local removed = CollectionService:GetInstanceRemovedSignal(tag):Connect(remove)
	for _, instance in CollectionService:GetTagged(tag) do
		task.spawn(add, instance)
	end

	return function()
		stopped = true
		added:Disconnect()
		removed:Disconnect()
		local current = {}
		for instance in active do
			table.insert(current, instance)
		end
		for _, instance in current do
			remove(instance)
		end
	end
end

return Tags
