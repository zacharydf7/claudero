// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "light.hpp"

#include <cmath>
#include <iterator>
#include <map>
#include <memory>
#include <unordered_map>

#include "map.hpp"
#include "skill.hpp"

/// The most cells one patch can have
constexpr size_t LIGHT_MOST = 150;

/// A patch of light: its picture, and the cells in it, each with its place in the picture
struct s_light {
	int32 group_id = 0;
	std::map<std::pair<int16, int16>, int32> cells;
};

/// The patches, by the units that stand for them
static std::unordered_map<int32, s_light> lights;

/// The cells that can be walked on within so many of a spot, or only a slice of them: from one direction up to another, in
/// degrees clockwise from north. The middle is part of every slice. A sparse one has one in so many, the same ones wherever
/// its middle is, so that they don't flicker when it moves.
std::vector<std::pair<int16, int16>> light_round(int16 m, int16 x, int16 y, int32 cells, int32 from, int32 to, int32 sparse)
{
	std::vector<std::pair<int16, int16>> found;

	for (int32 dx = -cells; dx <= cells; dx++) {
		for (int32 dy = -cells; dy <= cells; dy++) {
			if (dx * dx + dy * dy > cells * (cells + 1) || (3 * (x + dx) + 5 * (y + dy)) % sparse != 0
				|| !map_getcell(m, x + dx, y + dy, CELL_CHKPASS))
				continue;

			const int32 turn = (static_cast<int32>(std::lround(std::atan2(dx, dy) * 180 / std::acos(-1.0))) + 360) % 360;

			if ((dx == 0 && dy == 0) || (turn - from % 360 + 360) % 360 < to - from)
				found.emplace_back(static_cast<int16>(x + dx), static_cast<int16>(y + dy));
		}
	}
	return found;
}

/// Lights up these cells for a unit, instead of those it had. Only the cells that change are drawn, so a patch can follow
/// somebody around. No cells put it out. Returns false if there are too many.
bool light_ground(block_list &owner, const std::vector<std::pair<int16, int16>> &cells, int32 picture)
{
	if (cells.size() > LIGHT_MOST)
		return false;

	// A unit that's gone takes its picture with it.
	for (auto light = lights.begin(); light != lights.end();)
		light = skill_id2group(light->second.group_id) == nullptr ? lights.erase(light) : std::next(light);

	std::shared_ptr<s_skill_unit_group> group;

	if (const auto found = lights.find(owner.id); found != lights.end())
		group = skill_id2group(found->second.group_id);
	if (cells.empty()) {
		if (group != nullptr)
			skill_delunitgroup(group);
		lights.erase(owner.id);
		return true;
	}

	s_light &light = lights[owner.id];

	if (group == nullptr) {
		// Room for all of the new cells before the old ones go: a picture with no cells left is deleted.
		group = skill_initpicture(owner, LIGHT_MOST * 2, picture);
		if (group == nullptr) {
			lights.erase(owner.id);
			return false;
		}
		light.group_id = group->group_id;
	}

	std::map<std::pair<int16, int16>, int32> now;
	int32 place = 0;

	for (const auto &cell : cells) {
		if (now.count(cell) > 0)
			continue;
		if (const auto had = light.cells.find(cell); had != light.cells.end()) {
			now.emplace(cell, had->second);
			continue;
		}
		while (group->unit[place].alive)
			place++;
		skill_initunit(group, place, cell.first, cell.second, 0, 0, false, 1, -1);
		now.emplace(cell, place);
	}
	std::swap(light.cells, now);
	for (const auto &[cell, was] : now) {
		if (light.cells.count(cell) == 0)
			skill_delunit(&group->unit[was]);
	}
	return true;
}

/// Whether a cell is in a unit's patch.
bool light_on(int32 owner, int16 x, int16 y)
{
	const auto found = lights.find(owner);

	return found != lights.end() && found->second.cells.count({ x, y }) > 0 && skill_id2group(found->second.group_id) != nullptr;
}
