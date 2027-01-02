// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef LIGHT_HPP
#define LIGHT_HPP

#include <utility>
#include <vector>

#include <common/cbasetypes.hpp>

#include "skill.hpp"

struct block_list;

/// Light on the ground (As Meant, #313): the cells around a spot that a script lights up (lightground), one patch for each
/// unit that stands for one. It only shows. What it means to stand in it is up to the script (litground). Another picture
/// (UNT_...) makes it something else, such as the sparks under a thundercloud, and it can leave cells out (sparse: 3 keeps
/// one in three).
bool light_ground(block_list &owner, const std::vector<std::pair<int16, int16>> &cells, int32 picture = UNT_VIOLENTGALE);
bool light_on(int32 owner, int16 x, int16 y);
std::vector<std::pair<int16, int16>> light_round(int16 m, int16 x, int16 y, int32 cells, int32 from, int32 to,
	int32 sparse = 1);

#endif /* LIGHT_HPP */
