// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef CONFIG_CUSTOM_DEFINES_PRE_HPP
#define CONFIG_CUSTOM_DEFINES_PRE_HPP

/**
 * rAthena configuration file (http://rathena.org)
 * For detailed guidance on these check http://rathena.org/wiki/SRC/config/
 **/

// This client's Cash Shop expects each item's view sprite and equip location (for its preview) after the price;
// without them it reads the item list misaligned.
#define ENABLE_CASHSHOP_PREVIEW_PATCH

// Each account starts with 30 character slots, two pages of the character select screen, and Character Slot Expansion
// Cards (F_CharSlotCard in npc/custom/marks.txt) add up to 60 more. The client crashes with a seventh page (105).
#define MIN_CHARS 30
#define MAX_CHARS 90


#endif /* CONFIG_CUSTOM_DEFINES_PRE_HPP */
