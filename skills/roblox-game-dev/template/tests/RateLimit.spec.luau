local RateLimit = require("../src/shared/RateLimit")

return function(test, expect)
	test("allows a full burst, then refuses", function()
		local now = 0
		local limiter = RateLimit.new(2, 3, function()
			return now
		end)
		expect(limiter:allow("a")).toBe(true)
		expect(limiter:allow("a")).toBe(true)
		expect(limiter:allow("a")).toBe(true)
		expect(limiter:allow("a")).toBe(false)
	end)

	test("refills at the given rate", function()
		local now = 0
		local limiter = RateLimit.new(2, 1, function()
			return now
		end)
		expect(limiter:allow("a")).toBe(true)
		expect(limiter:allow("a")).toBe(false)
		now = 0.5 -- 2 per second: one token after half a second
		expect(limiter:allow("a")).toBe(true)
	end)

	test("keeps keys separate and forgets them", function()
		local now = 0
		local limiter = RateLimit.new(1, 1, function()
			return now
		end)
		expect(limiter:allow("a")).toBe(true)
		expect(limiter:allow("b")).toBe(true)
		expect(limiter:allow("a")).toBe(false)
		limiter:forget("a")
		expect(limiter:allow("a")).toBe(true)
	end)

	test("rejects a non-positive rate", function()
		expect(function()
			RateLimit.new(0)
		end).toThrow()
	end)
end
