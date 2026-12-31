// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef LIGHT_HPP
#define LIGHT_HPP

#include <utility>
#include <vector>

#include <common/cbasetypes.hpp>

struct block_list;

/// Light on the ground (As Meant, #313): the cells around a spot that a script lights up (lightground), one patch for each
/// unit that stands for one. It only shows. What it means to stand in it is up to the script (litground).
bool light_ground(block_list &owner, const std::vector<std::pair<int16, int16>> &cells);
bool light_on(int32 owner, int16 x, int16 y);
std::vector<std::pair<int16, int16>> light_round(int16 m, int16 x, int16 y, int32 cells, int32 from, int32 to);

#endif /* LIGHT_HPP */
