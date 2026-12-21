--!strict
--[[
	Loader: requires every ModuleScript in a container and starts it.

	A system module returns a table that may contain:
		priority: number?   lower numbers init and start first (default 0)
		init: (() -> ())?   runs for every system, in order, before any start
		start: (() -> ())?  runs in its own thread after all inits

	One failing system is reported with warn and does not stop the others.
]]

export type System = {
	priority: number?,
	init: (() -> ())?,
	start: (() -> ())?,
}

local Loader = {}

function Loader.startAll(container: Instance): { [string]: System }
	type Entry = { name: string, system: System }
	local loaded: { Entry } = {}
	for _, child in container:GetChildren() do
		if child:IsA("ModuleScript") then
			local ok, result = pcall(require, child)
			if not ok then
				warn(`[Loader] {child:GetFullName()} failed to load: {result}`)
			elseif type(result) == "table" then
				table.insert(loaded, { name = child.Name, system = result :: any })
			end
		end
	end

	table.sort(loaded, function(a: Entry, b: Entry): boolean
		local pa: number = a.system.priority or 0
		local pb: number = b.system.priority or 0
		if pa == pb then
			return a.name < b.name
		end
		return pa < pb
	end)

	for _, entry in loaded do
		local init = entry.system.init
		if init then
			local ok, err = pcall(init)
			if not ok then
				warn(`[Loader] {entry.name}.init failed: {err}`)
			end
		end
	end

	local byName: { [string]: System } = {}
	for _, entry in loaded do
		byName[entry.name] = entry.system
		local start = entry.system.start
		if start then
			task.spawn(function()
				local ok, err = pcall(start)
				if not ok then
					warn(`[Loader] {entry.name}.start failed: {err}`)
				end
			end)
		end
	end
	return byName
end

return Loader
