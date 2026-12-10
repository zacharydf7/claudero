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

// 18 character slots, one for every final class: the 13 transcendent classes (Clown and Gypsy apart), Star Gladiator,
// Soul Linker, Gunslinger, Ninja and Super Novice. The default for this client is 15.
#define MAX_CHARS 18


#endif /* CONFIG_CUSTOM_DEFINES_PRE_HPP */
