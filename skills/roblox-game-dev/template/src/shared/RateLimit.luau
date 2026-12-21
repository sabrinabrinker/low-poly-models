--!strict
--[[
	RateLimit: a token bucket per key (usually a Player). Pure Luau, so it runs in
	Studio and in Lune tests.

		local limiter = RateLimit.new(5, 10) -- 5 per second, bursts of 10
		if not limiter:allow(player) then return end
]]

type Bucket = { tokens: number, last: number }

local RateLimit = {}
RateLimit.__index = RateLimit

export type RateLimit = typeof(setmetatable(
	{} :: { rate: number, burst: number, clock: () -> number, buckets: { [any]: Bucket } },
	RateLimit
))

function RateLimit.new(rate: number, burst: number?, clock: (() -> number)?): RateLimit
	assert(rate > 0, "rate must be positive")
	local capacity = burst or rate
	assert(capacity >= 1, "burst must be at least 1")
	return setmetatable({
		rate = rate,
		burst = capacity,
		clock = clock or os.clock,
		buckets = {} :: { [any]: Bucket },
	}, RateLimit)
end

function RateLimit.allow(self: RateLimit, key: any, cost: number?): boolean
	local now = self.clock()
	local bucket = self.buckets[key]
	if not bucket then
		bucket = { tokens = self.burst, last = now }
		self.buckets[key] = bucket
	end
	bucket.tokens = math.min(self.burst, bucket.tokens + (now - bucket.last) * self.rate)
	bucket.last = now
	local price = cost or 1
	if bucket.tokens >= price then
		bucket.tokens -= price
		return true
	end
	return false
end

function RateLimit.forget(self: RateLimit, key: any)
	self.buckets[key] = nil
end

return RateLimit
