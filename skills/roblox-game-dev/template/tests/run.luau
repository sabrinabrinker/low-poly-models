--[[
	Offline tests for pure-logic modules (no Roblox APIs), run with Lune:
		lune run tests/run.luau            all *.spec.luau files
		lune run tests/run.luau RateLimit  only specs whose name contains "RateLimit"

	A spec returns function(test, expect). Keep game rules (damage maths, shop
	prices, wave schedules, rate limits) in pure modules so they can be tested here;
	test code that needs the engine in Studio with the rbx-unit-test skill.
]]
local fs = require("@lune/fs")
local process = require("@lune/process")

local filter = process.args[1]
local passed, failed = 0, 0
local failures = {}

local function fmt(v: any): string
	if type(v) == "string" then
		return string.format("%q", v)
	end
	return tostring(v)
end

local function deepEqual(a: any, b: any): boolean
	if a == b then
		return true
	end
	if type(a) ~= "table" or type(b) ~= "table" then
		return false
	end
	for k, v in a do
		if not deepEqual(v, b[k]) then
			return false
		end
	end
	for k in b do
		if a[k] == nil then
			return false
		end
	end
	return true
end

local function expect(actual: any)
	return {
		toBe = function(expected: any)
			if actual ~= expected then
				error(`expected {fmt(expected)}, got {fmt(actual)}`, 2)
			end
		end,
		toEqual = function(expected: any)
			if not deepEqual(actual, expected) then
				error(`tables differ`, 2)
			end
		end,
		toBeNear = function(expected: number, tolerance: number?)
			if math.abs(actual - expected) > (tolerance or 1e-6) then
				error(`expected about {expected}, got {actual}`, 2)
			end
		end,
		toThrow = function()
			if pcall(actual) then
				error("expected an error", 2)
			end
		end,
	}
end

local here = "tests"
for _, file in fs.readDir(here) do
	if file:match("%.spec%.luau$") and (not filter or file:find(filter, 1, true)) then
		local suite = file:gsub("%.spec%.luau$", "")
		local ok, spec = pcall(require, `./{suite}.spec`)
		if not ok then
			failed += 1
			table.insert(failures, `{suite}: failed to load: {spec}`)
		else
			spec(function(name: string, fn: () -> ())
				local good, err = pcall(fn)
				if good then
					passed += 1
				else
					failed += 1
					table.insert(failures, `{suite} > {name}: {err}`)
				end
			end, expect)
		end
	end
end

for _, line in failures do
	print("FAIL " .. line)
end
print(`tests: {passed} passed, {failed} failed`)
process.exit(if failed > 0 then 1 else 0)
