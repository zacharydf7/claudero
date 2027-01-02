-- How a homunculus behaves (DESIGN.md, Homunculus). The client runs AI() several times a second and carries out what it
-- asks for. The launcher puts this file back if somebody changes it; a script of your own goes in AI/USER_AI, which
-- /hoai switches to.

-- What GetV() can tell about something
local OWNER, POSITION, MOTION, TARGET, KIND = 0, 1, 3, 5, 7
local SPOT, SKILL_RANGE = 13, 14	-- where to stand to reach it with a skill, and a skill's range
-- What GetV(MOTION) can be
local WALKING, DEAD, HURT = 1, 3, 4
local ACTING = { [2] = true, [7] = true, [8] = true, [9] = true }	-- attacking, using a skill, casting, attacking
-- What a player can tell it
local MOVE, ATTACK, SKILL, GROUND_SKILL, STANDBY = 1, 3, 7, 8, 9

-- Lif and Amistr only defend, and help with what their owner attacks. The other kinds hunt.
local DEFENDS = { [1] = true, [2] = true, [5] = true, [6] = true, [9] = true, [10] = true, [13] = true, [14] = true }

-- What it leaves alone, by its look: things that can be hit forever, and wait for something else to happen to them. These
-- are a cold brazier and an ice mirror, in Rimeholt.
local PROPS = { [30879] = true, [30873] = true }

-- Distances are in cells and times in ms.
local HUNTING, NEAR = 12, 5		-- how far from its owner it fights: while they stand, and while they walk
local LEASH = 14				-- farther than this it comes back. The server would fetch it after 3 seconds
local REACH = 1					-- how close it hits from
local CLOSE = 2					-- how closely it follows
local WALK = 14					-- the longest walk the server takes around something in the way
-- Where it walks to around its owner, in turn, or half as far where it can't get that far.
local PATROL = { { 0, 7 }, { 5, 5 }, { 7, 0 }, { 5, -5 }, { 0, -7 }, { -5, -5 }, { -7, 0 }, { -5, 5 } }
local PAUSE = 800				-- at each of those stops
local ASK_AGAIN = 400			-- the server ignores some walks, so it asks until it's on its way
local STUCK, BLOCKED = 1800, 600	-- how long it stands still on the way to a target or a stop before giving up
local NO_HITS = 2000			-- it gives up what it hasn't hit for this long, such as an NPC with a monster's look
local NO_HARM = 20000			-- and what its hits haven't hurt for this long, unless that attacks, or its owner does
-- It leaves that one alone for this long then, and for twice as long each time, up to the most, until it hurts it.
-- While that one attacks it or its owner, it's never longer than SKIP.
local SKIP, MOST = 5000, 120000

local me, owner, now
local standby = false
local orders = {}				-- what it was told, in turn
local enemy = 0
-- Its target (id), and when it set out for it (since), last hit it, last hurt it (harm) and last went for it (seen)
local fight = {}
local skipped = {}				-- by id: since when, and for how long
local here = { since = 0 }		-- where it stands, and since when
local goal = {}					-- where it's walking, and when it last asked to
local stop = { at = 1, since = 0, part = 1 }
local ownerWalked, followed = -10000, 0

local function apart(a, b)
	local ax, ay = GetV(POSITION, a)
	local bx, by = GetV(POSITION, b)
	if ax == -1 or bx == -1 then
		return 99	-- one of them is out of sight
	end
	return math.max(math.abs(ax - bx), math.abs(ay - by))	-- as the server counts it
end

local function cellsTo(x, y, fromX, fromY)
	return math.max(math.abs(x - (fromX or here.x)), math.abs(y - (fromY or here.y)))
end

local function comeBack()
	if apart(me, owner) > CLOSE and now - followed >= ASK_AGAIN then
		followed = now
		goal = {}
		MoveToOwner(me)
	end
end

-- Walks toward a cell it set out for at `since`, by way of its owner if that's too far to go at once and they're nearer
-- to it. Returns false once it has stood still for `patience` on the way.
local function go(x, y, since, patience)
	if cellsTo(x, y) > WALK and apart(me, owner) > CLOSE and cellsTo(x, y, GetV(POSITION, owner)) < cellsTo(x, y) then
		comeBack()
	elseif x ~= goal.x or y ~= goal.y or GetV(MOTION, me) ~= WALKING and now - goal.asked >= ASK_AGAIN then
		goal = { x = x, y = y, asked = now }
		Move(me, x, y)
	end
	return now - math.max(here.since, since) < patience
end

local function threatens(id)
	local target = GetV(TARGET, id)
	return target == me or target == owner
end

local function canFight(id, reach)
	if IsMonster(id) ~= 1 or PROPS[GetV(KIND, id)] or GetV(MOTION, id) == DEAD or apart(owner, id) > reach then
		return false
	end
	local left = skipped[id]
	return not left or now - left.since >= (threatens(id) and SKIP or left.wait)
end

local function skip(id)
	skipped[id] = { since = now, wait = skipped[id] and math.min(skipped[id].wait * 2, MOST) or SKIP }
end

-- Goes for a target. Returns false once that gets nowhere.
local function attack(id)
	if fight.id ~= id or now - fight.seen > 1000 then
		fight = { id = id, since = now, hit = now, harm = now }
	end
	fight.seen = now
	if apart(me, id) > REACH then
		fight.hit, fight.harm = now, now
		local x, y = GetV(POSITION, id)
		return go(x, y, fight.since, STUCK)
	end
	fight.since = now
	-- What's hurt may have been hurt by somebody else: its owner's summons look like monsters, and can't be attacked.
	local acting, hurt = ACTING[GetV(MOTION, me)], GetV(MOTION, id) == HURT
	if acting or hurt and threatens(id) then
		fight.hit = now
	end
	if acting and hurt then
		skipped[id] = nil
	end
	if acting and hurt or threatens(id) or GetV(TARGET, owner) == id then
		fight.harm = now
	end
	Attack(me, id)
	return now - fight.hit < NO_HITS and now - fight.harm < NO_HARM
end

-- The nearest of what attacks it or its owner, or else of what the owner attacks, or else of what it can hunt.
local function pick(reach, hunting)
	local best, bestRank = 0, nil
	local owners = GetV(TARGET, owner)
	for _, id in ipairs(GetActors()) do
		if id ~= me and id ~= owner and canFight(id, reach) then
			local rank = threatens(id) and 0 or id == owners and 100 or hunting and 200
			if rank and skipped[id] then
				rank = rank + 50	-- it gave up on this one before
			end
			if rank and (not bestRank or rank + apart(me, id) < bestRank) then
				best, bestRank = id, rank + apart(me, id)
			end
		end
	end
	return best
end

-- Fights what it should. Returns false when there's nothing to fight.
local function guard(ownerWalks)
	local reach = ownerWalks and NEAR or HUNTING
	if enemy ~= 0 and not canFight(enemy, reach) then
		enemy = 0
	end
	if enemy == 0 or not threatens(enemy) then
		local other = pick(reach, not (ownerWalks or DEFENDS[GetV(KIND, me)]))
		if enemy == 0 or other ~= 0 and threatens(other) then
			enemy = other
		end
	end
	if enemy == 0 then
		return false
	end
	if not attack(enemy) then
		skip(enemy)
		enemy = 0
	end
	return true
end

local function patrol()
	local x, y = GetV(POSITION, owner)
	local to = PATROL[stop.at]
	x, y = x + math.floor(to[1] * stop.part), y + math.floor(to[2] * stop.part)
	local there = x == here.x and y == here.y
	if there and now - here.since >= PAUSE or not there and not go(x, y, stop.since, BLOCKED) then
		local nearer = not there and stop.part == 1
		local after = PATROL[stop.at + 1] and stop.at + 1 or 1
		stop = { at = nearer and stop.at or after, since = now, part = nearer and .5 or 1 }
	end
end

-- Each order returns true once it's done, or can't be.
local OBEY = {
	[MOVE] = function(order)
		return order[2] == here.x and order[3] == here.y or not go(order[2], order[3], order.since, STUCK)
	end,
	[ATTACK] = function(order)
		local id = order[2]
		if GetV(MOTION, id) == DEAD or apart(me, id) == 99 then
			return true
		end
		if not attack(id) then
			skip(id)
			return true
		end
	end,
	[SKILL] = function(order)
		local level, skill, id = order[2], order[3], order[4]
		if apart(me, id) <= GetV(SKILL_RANGE, me, skill, level) then
			SkillObject(me, level, skill, id)
			return true
		end
		local x, y = GetV(SPOT, id, skill, level)
		return apart(me, id) == 99 or not go(x, y, order.since, STUCK)
	end,
	[GROUND_SKILL] = function(order)
		local level, skill, x, y = order[2], order[3], order[4], order[5]
		if cellsTo(x, y) <= GetV(SKILL_RANGE, me, skill, level) then
			SkillGround(me, level, skill, x, y)
			return true
		end
		return not go(x, y, order.since, STUCK)
	end,
}

-- An order takes the place of what it was doing. One given with Shift waits for the others.
local function listen()
	local order, later = GetMsg(me), GetResMsg(me)
	if order[1] == STANDBY then
		standby, orders, enemy = not standby, {}, 0
	elseif OBEY[order[1]] then
		orders, enemy = { order }, 0
	end
	if OBEY[later[1]] then
		table.insert(orders, later)
	end
end

local function obey()
	local order = orders[1]
	if not order then
		return false
	end
	order.since = order.since or now
	if OBEY[order[1]](order) then
		table.remove(orders, 1)
	end
	return true
end

function AI(id)
	me, owner, now = id, GetV(OWNER, id), GetTick()
	local x, y = GetV(POSITION, me)
	if x ~= here.x or y ~= here.y then
		here = { x = x, y = y, since = now }
	elseif ACTING[GetV(MOTION, me)] then
		here.since = now	-- it can't walk while it does that
	end
	if GetV(MOTION, owner) == WALKING then
		ownerWalked = now
	end
	listen()

	local ownerWalks = now - ownerWalked < 600	-- they stop for a moment between clicks
	if obey() then
		return
	end
	if standby or apart(me, owner) > LEASH then
		enemy = 0
		comeBack()
	elseif not guard(ownerWalks) then
		if ownerWalks then
			comeBack()
		else
			patrol()
		end
	end
end
