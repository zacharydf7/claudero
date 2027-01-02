-- The server's own quests (db/import/quest_db.yml), appended to the translation's quest list by deploy/build-patch.py.

-- Act 1 (npc/custom/act1_quests.txt; the Moonlit Vigil, 90006 to 90012, in moonlit_hollows.txt)
QuestInfoList[90001] = {
	Title = "The Road Out",
	Description = {
		"The Camp Elder wants the road south of Hunter's Rest made safe. Defeat 10 monsters on Greenwood Road, then return to the Camp Elder."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[90002] = {
	Title = "The Rotwood Den",
	Description = {
		"Something has made a nest of the cave west of Spore Hollow. Defeat 25 monsters in the Rotwood Den, then return to the Camp Elder."
	},
	Summary = "Rotwood Den"
}
QuestInfoList[90003] = {
	Title = "The Pack Leader",
	Description = {
		"An old she-wolf, driven mad, leads the packs of Wolfrun Hills. She gathers them at the Howling Crown, the ring of standing stones in the north-east of the hills, every quarter of an hour or so. Defeat her, then return to the Camp Elder."
	},
	Summary = "Wolfrun Hills"
}
QuestInfoList[90006] = {
	Title = "Missing Pilgrims",
	Description = {
		"Seven pilgrims went down into the Moonlit Hollows, past the Haunted Woods, and haven't come back. Sister Avel at Pilgrim's Rest, just inside the entrance, knows more. In the flooded cave, defeat 15 Moon Jellies, 10 Mire Kappas and the Giant Dragonfly, and ask the Kappa Elder, on his island in the kappas' pool, about the pilgrims. Then return to Sister Avel. When the Dragonfly's wings buzz louder, step aside."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[90008] = {
	Title = "The Roll Call",
	Description = {
		"The pilgrims were taken down into the Hollows' gaol. Defeat 15 Drowned Prisoners, 15 Chained Mourners and the Deadeye Warden, and ask the Ghostly Clerk, in the gaol's west, whether anyone wrote the pilgrims down. Then return to Sister Avel. When the Warden takes aim, get a wall between you."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[90010] = {
	Title = "The Shrine Seal",
	Description = {
		"The Lady's court is sealed, and the Crypt Warden in the moon cult's shrine carries the seal. Defeat 20 Moon Acolytes and the Crypt Warden, and the door to the court opens for you."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[90012] = {
	Title = "The Moonlit Lady",
	Description = {
		"The Moonlit Lady keeps the pilgrims in her court, to dance for her forever. Find Brother Oren, who hides by the tea house in the court's southwest, and defeat 15 Moon Foxes, 10 Lady's Sworn and the Moonlit Lady. Then tell the ranger captain at Pilgrim's Rest. Sister Avel owes you a reward for the Shrine Seal."
	},
	Summary = "Moonlit Hollows"
}

-- Act 1's side quests (npc/custom/act1_side.txt)
QuestInfoList[91003] = {
	Title = "The Lost Caravan",
	Description = {
		"A supply caravan was scattered on its way to Hunter's Rest. Find its four wrecked crates, one each in the north-east of Greenwood Road, the north-west of Spore Hollow, the north-east of Wolfrun Hills and the north-east of the Haunted Woods, then return to the Caravan Hand."
	},
	Summary = "Act 1 fields"
}
QuestInfoList[91004] = {
	Title = "Thief in the Den",
	Description = {
		"A thief stole the Salvager's tools and hid in the Rotwood Den. Find the stash he keeps coming back to, wait for him there and take back the Portable Toolbox. Then return to the Salvager's Apprentice."
	},
	Summary = "Rotwood Den"
}
QuestInfoList[91005] = {
	Title = "Wanted: Elites",
	Description = {
		"The Bounty Board pays for elite monsters. Defeat 5 elites anywhere in Act 1, then return to the Bounty Board. It posts a new bounty every day."
	},
	Summary = "Act 1"
}
QuestInfoList[91006] = {
	Title = "Hold the Ward Fire",
	Description = {
		"Light the ward fire in the Haunted Woods and keep it burning through three waves of monsters and the Grave Warden, then claim your reward at the fire."
	},
	Summary = "Haunted Woods"
}
QuestInfoList[91017] = {
	Title = "The Lost Expedition",
	Description = {
		"An expedition into the Moonlit Hollows never came back. Find the journal pages on its three fallen explorers, one on each of the first three floors, and follow the last page to the expedition's cache. Then return to the Scholar at the Moonlit Hollows' entrance in the Haunted Woods."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[91018] = {
	Title = "The Falling Star",
	Description = {
		"A burning piece of the Valkyrie Queen's forge fell into the Greenwood's northwest corner, and the woods there burn without burning out. Go through the scorched trail at the top of Greenwood Road, defeat 15 Ember Boars and 15 Slagback Beetles on Emberfall Road, then return to Scout Ylva by the trail."
	},
	Summary = "Emberfall Road"
}
QuestInfoList[91019] = {
	Title = "Unfinished Business",
	Description = {
		"Brandr is an Einherjar who woke up half-made when the forge fell. Bring him 10 Forge Heartcoal and 15 Smoldering Hide from Emberfall Road's monsters so he can finish his armor. He waits by the road's waypoint."
	},
	Summary = "Emberfall Road"
}
QuestInfoList[91020] = {
	Title = "Roots of Fire",
	Description = {
		"A fire walks around Emberfall Hollow, and whatever it passes is Charred for a minute. Follow it through the southwest, beat 8 Charred Blazeroots, then return to Scout Eir by the hollow's waypoint."
	},
	Summary = "Emberfall Hollow"
}
QuestInfoList[91021] = {
	Title = "Where the Fire Fell",
	Description = {
		"Find the three pieces of Cooling Slag, one in the middle of Emberfall Road and two in Emberfall Hollow, and return to Scout Ylva by the scorched trail on Greenwood Road."
	},
	Summary = "Emberfall"
}
-- Greenwood Road's (npc/custom/greenwood.txt)
QuestInfoList[91023] = {
	Title = "First Steps: One at a Time",
	Description = {
		"The Trail Warden at the camp's gate teaches new hunters their first steps. Defeat 5 Dew Slimes around the gate and 5 Hedge Piglets in the southern meadows, one at a time: hit one and the others nearby help it. Then return to him."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[91025] = {
	Title = "First Steps: A Nasty Sting",
	Description = {
		"Every element has a weakness, and every poison has a cure. Defeat 5 Dust Moths in the flower fields in the middle of Greenwood Road, and bring the Trail Warden 3 Nettle Stingers from the wasps around the hives in the west. He shows you what to do about poison."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[91027] = {
	Title = "First Steps: Stand Aside",
	Description = {
		"A Grove Monkey in the north of Greenwood Road has the Trail Warden's whistle: get it back. And defeat the Old Tusker in the meadow in the southeast, stepping aside when he paws the ground. Then return to the Trail Warden."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[91028] = {
	Title = "First Steps: The Briar Matron",
	Description = {
		"Bring Green Herbs, and defeat the Briar Matron in the thorns in the northeast of Greenwood Road. Then return to the Trail Warden. He has his old boots for whoever beats her."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[91029] = {
	Title = "Hive Trouble",
	Description = {
		"Nettle Wasps have taken the Beekeeper's hives on Greenwood Road. Defeat 15 of them and smoke out the three marked hives, then return to her."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[91032] = {
	Title = "Lucky Charm",
	Description = {
		"Tam, by the camp's gate on Greenwood Road, wants a friend for his Lucky Hare. Catch 3 of them and bring him 3 Clovers, and one of her babies is yours."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[91033] = {
	Title = "Wanted: The Roadside Gang",
	Description = {
		"Your minimap marks the three places along Greenwood Road where the Roadside Gang waits. Walk into each ambush and beat it, then return to the Wanted Board by the Spore Hollow end."
	},
	Summary = "Greenwood Road"
}
-- Spore Hollow's (npc/custom/spore_hollow.txt)
QuestInfoList[91035] = {
	Title = "The Survey: Sleepy Spores",
	Description = {
		"Bring the Mycologist 8 Spore Caps from the Capspores around the entrance of Spore Hollow. Their puff puts you to sleep, so drink a Wakeful Tonic first. Then lie down in the Sleepy Hermit's ring of caps in the east and tell him what you dreamed."
	},
	Summary = "Spore Hollow"
}
QuestInfoList[91037] = {
	Title = "The Survey: Bites and Screams",
	Description = {
		"Defeat 8 Rot Roaches among the rotting logs of Spore Hollow, in the north and the southeast, and 5 Shriekroots in the root tangle in the south, then return to the Mycologist. The roaches' bite is poison, and Green Herbs cure it. The Shriekroots' scream stuns, so let them scream before you step in."
	},
	Summary = "Spore Hollow"
}
QuestInfoList[91040] = {
	Title = "The Survey: The Bloodwing",
	Description = {
		"Defeat 3 Pearl Snails in the spring in the middle of Spore Hollow and band 5 Hollow Bats in the west: get a kit from the Bat-Watcher there and use it beside them. Then defeat the Bloodwing by the sinkhole in the west, and return to the Mycologist. When it screeches, step off your spot."
	},
	Summary = "Spore Hollow"
}
QuestInfoList[91041] = {
	Title = "The Survey: The Last Page",
	Description = {
		"Defeat the Glowfly Queen in her grotto in the northwest of Spore Hollow, then return to the Mycologist. Get out of her circle of light before it bursts."
	},
	Summary = "Spore Hollow"
}
QuestInfoList[91042] = {
	Title = "Lights in the Dark",
	Description = {
		"Light the five dead lanterns along the paths of Spore Hollow with 2 Glowdust each, then return to the Lamplighter by the entrance. Glowflies drop Glowdust."
	},
	Summary = "Spore Hollow"
}
QuestInfoList[91047] = {
	Title = "Bloom Chaser",
	Description = {
		"Your minimap marks three patches of Sleeping Glowcaps in Spore Hollow. Click each one and keep still for 4 seconds while it lights up, then return to the Painter."
	},
	Summary = "Spore Hollow"
}
-- The Haunted Woods' (npc/custom/haunted_woods.txt)
QuestInfoList[91048] = {
	Title = "The Weeping Mother",
	Description = {
		"The Weeping Maidens of the Haunted Woods carry the three keepsakes of the Weeping Mother's child: a rag doll, a red shoe and a hair ribbon. Take them back, lay them at the small grave beside the old chapel, then return to her."
	},
	Summary = "Haunted Woods"
}
QuestInfoList[91050] = {
	Title = "Follow the Candles",
	Description = {
		"Your minimap marks five places in the Haunted Woods where candles light for whoever walks up. Follow each path to its last candle within 16 seconds. If you're too slow, step away and come back. Then return to the Woods Hermit by the west entrance."
	},
	Summary = "Haunted Woods"
}
QuestInfoList[91051] = {
	Title = "Lantern Hunt",
	Description = {
		"Defeat 3 Lantern Ghosts in the deep woods before they flee. Then defeat a Possessed elite with none of its Wisps left, and return to the ghost-hunter by the south entrance of the Haunted Woods."
	},
	Summary = "Haunted Woods"
}
QuestInfoList[91052] = {
	Title = "Ride at Midnight",
	Description = {
		"Your minimap marks an old bell rope south of the stablehand. Pull it, and defeat the Headless Horseman when he comes. Beating him during a Witching Hour counts too. Then return to the stablehand by the north entrance of the Haunted Woods."
	},
	Summary = "Haunted Woods"
}
QuestInfoList[91054] = {
	Title = "The Wolfrun Hunt: Snares",
	Description = {
		"The ranger captain at the outpost in the north-west of Wolfrun Hills wants to know why the wolves have turned on travelers. Defeat 8 Hill Wolves and break 6 poacher snares: the ones set along the trails between the middle of the hills and the poacher camp, the hidden ones that catch you as you walk, or the snare lines of a Moonrise Hunt. Then return to her."
	},
	Summary = "Wolfrun Hills"
}
QuestInfoList[91055] = {
	Title = "The Wolfrun Hunt: The Old Cairn",
	Description = {
		"Defeat 5 Cairn Golems in the cairn fields in the south-west of Wolfrun Hills, rebuild the three fallen cairns, and read the old cairn's inscription. Your minimap marks them. Then return to the ranger captain."
	},
	Summary = "Wolfrun Hills"
}
QuestInfoList[91056] = {
	Title = "The Wolfrun Hunt: Greyback's Cave",
	Description = {
		"Defeat Old Greyback in the south of the hills and search its den, by the pines. Then return to the ranger captain."
	},
	Summary = "Wolfrun Hills"
}
QuestInfoList[91057] = {
	Title = "The Wolfrun Hunt: The Chief's Bounty",
	Description = {
		"Defeat the Poacher Chief at his camp in the south-east and search the strongbox in his tent. Then return to the ranger captain."
	},
	Summary = "Wolfrun Hills"
}
QuestInfoList[91059] = {
	Title = "The Wolfrun Hunt: The Howling Crown",
	Description = {
		"Defeat the Pack Leader at the Howling Crown, the ring of standing stones in the north-east of the hills, and decide what to do with her. Then return to the ranger captain."
	},
	Summary = "Wolfrun Hills"
}
QuestInfoList[91061] = {
	Title = "The Lost Pups",
	Description = {
		"Free 3 wolf pups in Wolfrun Hills: from the snares you come across, the cages at the poacher camp once you've beaten the Poacher Chief, or the cages of a Moonrise Hunt. Then return to Wren at the outpost."
	},
	Summary = "Wolfrun Hills"
}
QuestInfoList[91066] = {
	Title = "Relight the Path",
	Description = {
		"Light the 5 Dead Lanterns along the water of the Moonlit Hollows' first floor with 2 Jelly Glows each, then return to Sister Avel at Pilgrim's Rest."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[91067] = {
	Title = "Mind Your Manners",
	Description = {
		"Defeat 3 Mire Kappas while they bow, then return to the Kappa Elder on his island in the Moonlit Hollows' first floor."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[91071] = {
	Title = "The Hermit's Riddles",
	Description = {
		"Defeat 5 Moon Hermits, then return to the Old Hermit in his side chamber on the Moonlit Hollows' third floor."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[91072] = {
	Title = "The Broken Oath",
	Description = {
		"Lay 8 Oath Ribbons from the Lady's Sworn on the captain's grave on the Moonlit Hollows' fourth floor."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[91073] = {
	Title = "The Last Dance",
	Description = {
		"Defeat 10 Masked Dancers, then return to the Lucid Dancer on the Moonlit Hollows' fourth floor and follow her dance."
	},
	Summary = "Moonlit Hollows"
}
QuestInfoList[91074] = {
	Title = "Lost Ducklings",
	Description = {
		"Posy's five ducklings are hiding around Fallowfield Farms, off Greenwood Road's west side. Find each one and shoo it home, then return to Posy at the foot of the pier. She marks the ones still missing on your minimap."
	},
	Summary = "Fallowfield Farms"
}
QuestInfoList[91076] = {
	Title = "The Last Shift: The Ledger",
	Description = {
		"Find the brass tags of the five miners lost on the last shift, in the Rotwood Den's first tunnel, the Old Dig, the north gallery, on the way to the Corpse Blooms in the Rot Garden, and above the back way out. Work out from them in which order the crew was lost, and tell the Mine Clerk."
	},
	Summary = "Rotwood Den"
}
QuestInfoList[91077] = {
	Title = "The Last Shift: Fire in the Hole",
	Description = {
		"Set the crew's three blasting charges in the Rotwood Den, in any order: at the east end of the Old Dig, at the west mouth of the hatchery and in the east tunnel. What you've set stays set, and they blow together after the last one. Each of the first two brings Brood Soldiers. Then return to the Mine Clerk."
	},
	Summary = "Rotwood Den"
}
QuestInfoList[91078] = {
	Title = "The Last Shift: The Queen Below",
	Description = {
		"Defeat the Brood Queen in the far northeast of the Rotwood Den's hatchery, then return to the Mine Clerk."
	},
	Summary = "Rotwood Den"
}
QuestInfoList[91079] = {
	Title = "The Thieving Worker",
	Description = {
		"A Laden Brood Worker in the Rotwood Den ran off with the Miner's Ghost's wedding ring. Beat laden workers until one drops it, then return to the ghost in the first tunnel."
	},
	Summary = "Rotwood Den"
}
QuestInfoList[91080] = {
	Title = "Triage",
	Description = {
		"Beat 8 Brood Nurses in the Rotwood Den's hatchery before they heal anyone. A hit stops a heal. Then return to the Salve-Maker by the den's back way out."
	},
	Summary = "Rotwood Den"
}
QuestInfoList[91082] = {
	Title = "A Bad Season: The Trail of Grain",
	Description = {
		"Take Farmer Hale's lunches to the farmhand at Fallowfield Farms' gate, Mabel at the edge of the orchard in the west and Tobb on the island, past the pier. Then follow the spilled grain from the orchard road south across the farm, one spill to the next, and tell Farmer Hale where it ends."
	},
	Summary = "Fallowfield Farms"
}
QuestInfoList[91083] = {
	Title = "A Bad Season: In and Out",
	Description = {
		"Take the ledger from Rook's Strongbox at the back of his camp, in the south of the farm, without being seen. Stay three cells away from the cutpurses: the third time they notice you, you have to leave the camp and start over."
	},
	Summary = "Fallowfield Farms"
}
QuestInfoList[91084] = {
	Title = "A Bad Season: Cooked Books",
	Description = {
		"One of the farm's four feed troughs has been used to feed something. Rook's ledger says where: not in sight of the water, no roof near it, where the ground's already turned. Find it, then return to Farmer Hale."
	},
	Summary = "Fallowfield Farms"
}
QuestInfoList[91085] = {
	Title = "A Bad Season: Furrow",
	Description = {
		"Defeat Furrow, the giant mole under the big field in the south of Fallowfield Farms, then return to Farmer Hale."
	},
	Summary = "Fallowfield Farms"
}
QuestInfoList[91086] = {
	Title = "Straw Men",
	Description = {
		"Bring Mabel 5 Shells from the orchard's Thornback Beetles and 5 Clovers from the Clover Grubs. Then stand her three scarecrows on their posts in the orchard and return to her."
	},
	Summary = "Fallowfield Farms"
}
QuestInfoList[91087] = {
	Title = "Whack-a-Mole",
	Description = {
		"Beat 5 Burrow Moles, each within 5 seconds of popping up under you. They only come up while you're walking. Then return to the farmhand at the gate."
	},
	Summary = "Fallowfield Farms"
}
QuestInfoList[91089] = {
	Title = "The Gardener's Folly: Green Thumb",
	Description = {
		"See the four sights of Mossgate Gardens: the bridge, the Lady's statue in the south, the greenhouse in the southeast and the sundial in the northeast. Bryony's window box at the gatehouse in the northwest is in the shade, and its soil is dry. Get a seed that likes that from one of the garden's monsters and plant it, then return to her. Her almanac says what each seed likes, and which monster carries it.",
		"Sunbell (Mosshopper): sun, dry, soft.",
		"Nutcup (Nutthief): shade, dry, soft.",
		"Deepbulb (Rootworm): shade, damp, soft.",
		"Snapvine (Bloomtrap): sun, damp, stony.",
		"Lurkfern (Root Lurker): shade, damp, stony."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[91090] = {
	Title = "The Gardener's Folly: The Hoarder",
	Description = {
		"Defeat the Hoarder in the north meadow of Mossgate Gardens. When he starts eating from his stash, break it. Then return to Groundskeeper Bryony."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[91091] = {
	Title = "The Gardener's Folly: The Journal",
	Description = {
		"Read the old gardener's journal at the greenhouse in the southeast of Mossgate Gardens. Work out which seed he grew his monster from, and tell Groundskeeper Bryony. Her almanac says what each seed likes, and which monster carries it.",
		"Sunbell (Mosshopper): sun, dry, soft.",
		"Nutcup (Nutthief): shade, dry, soft.",
		"Deepbulb (Rootworm): shade, damp, soft.",
		"Snapvine (Bloomtrap): sun, damp, stony.",
		"Lurkfern (Root Lurker): shade, damp, stony."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[91092] = {
	Title = "The Gardener's Folly: Full Bloom",
	Description = {
		"Plant the right seed in each of Mossgate Gardens' five beds. When they bloom, defeat the Thornmother in the southeast, then return to Groundskeeper Bryony. Each bed shows only two of the three things its seed likes, so where more than one seed would do, look at the other beds first. Bryony's almanac says what each seed likes, and which monster carries it.",
		"Sunbell (Mosshopper): sun, dry, soft.",
		"Nutcup (Nutthief): shade, dry, soft.",
		"Deepbulb (Rootworm): shade, damp, soft.",
		"Snapvine (Bloomtrap): sun, damp, stony.",
		"Lurkfern (Root Lurker): shade, damp, stony."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[91093] = {
	Title = "Once Around",
	Description = {
		"Run once around Mossgate Gardens for Pip: touch his nine flags in order, starting to the north, and get back to him by the bridge within 160 seconds. Talk to him to start a run."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[91094] = {
	Title = "Flowers for the Lady",
	Description = {
		"The Lady's statue in the south of Mossgate Gardens was promised one flower from each of the five garden beds. Cut them while the whole garden's in bloom and lay them in her hands."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[91095] = {
	Title = "The Cooling Springs: Carry the Fire",
	Description = {
		"Light an ember at Kessa's stove in Adderstone Gulch and carry it to the four braziers: up the north ravine, on the climb above it, at the mouth of the crevasses in the east and at the top of the gulch. An ember burns for 30 seconds, and each brazier gives you a new one. Then return to Mountaineer Kessa."
	},
	Summary = "Adderstone Gulch"
}
QuestInfoList[91096] = {
	Title = "The Cooling Springs: The Frost Trail",
	Description = {
		"Follow the trail of frost that starts east of the Middle Spring in Adderstone Gulch and runs into the crevasses. It has five marks. Then return to Mountaineer Kessa."
	},
	Summary = "Adderstone Gulch"
}
QuestInfoList[91097] = {
	Title = "The Cooling Springs: Whiteface",
	Description = {
		"Defeat Whiteface on the northeast ridge of Adderstone Gulch. When he scoops up snow, step off the mark. Then return to Mountaineer Kessa."
	},
	Summary = "Adderstone Gulch"
}
QuestInfoList[91098] = {
	Title = "The Cooling Springs: Rimecoil",
	Description = {
		"Defeat Rimecoil in the hollow in the southeast of Adderstone Gulch. The ice on his scales only comes off beside a burning fire pit, so light the three in the hollow and fight him next to one. Then return to Mountaineer Kessa."
	},
	Summary = "Adderstone Gulch"
}
QuestInfoList[91100] = {
	Title = "Snake Study",
	Description = {
		"Defeat Rock Adders in Adderstone Gulch for eight of Ivo's notes. One that has stiffened in the cold, away from its spring, counts as two. Then return to Ivo by the Middle Spring."
	},
	Summary = "Adderstone Gulch"
}
QuestInfoList[91101] = {
	Title = "The Lost Rope Team",
	Description = {
		"Find the lost climbers' four tokens in Adderstone Gulch: one in the ice walls, one at the highest spring, one behind the frozen falls in the southeast, and one with a big friend on the ridge. Then hang them on the Climbers' Cairn in the north."
	},
	Summary = "Adderstone Gulch"
}
QuestInfoList[91102] = {
	Title = "The Drowned Village: Somebody's Home",
	Description = {
		"Listen at the three doors still standing in the drowned village of Mirefen: one on the west walk, one in the middle of the village and one on the long walk to the east. Then return to Fenwarden Mira. The Reedcutters won't mind you if you don't mind them."
	},
	Summary = "Mirefen"
}
QuestInfoList[91103] = {
	Title = "The Drowned Village: The Man in the Cage",
	Description = {
		"Open Old Toll's cage by the village's east steps in Mirefen, and walk him home to Mira's landing along the west walk. He stops if you get too far ahead, and Reedcutters come after him on the way."
	},
	Summary = "Mirefen"
}
QuestInfoList[91104] = {
	Title = "The Drowned Village: Shrineback",
	Description = {
		"Defeat Shrineback on the southeast shore of Mirefen. Hit him while he's reared up and his belly's bare, then step away before he comes down. Then return to Fenwarden Mira."
	},
	Summary = "Mirefen"
}
QuestInfoList[91105] = {
	Title = "The Drowned Village: The Chieftain's Drums",
	Description = {
		"Defeat Chieftain Vashk in the middle of the drowned village in Mirefen. When he plants his feet, get in close, under the reach of his spear. Then return to Fenwarden Mira."
	},
	Summary = "Mirefen"
}
QuestInfoList[91106] = {
	Title = "The Drowned Village: Whose Village?",
	Description = {
		"Talk to Sedge, a young Reedcutter by the north steps of the village in Mirefen, and decide who the village belongs to. Then return to Fenwarden Mira."
	},
	Summary = "Mirefen"
}
QuestInfoList[91107] = {
	Title = "Slippery Customers",
	Description = {
		"Catch three Gloom Eels alive for Nell: get close to one and use her Eel Net. Then return to Nell on the Eel Walk in Mirefen."
	},
	Summary = "Mirefen"
}
QuestInfoList[91108] = {
	Title = "Forwarding Address",
	Description = {
		"Deliver Old Toll's three letters to the mailboxes at the farmhouse in Fallowfield Farms, the gatehouse in Mossgate Gardens and the top of the Rotwood Den. Then return to Old Toll in Mirefen."
	},
	Summary = "Mirefen"
}
QuestInfoList[91110] = {
	Title = "Finishing Brandr: Two Things at Once",
	Description = {
		"On Emberfall Road, two monsters of the same kind that stay close together in a fight melt into one. Let three or more become one, beat it, and bring Brandr the plate inside."
	},
	Summary = "Emberfall Road"
}
QuestInfoList[91111] = {
	Title = "Finishing Brandr: Tempered",
	Description = {
		"Carry Brandr's plate to Emberfall Hollow and keep up with the walking fire for 40 seconds, near it but not in it. Then take it back to him on Emberfall Road."
	},
	Summary = "Emberfall Hollow"
}
QuestInfoList[91112] = {
	Title = "Finishing Brandr: The Fourth on the Rack",
	Description = {
		"The forge's smiths kept a record of the Einherjar they made. Read the four maker's marks in Forgefall Crater's cold vents, work out Brandr's name, and tell him on Emberfall Road."
	},
	Summary = "Forgefall Crater"
}
QuestInfoList[91113] = {
	Title = "Finishing Brandr: What the Fire Was For",
	Description = {
		"Feed the three furnace mouths in Forgefall Crater 10 Forge Heartcoal each to wake the Heartfire, and beat it. Brandr is waiting just south of it, in the middle of the crater."
	},
	Summary = "Forgefall Crater"
}
QuestInfoList[91114] = {
	Title = "Dead to Rights: Three Complaints",
	Description = {
		"Hear the three loudest of the hanged in the Hangman's Grove: Edda Finch in the old pasture in the west, Joss Arkwright in the east and Wat Tolley by the start of the Gallows Walk in the northwest. Then return to Magistrate Thale in the middle of the village."
	},
	Summary = "Hangman's Grove"
}
QuestInfoList[91115] = {
	Title = "Dead to Rights: In Good Order",
	Description = {
		"Read the court ledger, up the hill northeast of Magistrate Thale in the Hangman's Grove, and find out what's wrong with it. Then talk to Wat Tolley by the start of the Gallows Walk."
	},
	Summary = "Hangman's Grove"
}
QuestInfoList[91116] = {
	Title = "Dead to Rights: The Last Walk",
	Description = {
		"Walk from Wat Tolley in the Hangman's Grove to the gallows in the north, straight up the middle. Your minimap marks the next of the four points, and the ones you've passed stay done. The Hanging Trees only move while you aren't looking at them, and hurt you if they catch you from behind. Then return to Wat."
	},
	Summary = "Hangman's Grove"
}
QuestInfoList[91117] = {
	Title = "Dead to Rights: The Hangman",
	Description = {
		"Dress the gallows in the north of the Hangman's Grove with 5 Decomposed Ropes and 3 Shroud Scraps, and defeat the Hangman. When he hides in a row of three hoods, only one of the three tells the truth: work out which one is the Hangman, and point him out. Then return to Wat Tolley."
	},
	Summary = "Hangman's Grove"
}
QuestInfoList[91118] = {
	Title = "Dead to Rights: The Verdict",
	Description = {
		"Go back to Magistrate Thale in the middle of the Hangman's Grove, and decide what happens to him."
	},
	Summary = "Hangman's Grove"
}
QuestInfoList[91119] = {
	Title = "A Tree With Nobody In It",
	Description = {
		"Find a tree in the southwest of the Hangman's Grove that nobody was ever hanged from. Tansy knows of three: one southwest of her, one down south by the water, and one just east. Look at what's on each, then hang a swing on the right one with 2 Decomposed Ropes and 3 Shroud Scraps. Items in your Kafra storage count too. Then return to Tansy."
	},
	Summary = "Hangman's Grove"
}
QuestInfoList[91120] = {
	Title = "Exhibits",
	Description = {
		"Find the five exhibits scattered around the edges of the Hangman's Grove: in the far west beside the Gallows Walk, at the southern tip, in the southwest by the water, at the northern edge east of the gallows, and in a hollow east of the village. Then bring them to Barnaby Strix, Esq., in the far east."
	},
	Summary = "Hangman's Grove"
}
-- Emberfall (npc/custom/ember_people.txt)
QuestInfoList[91121] = {
	Title = "Embers from the Sky: Firebreak",
	Description = {
		"Close the 3 gaps around Oswin's cottage in the west of Emberfall Road with slag: (92, 224), (74, 224) and (66, 184). Slagback Beetles leave it where they die, down the middle of the map. You can carry 3 at a time. Then talk to Oswin (76, 194)."
	},
	Summary = "Emberfall Road"
}
QuestInfoList[91122] = {
	Title = "Embers from the Sky: The Trail",
	Description = {
		"Pick up the 6 star-iron shards along Emberfall Road, one after the other, before they go cold: you have 90 seconds from the first, by the hole in the north (116, 236). Each one lights up when it's its turn, and it's marked on your minimap. If they go cold, start again at the first. Then return to Oswin (76, 194)."
	},
	Summary = "Emberfall Road"
}
QuestInfoList[91123] = {
	Title = "Embers from the Sky: Into the Dark",
	Description = {
		"Find Perrin in the south of Emberfall Hollow (143, 38), and lead him to Scout Eir's camp in the east (361, 205). He only walks while you stand in the light, or carry some: Kindleflies leave lights behind where they die, and the pools and the walking fire light up what's around them. If you leave him, he waits where he is."
	},
	Summary = "Emberfall Hollow"
}
QuestInfoList[91124] = {
	Title = "Embers from the Sky: The Swarm's Heart",
	Description = {
		"Defeat the Kindled Regent on the north bank of the big pool in the west of Emberfall Hollow (104, 199). If she isn't there, touch the bed of embers that she sleeps on (104, 202). Then return to Perrin at Scout Eir's camp (361, 205)."
	},
	Summary = "Emberfall Hollow"
}
QuestInfoList[91125] = {
	Title = "Embers from the Sky: Quench the Unfinished",
	Description = {
		"In Forgefall Crater, lead 5 of the Unfinished within 3 cells of a cold vent, where they hiss and get soft, and defeat them before they dry. The vents glow blue all around the ring, and they're marked on your minimap. Then return to Tova in the southwest (40, 46)."
	},
	Summary = "Forgefall Crater"
}
QuestInfoList[91126] = {
	Title = "Embers from the Sky: The Heart of the Forge",
	Description = {
		"Hold Tova's spark to the 3 furnace mouths around the middle of Forgefall Crater, in the west, in the north and in the southeast, and defeat the Heartfire that they wake. If it isn't there, blow on its bed in the middle (130, 138). Then return to Tova (40, 46)."
	},
	Summary = "Forgefall Crater"
}
QuestInfoList[91127] = {
	Title = "Runaway Hares",
	Description = {
		"Catch 5 of Oswin's Singed Hares north and south of his cottage. Each one hops away from you 3 times, and then it's out of breath and you can pick it up. Then return to Oswin (76, 194)."
	},
	Summary = "Emberfall Road"
}
QuestInfoList[91128] = {
	Title = "The Weaver's Nests",
	Description = {
		"Burn the 4 nests around the Emberweaver's clearing in the northeast of Emberfall Road with Oswin's torch. Webs turn around each of them, with one gap: walk in with the gap. A web holds you for a moment and puts your torch out. Then return to Oswin (76, 194)."
	},
	Summary = "Emberfall Road"
}
QuestInfoList[91129] = {
	Title = "Spore Samples",
	Description = {
		"Collect the spores of 5 Soulcaps in Emberfall Hollow: wait until one puffs itself up, hit it then, and be at least 4 cells away when it goes off. Then return to Perrin at Scout Eir's camp (361, 205)."
	},
	Summary = "Emberfall Hollow"
}
QuestInfoList[91130] = {
	Title = "Relight the Pools",
	Description = {
		"Carry 3 Kindle-lights at once to each of the 4 dim pools in Emberfall Hollow. Kindleflies leave the lights behind where they die, and a light lasts 30 seconds. The pools are marked on your minimap. Then return to Perrin at Scout Eir's camp (361, 205)."
	},
	Summary = "Emberfall Hollow"
}
QuestInfoList[91131] = {
	Title = "Overdone",
	Description = {
		"Defeat 10 Finished Einherjar or Archers in Forgefall Crater. The Unfinished get harder every time the forge beats, every 45 seconds, and after 5 beats they're finished. A cold vent starts them over. Then return to Tova (40, 46)."
	},
	Summary = "Forgefall Crater"
}
QuestInfoList[91132] = {
	Title = "Grounded",
	Description = {
		"Bring the Ashwing down 3 times. It flies around the rim of Forgefall Crater: shoot it, or stand still where it can see you until it comes down. If it isn't there, whistle at the perch in the northeast (203, 183). Then return to Tova (40, 46)."
	},
	Summary = "Forgefall Crater"
}
-- The Lady's Debt and Gloamhaven Manor (npc/custom/gloam_debt.txt and gloam_people.txt)
QuestInfoList[91133] = {
	Title = "The Lady's Debt: A Face in a Locket",
	Description = {
		"The locket from the Moonlit Lady's court has half a crest in it. Show it to Pellam, by the camp's green on Greenwood Road (52, 86). The same crest was carved on 3 things along that road: a milestone in the south, where the trees give up, a signpost that the monkeys keep on a rock in the north, and a stone at the far end of the old bridge. They aren't marked on your map: Pellam wants you to look. Then put the pieces in order for him."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91134] = {
	Title = "The Lady's Debt: The Last Guests",
	Description = {
		"Cuthbert keeps a gate past the graveyard, in the southeast of the Haunted Woods (348, 88), and he wants to see an invitation. Get a quarter of it from each of the 4 guests on the road, who are marked on your minimap: carry a light from the graveyard (318, 90) to Wilfred without being hit, dance 8 steps with Cora, find Ludo's other glove, and sit with Prudence for 45 quiet seconds. Then return to Cuthbert."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91135] = {
	Title = "The Lady's Debt: What Cuthbert Saw",
	Description = {
		"Listen to Cuthbert tell about the wedding (348, 88). He says 6 things, and 3 of them can't be true. Show him what proves it: the invitation, the crest or the locket. Showing him the wrong thing costs nothing."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91136] = {
	Title = "The Lady's Debt: The White Wolf",
	Description = {
		"Howl at the standing stone by the tarn in Wolfrun Hills (212, 214), and follow the white wolf to Bran's grave in the west (36, 202). It waits when you fall behind, and if you lose it, howl again. Read what's under the stone, and open the locket there. It shows you Bran's last night: keep out of the lanterns' light all the way east, and click the wolf when you need the men to look away."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91137] = {
	Title = "The Lady's Debt: Under the Shrine",
	Description = {
		"Find Brother Ancel at the Broken Shrine in the Mirefen (306, 78). Open the locket in the dark water next to it (320, 70), and answer as Lord Vane did. Then stand on the lit stones while the water comes up, 3 times, and talk to Brother Ancel."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91138] = {
	Title = "The Lady's Debt: Something Old",
	Description = {
		"Get what the bride had. The veil's in Mossgate Gardens: plant Winifred Lowe's 5 seed beds (116, 276), put your foot on each seed when it jumps out, and keep the Nutthieves off the beds for 45 seconds. The cake's from Fallowfield Farms: find the 4 things in Dorothea's riddles (226, 262). Then bring both to Cuthbert in the Haunted Woods (348, 88)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91139] = {
	Title = "The Lady's Debt: Three Shards",
	Description = {
		"Find the 3 pieces of the mirror from the manor's hall. One's in the Rotwood Den, beside something that's asleep (99, 88): go a step or two at a time, and stand still in between. One's in Spore Hollow (164, 271), among 4 mushrooms that look like it, and a mirror never gets your name right. One's on the black ice in Adderstone Gulch: push off from stone to stone, starting by the west shore (208, 74). Then return to Cuthbert in the Haunted Woods (348, 88)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91140] = {
	Title = "The Lady's Debt: The Midnight Wedding",
	Description = {
		"Look into the glass by the gate (356, 91), and you're standing in the night of the wedding. Take the key from its hook there (346, 92), look into the glass again, and open the gate (351, 95). Then go to the wedding as Isolde: walk up the aisle when the guests sit back, answer Brother Ancel what she'd have answered, and stay on your feet for 12 strokes of the clock. Then talk to Cuthbert (348, 88)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91141] = {
	Title = "The Lady's Debt: Till Death",
	Description = {
		"Defeat Lord Corvin Vane at the altar of Gloamhaven Manor, on its top floor (80, 144). He crosses from one chapel to the other every 30 seconds, and his shadow shows where he comes out: follow him with the Gloaming Mirror, or he heals. If he isn't there, read from the open book next to the altar. Then go to the chapel's porch (80, 26)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91142] = {
	Title = "The Bride's Room",
	Description = {
		"Find what Isolde wrote about Rowan. The key hangs at the end of the servants' passage in the Ruined Wings (236, 146), the desk is in the bride's room in the Living Wings (206, 142), and the rest of the page is up the chimney of the same room in the Ruined Wings (192, 123). Then return to Rowan in the Living Wings (112, 24)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91143] = {
	Title = "A Garden Again",
	Description = {
		"Plant the 6 flower beds in the garden in the northwest of the Hall. Water a bed in the Living Hall, use the Gloaming Mirror, and plant it in the Ruined Hall within 40 seconds. Then return to Winifred Lowe in the Ruined Hall (140, 34)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91144] = {
	Title = "Every Lock in the House",
	Description = {
		"Defeat Butler Graves in the dining room of the Living Hall (198, 82) for his keys. If he isn't there, ring the bell pull by the head of the table (206, 82). Then open the 4 strongboxes in the living house, in rooms without a door: the cellar (234, 30) and the glasshouse (198, 200) in the Hall, the kennels in the Wings (62, 30), and the sacristy in the Chapel (130, 150). Use the Gloaming Mirror to get in. Then return to Jasper in the Living Hall (140, 34)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91145] = {
	Title = "Two Letters",
	Description = {
		"Take Isolde's letter to Bran's grave in the west of Wolfrun Hills (36, 202), and put it under the top stone. Then return to Isolde in the porch of Gloamhaven Manor's chapel (80, 26)."
	},
	Summary = "Gloamhaven Manor"
}
QuestInfoList[91013] = {
	Title = "The Last Shift: Laid to Rest",
	Description = {
		"The Old Prospector's crew never made it out of the Rotwood Den. Defeat 5 Dead Delvers and the Delver Foreman in the Old Dig, the den's western cave, then return to the Old Prospector by the crew's memorial at the bottom of it."
	},
	Summary = "Rotwood Den"
}

-- Act 2's side quests (npc/custom/act2_side.txt)
QuestInfoList[92001] = {
	Title = "The Silted Well",
	Description = {
		"Dunewatch's well keeps silting up. Bring the Well Digger 20 Grit from the Dune Crawlers and 15 Blue Hairs from the Kobolds of Sunscorch Flats."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92002] = {
	Title = "Light the Crypt",
	Description = {
		"The Embalmer's dead shun the light. Light all four old braziers in the Embalmer's Crypt, then return to Brother Halim. They stay lit, but each one wakes more Crypt Mummies than the last."
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[92003] = {
	Title = "The Tanner's Hides",
	Description = {
		"The Tanner needs hide, stem fiber and shell for her armor. Bring her 10 Animal's Skins from the Canyon Striders, 8 Tough Scalelike Stems from the Spine Cacti and 10 Solid Shells from the Canyon Chitterers or Shellback Beetles, all in Chittering Canyon."
	},
	Summary = "Chittering Canyon"
}
QuestInfoList[92004] = {
	Title = "The Tomb Robber",
	Description = {
		"Somebody is opening tombs in the Valley of Kings. Search the four robbed ones, which your minimap marks, in any order. The robber hides behind the coffin of the last. Take the Broken Pharaoh Emblem from him and bring it to Inspector Farrow, at his tent in the middle of the valley."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[92005] = {
	Title = "Wanted: Elites",
	Description = {
		"The Bounty Board in Dunewatch pays for elite monsters. Defeat 5 elites anywhere in Act 2, then return to the Bounty Board. It posts a new bounty every day."
	},
	Summary = "Act 2"
}
QuestInfoList[92006] = {
	Title = "Hold the Oasis",
	Description = {
		"Strike the spring stone at the Mirage Oasis and hold it through three waves of monsters and the Oasis Lurker, then claim your reward at the stone."
	},
	Summary = "Mirage Oasis"
}
QuestInfoList[92007] = {
	Title = "The Surveyor's Cairns",
	Description = {
		"The Cartographer is mapping the desert. Walk up to the four survey cairns in Chittering Canyon, the Windswept Wastes, the Mirage Oasis and the Valley of Kings, then return to him."
	},
	Summary = "Act 2 fields"
}
QuestInfoList[92008] = {
	Title = "The Sun King's Chronicle",
	Description = {
		"The Archivist of Dunewatch wants the Sun King's story. Read the chronicle tablets on the first three floors of the Sun King's Descent and follow the last one to the king's sealed vault."
	},
	Summary = "Sun King's Descent"
}
QuestInfoList[92009] = {
	Title = "Glass From the Sky",
	Description = {
		"Glasswright Nadim can't make the Glassfall's glass cool. Bring him 15 Fused Glass and 5 Glassheart Embers from the monsters of Glassrain Flats. He waits by the flats' waypoint."
	},
	Summary = "Glassrain Flats"
}
QuestInfoList[92010] = {
	Title = "Eye of the Storm",
	Description = {
		"Lightning in the Glasstorm Wastes leaves spires of glass behind. Shatter six of them with three or more monsters around each, then return to Stormwatcher Samira by the wastes' waypoint."
	},
	Summary = "Glasstorm Wastes"
}

QuestInfoList[92011] = {
	Title = "The Sealed Door",
	Description = {
		"A tomb under the Glasstorm Wastes was shut with three glass seals, and the storm scattered them: one on Glassrain Flats and two in the wastes. Find all three, then return to Stormwatcher Samira by the wastes' waypoint."
	},
	Summary = "Glassfall"
}
QuestInfoList[92012] = {
	Title = "The Glass Apprentice: Read by Light",
	Description = {
		"Glasswright Nadim's apprentice left three glass panes on Glassrain Flats that can only be read with light behind them. Turn the mirrors until the light ends on each one, and read it. Then take the exit in the east to the Glasstorm Wastes, and look for her by the Sealed Door in the middle."
	},
	Summary = "Glassrain Flats"
}
QuestInfoList[92013] = {
	Title = "The Glass Apprentice: Catching Lightning",
	Description = {
		"Ruya needs her rod charged. In the Glasstorm Wastes, stand on the spot the lightning has marked and let it hit you, three times. Then take the rod back to her by the Sealed Door."
	},
	Summary = "Glasstorm Wastes"
}
QuestInfoList[92014] = {
	Title = "The Glass Apprentice: He Talks to Himself",
	Description = {
		"Listen to the Sealed King. Stay within two rooms of him for 30 seconds in all while he walks the Sealed Tomb's maze, then return to Ruya by the Sealed Door."
	},
	Summary = "The Sealed Tomb"
}
QuestInfoList[92015] = {
	Title = "The Glass Apprentice: A King's Reflection",
	Description = {
		"The Sealed King follows whoever is nearest. Lead him over all three slabs of black glass in the Sealed Tomb before he goes back to his chamber, and be close by at the last. The minimap marks the slabs he hasn't crossed yet. Then return to Ruya by the Sealed Door."
	},
	Summary = "The Sealed Tomb"
}
QuestInfoList[92016] = {
	Title = "Three Bounties",
	Description = {
		"You copied three jobs from the bounty board at the Mirage Oasis. The board shows the list and your progress on each job. It pays 2 Sun Coins for each job, 3 if it's a boss, and 2 more once all three are done. New jobs go up every day, and finished ones still pay."
	},
	Summary = "Act 2"
}

-- Sunscorch Flats (npc/custom/sunscorch.txt)
QuestInfoList[92017] = {
	Title = "The Sun Road: The Archivist",
	Description = {
		"Archivist Nasrin at the gatehouse on Sunscorch Flats wants to know what the Sun Road was for. Read the three broken mirror towers along the wall, two north of her and one to the east. The minimap marks them. Then go back to her."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92018] = {
	Title = "The Sun Road: Stolen Plates",
	Description = {
		"The kobolds have taken the brass plates off the mirror towers. Search the four scrap heaps in the Scrapyard, east along the wall. The minimap marks the ones you haven't searched, and kobolds guard each of them. Then take the plates to Archivist Nasrin."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92019] = {
	Title = "The Sun Road: The Plate in the Haze",
	Description = {
		"Five plates stand in the Haze, south of the wall, and only one is really there. Find it and copy it down. The Sunglass Lens in your bag marks the false ones red on the minimap and the real one gold. Touch a false one and they all change places. Then go back to Archivist Nasrin."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92020] = {
	Title = "The Sun Road: Swallowed Whole",
	Description = {
		"The Sunback Packleader ate the last plate. He basks on a rock in the west of the flats, at 88, 178, and comes back 10 minutes after he dies. While it's hot the rock heals him, so pull him away from it, and step to his side when his throat glows. Then go back to Archivist Nasrin."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92021] = {
	Title = "The Sun Road: The Legend",
	Description = {
		"You have all six plates. Work out the order they were cut in, and read them to Archivist Nasrin at the gatehouse. Together they make one message. Your log has them under Six Plates."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92022] = {
	Title = "The Deserter",
	Description = {
		"Brakk, a kobold who has left the Scrapyard, wants his toolbox back. It's under a red cloth at the east end of the Scrapyard, and the minimap marks it. Take it to him by the lake in the southeast. Or tell his old crew boss, Rivet, where he's hiding, and be paid for it."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92023] = {
	Title = "Mirror, Mirror",
	Description = {
		"Help Archivist Nasrin mend the mirror tower in the northwest corner of the flats. The frame takes 15 Mirror Brass, from the kobolds. The glass takes 10 Shimmer Dust, from the Heat Shimmers in the Haze. Then carry the glass from her to the tower at 34, 304, on foot and without taking a hit. If it breaks, she'll make another."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[92024] = {
	Title = "Wyrm Bounty",
	Description = {
		"Caravan Master Odile, by the eastern way out of the flats, pays 3 Sun Coins once a day for the Dune Wyrm. It comes up anywhere, 22 to 30 minutes after the last one died, and she knows where it was last. When it's underground, move as soon as the ripple stops."
	},
	Summary = "Sunscorch Flats"
}
-- The Whistling Spires (npc/custom/whistling_spires.txt)
QuestInfoList[92025] = {
	Title = "Four Old Nests",
	Description = {
		"Tarek, a caravan scout on the Whistling Spires, is drawing a map of them and is missing four old nests. All he has is a line about each: 'Where the wind runs west, and turns back.' 'At the end of the long road northeast, where there's nothing left but the view.' 'In the crook of the eastern rocks, a little south of that road.' 'Follow the sunrise from the lowest roost, and climb until the ground runs out.' Find all four, then go back to him, south of the way in from the flats."
	},
	Summary = "Whistling Spires"
}
-- The Embalmer's Crypt (npc/custom/embalmers_crypt.txt)
QuestInfoList[92026] = {
	Title = "The Seven Locks: The Brewer",
	Description = {
		"Brother Halim, at the way into the crypt, was a priest of the sun until he asked where the king's body went. Seven chambers along the top of the crypt are sealed, and each lock wants the right canopic jar. The jackal keeps the stomach. Try the Jackal Jar he gave you on the first door, at the west end of the top corridor, and tell him what the tablet inside says."
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[92027] = {
	Title = "The Seven Locks: Loose Pages",
	Description = {
		"The Embalmer wrote down which jar keeps what. Find six pages of his ledger. His acolytes carry them, in the embalming rooms in the southwest of the crypt. Then go back to Brother Halim."
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[92028] = {
	Title = "The Seven Locks: Seven Doors",
	Description = {
		"Open the other sealed doors, read every tablet, and go back to Brother Halim. Each door has somebody carved over it. Work out what they'd have missed the most, and give the door the jar that keeps it. A wrong jar breaks. Bound Servants in the east carry jars, and Halim swaps two of one for one of another.",
		"- \"A brewer. He tasted every cask himself.\"",
		"- \"A flute player. She played until nothing was left to play with.\"",
		"- \"A cook. He never sent out a dish he hadn't finished first.\"",
		"- \"A cupbearer. He drank what the king would not.\"",
		"- \"A pearl diver. He stayed under longer than any man.\"",
		"- \"A miser. When the robbers came, he swallowed his rings.\"",
		"- \"A general. They said his courage sat below his ribs.\""
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[92029] = {
	Title = "The Seven Locks: For Return",
	Description = {
		"Put one of each canopic jar on the altar north of the great hall. The Tomb Guardian comes first, and Fire does nothing to him. Then comes the Embalmer. Defeat him, and tell Brother Halim the last thing he says."
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[92030] = {
	Title = "Lost Memories",
	Description = {
		"Sefu, a ghost northeast of the altar, can't remember who he was. Five of his things are behind five of the sealed doors in the north. Find them all, then go back to him. The one behind the fourth door only makes sense once you have the others."
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[92031] = {
	Title = "Oil and Fire",
	Description = {
		"Brother Halim says the dead only stay down if they burn. Finish 20 Crypt Mummies with a Fire attack, and 3 Embalmed elites with Fire or Holy. Only the last blow counts. Halim sells Flame Converters for weapons, and lamp oil that makes any attack burn."
	},
	Summary = "Embalmer's Crypt"
}
-- Chittering Canyon (npc/custom/canyon.txt)
QuestInfoList[92032] = {
	Title = "Quiet Steps",
	Description = {
		"Nix, a deaf guide in the west of Chittering Canyon, walks past the insects every day and never wakes them. Click the chalk mark in the north, by the way out to the Windswept Wastes, kill 30 monsters on your way around the ring, and click the chalk mark in the south. If your noise reaches 100, the canyon wakes up and nothing you kill counts until it calms down a minute later. What you kill matters as much as how fast."
	},
	Summary = "Chittering Canyon"
}
QuestInfoList[92033] = {
	Title = "Queen of Blades",
	Description = {
		"Defeat the Scythe Matriarch on the ridge in the middle of Chittering Canyon, and bring Nix 3 Scythe Shards from her or from Ridge Mantises. When she spreads her scythes, don't stand diagonally from her."
	},
	Summary = "Chittering Canyon"
}
QuestInfoList[92034] = {
	Title = "Canyon Cull",
	Description = {
		"Once a day: kill 40 Canyon Chitterers and the Chirring Elder, then go back to the cull board in the south of the canyon for 3 Sun Coins. The Elder comes at most every 15 minutes, when somebody's noise reaches 100."
	},
	Summary = "Chittering Canyon"
}
-- The Burrow (npc/custom/burrow.txt)
QuestInfoList[92035] = {
	Title = "Bring Rafi Home",
	Description = {
		"Ranger Odo's mapmaker is still in the Burrow, and he won't leave until his map is done. Find Rafi at each of his four stops, one in each tunnel, and keep the hive off him while he draws. The mark on your minimap leads to him, and then back to Odo in the first tunnel."
	},
	Summary = "The Burrow"
}
QuestInfoList[92036] = {
	Title = "The Thief Who Talks",
	Description = {
		"Wear Masking Musk and walk past ten different Hive Soldiers on the Burrow's second floor, within 4 cells of each. One that's after you doesn't count until it has lost you. Then go back to Skitter, west of the fungus. If you run out of Musk, ask Skitter for more."
	},
	Summary = "The Burrow"
}
QuestInfoList[92037] = {
	Title = "What They Carry",
	Description = {
		"Search the three nests in the northwest of the Burrow's second floor for what the hive brought in, and tell Skitter how it was broken. Your minimap marks them."
	},
	Summary = "The Burrow"
}
QuestInfoList[92038] = {
	Title = "The Regent",
	Description = {
		"Defeat the Hive Regent in the southeast of the Burrow's second floor. When it sprays you, wash in the water beside it. Then go back to Skitter."
	},
	Summary = "The Burrow"
}
QuestInfoList[92039] = {
	Title = "What's Left",
	Description = {
		"The Hive Regent's young are in its chamber, in the southeast of the Burrow's second floor. Decide what happens to them. It's for good."
	},
	Summary = "The Burrow"
}
QuestInfoList[92040] = {
	Title = "Royal Feast",
	Description = {
		"Kill 25 Brood Pupae in the Burrow's fourth tunnel. Then beat the Crimson Moth, at the west end of the second, within 3 minutes of your third helping of jelly. Each pupa you break gives a helping, and they only add up while the last one's still working. The Brood Jelly in your bag doesn't count. Then go back to Ranger Odo in the first tunnel."
	},
	Summary = "The Burrow"
}
QuestInfoList[92041] = {
	Title = "Shiny Things",
	Description = {
		"Bring Skitter one of each: Mirror Brass and Gold Dust from Sunscorch Flats, a Chitin Edge from Chittering Canyon, a Human Jar from the Embalmer's Crypt and Glow Ichor from the Burrow's Glowback Beetles. What's in your storage counts."
	},
	Summary = "The Burrow"
}
-- The Windswept Wastes (npc/custom/wastes.txt)
QuestInfoList[92042] = {
	Title = "Hold On",
	Description = {
		"Sit out three gusts of wind on the Windswept Wastes: one behind a rock, one behind a rock inside the crater and one by the still pool. A rock keeps a gust off you when it's within 2 cells of you, on the side the wind comes from. Your minimap marks the places, and any rock will do. Then go back to Captain Zenna at the pool."
	},
	Summary = "Windswept Wastes"
}
QuestInfoList[92043] = {
	Title = "Whispers",
	Description = {
		"Stand beside each of the four old standards in the crater until a gust goes through it, and listen. Your minimap marks them. Then go back to Captain Zenna at the still pool."
	},
	Summary = "Windswept Wastes"
}
QuestInfoList[92044] = {
	Title = "The Hunter",
	Description = {
		"Defeat Galefang, on the ridge in the northwest of the Windswept Wastes. When he howls, he pulls in everyone who doesn't have a rock behind them. Then go back to Captain Zenna at the still pool."
	},
	Summary = "Windswept Wastes"
}
QuestInfoList[92045] = {
	Title = "Where the Dead Belong",
	Description = {
		"Captain Zenna's old muster roll lists four regiments, but the soldiers' names were cut out. Match each of the four names you heard in the crater to its regiment. What each one said is in your quest log, under Whispers: The Names. Zenna is at the still pool."
	},
	Summary = "Windswept Wastes"
}
QuestInfoList[92046] = {
	Title = "Sail the Sand",
	Description = {
		"Ride Pim's sand sled past nine flags in order, in 75 seconds. Your minimap shows the next one. Pim is by the way out to the Mirage Oasis, and the flag at the finish takes you back there. The sled is faster with the wind behind it."
	},
	Summary = "Windswept Wastes"
}
QuestInfoList[92047] = {
	Title = "Feathers in the Storm",
	Description = {
		"Bring Captain Zenna 10 Storm Feathers. Gale Hounds and Sky Drakes on the Windswept Wastes drop them, and during the Tempest anything there can. What's in your storage counts."
	},
	Summary = "Windswept Wastes"
}
-- The Mirage Oasis (npc/custom/mirage_oasis.txt)
QuestInfoList[92048] = {
	Title = "A Friendly Rivalry",
	Description = {
		"Vex Calloway bets you can't beat Old Sawtooth within 10 minutes. Look at the drowned water carrier on the lake's west side and wait by the water, and he comes. Then go back to Vex, on the road down from the Windswept Wastes. If you lose, you can try again."
	},
	Summary = "Mirage Oasis"
}
QuestInfoList[92049] = {
	Title = "Bait and Patience",
	Description = {
		"Bring Captain Rourke 10 Brine Pearls, 5 Sundew Nectar and 5 Stolen Dates for his bait. Shore Crabs and Bladefins drop the pearls, Oasis Sundews on the lake's east side drop the nectar, and Date Thieves in the palm grove drop the dates. Rourke is on the point in the lake. What's in your storage counts."
	},
	Summary = "Mirage Oasis"
}
QuestInfoList[92050] = {
	Title = "Bait and Patience: The Leviathan",
	Description = {
		"Have Captain Rourke throw the Rare Bait in, and defeat the Oasis Leviathan when it comes up. When the water spins, back away from it, and keep off the marks. If it gets away, Rourke makes you another bait for free."
	},
	Summary = "Mirage Oasis"
}
QuestInfoList[92051] = {
	Title = "Sticky Fingers",
	Description = {
		"Get Trademistress Ayla's six crates back from the Date Thieves who took them, in the palm grove. Your minimap shows them. They run for the nearest palm when you come close, so defeat them before they get there. Then go back to Ayla."
	},
	Summary = "Mirage Oasis"
}
QuestInfoList[92052] = {
	Title = "Which Water?",
	Description = {
		"Stand in five of the oasis's real pools for Trademistress Ayla. A real pool glints every few seconds. A false one doesn't: it drains your SP, and a monster lives in it. Which ones are false changes every 10 minutes. The pools are marked, and you keep your count if you leave."
	},
	Summary = "Mirage Oasis"
}
-- The Bitter Wells (npc/custom/bitter_wells.txt)
QuestInfoList[92053] = {
	Title = "Sweet Water",
	Description = {
		"One of the five Bitter Wells still has sweet water at the bottom. Yusra gave you four signs to find it by, and they're in this log. Fill her jar there and carry it to Trademistress Ayla at the Mirage Oasis, on foot. A hit spills one of its five cups. If you teleport or fall, the jar stays where you were, and your minimap shows it. If it runs dry, fill it again at the same well."
	},
	Summary = "The Bitter Wells"
}
-- The Valley of Kings (npc/custom/valley_of_kings.txt)
QuestInfoList[92054] = {
	Title = "What He Knows",
	Description = {
		"Question the robber behind Inspector Farrow's tent. He answers three questions at a time, and two good ones get him talking. Ask about what you found in the tombs: it's in this log, under The Tomb Robber: Four Clues. What he has already told you counts the next time you talk to him."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[92055] = {
	Title = "The Stolen Seal",
	Description = {
		"The Tomb Champion took the crew's map of the seals. Defeat him in his court in the southwest of the valley, which your minimap marks. When he plants his blade, get to his side. He's back 10 minutes after he falls. Take the map to Inspector Farrow."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[92056] = {
	Title = "What Stirs",
	Description = {
		"Pharaoh's Shade knows why the tombs are being robbed. Defeat him in the far south of the valley, which your minimap marks, and listen to what he says at the end. He's back 22 to 30 minutes after he falls. Then go back to Inspector Farrow."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[92057] = {
	Title = "Broken Formation",
	Description = {
		"The Tomb Hierophant marches with four Tomb Legionnaires and a Bone Archer on the valley's eastern road. Defeat all six within 30 seconds of the first, or those who fell get up again. The count shows on your screen, and your minimap shows where they are. Then go back to Inspector Farrow."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[92058] = {
	Title = "Don't Look",
	Description = {
		"Defeat 10 Gorgons in the middle of the valley, which your minimap marks, for Inspector Farrow. One that turns you to stone doesn't count. When her eyes glow you have two seconds to get behind her. The count stays when you leave or fall."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[92059] = {
	Title = "Charting the Dead",
	Description = {
		"The Cartographer wants all eight tombs of the valley on the map. Walk up to each one: your minimap marks those that are left. Then go back to the Cartographer, by the western way out to the Windswept Wastes."
	},
	Summary = "Valley of Kings"
}

-- The Kings' Road (npc/custom/kings_road.txt)
QuestInfoList[92060] = {
	Title = "Six Kings",
	Description = {
		"Somebody struck the names off the six statues of the Kings' Road, and Sabri the stonecutter wants them back. Sit down in front of each statue, along the avenue inside the walls, and it tells you who it was. Your minimap marks those that are left. What they say is in this log once you've heard all six. Then answer Sabri's three questions: he works in the west of the road."
	},
	Summary = "The Kings' Road"
}

-- The Sun King's Descent (npc/custom/descent.txt)
QuestInfoList[92061] = {
	Title = "Tools of the Trade",
	Description = {
		"Bashir can't leave without his crew's tools. They dropped five of them on the first floor of the Sun King's Descent when they ran, and your minimap marks each one. Stand right next to one to dig it out, which takes 3 seconds. Two lie under cracked ceilings: when you step under one, it comes down 2 seconds later, and then it's quiet for a minute. Bring all five back to him in the robbers' camp."
	},
	Summary = "Sun King's Descent F1"
}
QuestInfoList[92062] = {
	Title = "Breathing Room",
	Description = {
		"The last Sunkeeper wants quiet. Put out 10 Pyre Spirits on the third floor of the Sun King's Descent. They're in the two halls of vents in the east, which your minimap marks. A Pyre Spirit bursts half a second after it dies. If you're within 2 cells of it, the burst hurts you. Your party's kills on the map count too."
	},
	Summary = "Sun King's Descent F3"
}

-- The Sun King's Sanctum (npc/custom/sanctum.txt) and Into the Sun (npc/custom/into_the_sun.txt)
QuestInfoList[92063] = {
	Title = "Every Chest a Question",
	Description = {
		"The Seneschal wants to see you tell a gift from a mouth. Open the king's gift in all four vaults of the Sanctum, which your minimap marks. In each vault one of the five chests holds the gift, two are Mimics and two are empty. A Mimic's lid breathes every few seconds. A vault counts even if you've already had today's gift from it. Then go back to him."
	},
	Summary = "Sun King's Sanctum"
}
QuestInfoList[92064] = {
	Title = "Into the Sun: The Burned Man",
	Description = {
		"Something is breathing under the Valley of Kings. One of Vex Calloway's crew never came back up: Inspector Farrow wants you to talk to Bashir, in the robbers' camp in the northwest of the first floor of the Sun King's Descent."
	},
	Summary = "Sun King's Descent F1"
}
QuestInfoList[92065] = {
	Title = "Into the Sun: Scorch Marks",
	Description = {
		"Vex ran down, with his boots on fire. Follow the four marks he left on the first floor of the Sun King's Descent. Your minimap shows the next one each time, and you have to stand right next to it to read it. Two of them lie under cracked ceilings."
	},
	Summary = "Sun King's Descent F1"
}
QuestInfoList[92066] = {
	Title = "Into the Sun: Lost in the Smoke",
	Description = {
		"Somebody is calling for help in the smoke, in the west of the second floor of the Sun King's Descent. Your minimap marks the place."
	},
	Summary = "Sun King's Descent F2"
}
QuestInfoList[92067] = {
	Title = "Into the Sun: The Key",
	Description = {
		"The Molten Salamander has built its nest on the last Sunkeeper's key. It lies in the southwest of the second floor of the Sun King's Descent, and it's back 10 minutes after it falls. When it breathes in, get off its line. Then take the key to the last Sunkeeper, in the northwest of the third floor."
	},
	Summary = "Sun King's Descent F2"
}
QuestInfoList[92068] = {
	Title = "Into the Sun: What the Fire Was For",
	Description = {
		"The last Sunkeeper asks three questions of everybody who wants to pass. The answers are in your log, under What the Fire Was For: Your Notes. A wrong one costs you nothing."
	},
	Summary = "Sun King's Descent F3"
}
QuestInfoList[92069] = {
	Title = "Into the Sun: Cinderhorn",
	Description = {
		"Cinderhorn guards the gate to the Sanctum, in the south of the third floor of the Sun King's Descent. It's back 20 minutes after it falls. When it lowers its horns, get off its line. Then go down through the gate and talk to the Seneschal, in the south of the Sanctum."
	},
	Summary = "Sun King's Descent F3"
}
QuestInfoList[92070] = {
	Title = "Into the Sun: The Sun King",
	Description = {
		"The Sun King is awake, on his throne in the north of the Sanctum. Defeat him, and then decide what becomes of his crown. Get out of his sight when he gathers his light, and turn the four mirrors when it goes out. If he isn't there, strike the gong beside the throne. This kill counts for the Sheriff's quest too."
	},
	Summary = "Sun King's Sanctum"
}

-- Act 3's side quests (npc/custom/act3_side.txt)
QuestInfoList[93001] = {
	Title = "The Antivenom",
	Description = {
		"The Jungle Medic on Strangler's Path needs the makings of an antivenom. Bring 12 Sticky Poison from the Mandrake Shriekers and Strangler Vines, 8 Honey from the Leafcat Stalkers and Bramble Bears and 8 Reptile Tongues from the Vine Iguanas."
	},
	Summary = "Strangler's Path"
}
QuestInfoList[93002] = {
	Title = "The Outfitter's Order",
	Description = {
		"The Outfitter in the Deep Jungle makes armor from the Ironhide tribe's gear. Bring 15 Shoulder Protectors, 15 Elastic Bands and 8 Huge Leaves from its Warriors and Hunters."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[93003] = {
	Title = "Cocoons in the Grotto",
	Description = {
		"Eight travelers hang in cocoons in the Spider Grotto, marked on your minimap. Cut each of them free once, then return to the Webwood Ranger (357, 281). Each cocoon is guarded."
	},
	Summary = "Spider Grotto"
}
QuestInfoList[93004] = {
	Title = "The Man-Eater",
	Description = {
		"An old tiger feeds at a hunters' camp deep in the Overgrown Ruins. Lay out 5 Meat at the camp to draw it out, then bring its Tiger Skin to the Big-Game Hunter."
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[93005] = {
	Title = "Wanted: Elites",
	Description = {
		"The Bounty Board in Vinehaven pays for elite monsters. Defeat 5 elites anywhere in Act 3, then return to the Bounty Board. It posts a new bounty every day."
	},
	Summary = "Act 3"
}
QuestInfoList[93006] = {
	Title = "Hold the Beacon",
	Description = {
		"Light the wreckers' beacon on the Wreckers' Coast and hold it through three waves of monsters and the Tide Caller, then claim your reward at the beacon."
	},
	Summary = "Wreckers' Coast"
}
QuestInfoList[93007] = {
	Title = "Salvage the Wrecks",
	Description = {
		"The Wreck Diver wants the nameboards of four wrecks: two on the Wreckers' Coast, one in Smugglers' Cove and one on the Drowned Isle."
	},
	Summary = "Wreckers' Coast"
}
QuestInfoList[93008] = {
	Title = "The Drowned Hymns",
	Description = {
		"The Pilgrim on the Drowned Isle wants the temple's reliquary kept safe. Read the hymn stones on the isle and on both floors of the Drowned Temple, then speak their words in order at the reliquary below the Tyrant's throne."
	},
	Summary = "Drowned Temple"
}
QuestInfoList[93009] = {
	Title = "Venom in the Water",
	Description = {
		"The sea changed the Rotmire Mangrove's poisons, and Vinehaven's antidotes stopped working. Bring Mirewarden Talia 15 Bog Venom and 5 Tidestones from the monsters of the Rotmire Mangrove. She waits by the mangrove's waypoint."
	},
	Summary = "Rotmire Mangrove"
}
QuestInfoList[93010] = {
	Title = "The Drowning Song",
	Description = {
		"The Stormtide Coast's sirens are singing Vinehaven's boats onto the rocks. At low tide, while the sirens are under the sand, knock over the three flat rocks they sing from. Then return to Tidewatcher Aldous by the coast's waypoint."
	},
	Summary = "Stormtide Coast"
}

QuestInfoList[93011] = {
	Title = "The Sanctum Bells",
	Description = {
		"A shrine under the Rotmire Mangrove was shut with three bronze bells, and the tide scattered them: one in the mangrove and two on the Stormtide Coast. Find all three, then return to Tidewatcher Aldous by the coast's waypoint."
	},
	Summary = "Tidefall"
}

-- The Last Ferry (npc/custom/tidefall.txt)
QuestInfoList[93012] = {
	Title = "The Last Ferry",
	Description = {
		"Hesper wants to run the Saltmere ferry again: eleven people are waiting for her on the far side. She needs planks from the Rotmire Mangrove (Sound Wood), her sail from the Stormtide Coast (Ahead of the Tide) and her pilot from the Coral Sanctum (The Blind Pilot), in any order. Return to her at the south end of the mangrove's north bank once she has all three."
	},
	Summary = "Tidefall"
}
QuestInfoList[93013] = {
	Title = "The Last Ferry: Sound Wood",
	Description = {
		"There is good wood behind the rot in the Rotmire Mangrove's ring trees. Find a ring whose tree has turned red, defeat the monsters around it, then click the tree to cut the rot out. A hit interrupts you. Take one plank from each of three different trees to Hesper, at the south end of the north bank."
	},
	Summary = "Rotmire Mangrove"
}
QuestInfoList[93014] = {
	Title = "The Last Ferry: Ahead of the Tide",
	Description = {
		"The ferry's sail is in the wreck at (320, 250), in the east of the Stormtide Coast. Take it out at low tide and walk it to Tidewatcher Aldous (72, 359), by the coast's waypoint, before the tide turns. If you warp, use a Fly Wing or die on the way, it goes back to the wreck."
	},
	Summary = "Stormtide Coast"
}
QuestInfoList[93015] = {
	Title = "The Last Ferry: The Blind Pilot",
	Description = {
		"Hesper's pilot, Blind Tobiah (60, 39), is lost in the Coral Sanctum, near its front steps. The Sunken Stair in the middle of the Rotmire Mangrove leads there, once you have finished The Sanctum Bells for Aldous. Ring the four bells in the right order, so that he hears the way out, then talk to him. Each right one still counts after a wrong one. The bells are Slumber (80, 150), Calling (130, 104), Clear (206, 140) and Quick (180, 238). Their order changes: the Tide Oracles around them sometimes hum part of it when they die, and clicking any bell shows what you have heard."
	},
	Summary = "The Coral Sanctum"
}

-- Strangler's Path (npc/custom/strangler.txt)
QuestInfoList[93016] = {
	Title = "Lights in the Green: The Beacons",
	Description = {
		"Light the eight beacon stones on Strangler's Path. They're marked on your minimap until they burn. Each takes 5 seconds to light, and if anything hits you before then, you have to start over. If thorns have closed the path, cut them down or go around. Then return to Cartographer Liesel (177, 134)."
	},
	Summary = "Strangler's Path"
}
QuestInfoList[93017] = {
	Title = "Lights in the Green: Where the Lights Point",
	Description = {
		"Every beacon throws its beam one way, and all eight beams cross at one place. Find it, read what's there, and defeat Briarhide in the Bear Dens. Then return to Cartographer Liesel (177, 134).",
		"- The beacon at (192, 344) points southeast.",
		"- The one at (356, 317) points west-southwest.",
		"- The one at (334, 254) points west-northwest.",
		"- The one at (265, 255) points north.",
		"- The one at (315, 196) points north-northwest.",
		"- The one at (296, 91) points north.",
		"- The one at (49, 168) points east-northeast.",
		"- The one at (85, 73) points northeast."
	},
	Summary = "Strangler's Path"
}
QuestInfoList[93018] = {
	Title = "Lights in the Green: The Hunter's Quarry",
	Description = {
		"Defeat the Green Shadow, then return to Cartographer Liesel (177, 134). It comes back 25 to 35 minutes after it falls. What the hunter wrote about it:",
		"- \"It walks where the prints end.\"",
		"- \"When the small cats yowl at nothing, I'm close.\"",
		"- \"When I hurt it, it runs, and it wants me to follow.\""
	},
	Summary = "Strangler's Path"
}
QuestInfoList[93019] = {
	Title = "Root and Scream",
	Description = {
		"Pull five young mandrakes out of the glade in the south of Strangler's Path for Herbalist Ofa (178, 100). They're marked on your minimap. Each takes 4 seconds, and it only works while no Mandrake Shrieker is awake within 6 cells."
	},
	Summary = "Strangler's Path"
}
QuestInfoList[93020] = {
	Title = "The Hunter's Last Hunt",
	Description = {
		"Five pages have been torn out of the hunter's journal, and he left them where he stopped. The first is marked on your minimap. Each page says where the next one is, and the last one you've found stays in this log. Take all five back to the journal."
	},
	Summary = "Strangler's Path"
}
QuestInfoList[93021] = {
	Title = "Clear the Way",
	Description = {
		"Cut down 10 walls of thorns on Strangler's Path for Porter Ambrose (182, 30). Hit any thorn five times and its whole wall falls, or cut it with a Vine Machete. The game tells you your count as it changes. Then return to him."
	},
	Summary = "Strangler's Path"
}

-- The Briarwood (npc/custom/briarwood.txt)
QuestInfoList[93022] = {
	Title = "A Way Through",
	Description = {
		"Ranger Pell walked the Briarwood before Linnet did, tied a green ribbon at every turn, and never came back. The first ribbon is east of the south gate and marked on your minimap. Each one says where the next is, and what the last one said stays in this log. The fifth says who took the sixth. Take that one back to Ranger Linnet (178, 34)."
	},
	Summary = "The Briarwood"
}
QuestInfoList[93023] = {
	Title = "Quills for the Quiver",
	Description = {
		"Collect 12 quills from the four Quillback Nests in the Briarwood for Ranger Linnet (178, 34), three from each. They're marked on your minimap. Each quill takes 2 seconds, and it only works while no Quillback is within 5 cells of the nest."
	},
	Summary = "The Briarwood"
}

-- The Rootdeep (npc/custom/rootdeep.txt)
QuestInfoList[93024] = {
	Title = "The Heart of the Rot: Five Lamps",
	Description = {
		"Five miners on the night shift went down and never came up. Even their lanterns are gone. The Blindroot Moles in the Warrens, in the southwest of the Rootdeep F1, take anything that shines. Get the 5 crew lanterns back from them and bring them to Foreman Hadley (35, 60)."
	},
	Summary = "The Rootdeep F1"
}
QuestInfoList[93025] = {
	Title = "The Heart of the Rot: What They Ran From",
	Description = {
		"The night the crew vanished, something old came up out of the deep. Defeat the Elder Rootworm in the Worm Gallery of the Rootdeep F1, then return to Foreman Hadley (35, 60). At half its HP it leaves through the holes, and your minimap shows where it comes up."
	},
	Summary = "The Rootdeep F1"
}
QuestInfoList[93026] = {
	Title = "The Heart of the Rot: Between Beats",
	Description = {
		"Something in the middle of the Rootdeep F2 beats like a heart. Let two beats in a row go by without them touching you: stand where a Bloodroot has just burned out. Then reach the way into the heart's chamber before a beat catches you, and tell Foreman Hadley (60, 51)."
	},
	Summary = "The Rootdeep F2"
}
QuestInfoList[93027] = {
	Title = "The Heart of the Rot: The Roll",
	Description = {
		"The night shift: Dunstan, Marl, Oswin, Tibb and Corwyn. The Lost Diggers of the Rootdeep F2 wear worn tags with half the letters gone. Show Foreman Hadley (60, 51) the tags of his five. If one of them isn't among the Diggers, look in the bundle the Grave Collector drops at half its HP.",
		"Then defeat the Rotheart."
	},
	Summary = "The Rootdeep F2"
}
QuestInfoList[93028] = {
	Title = "Mapping the Dark",
	Description = {
		"Clerk Bettany can't draw a mine that keeps moving. When a Rootborer dies, its hole sometimes stays open. Climb into one while another is open and you come out of that one. Make 6 trips of at least 30 cells, then return to Clerk Bettany (200, 33) on the Rootdeep F1."
	},
	Summary = "The Rootdeep F1"
}
QuestInfoList[93029] = {
	Title = "Smoke Them Out",
	Description = {
		"Stop up the six Mole Burrows in the Warrens for Foreman Hadley (35, 60). They're marked on your minimap. Each takes 4 seconds, and you can only do it while no Mole is within 4 cells. After each one, three Moles come up at the next."
	},
	Summary = "The Rootdeep F1"
}
QuestInfoList[93030] = {
	Title = "Burn It Out",
	Description = {
		"Shaman Ama Kweli (25, 85) on the Rootdeep F2 wants to burn the heart back. Bring 15 Rotsilk, and cut 4 of the veins the Rotheart puts out below 60% of its HP. It can take more than one fight."
	},
	Summary = "The Rootdeep F2"
}

-- The Deep Jungle (npc/custom/deep_jungle.txt)
QuestInfoList[93031] = {
	Title = "The Peacemaker: Two Grievances",
	Description = {
		"Envoy Josse (194, 130) wants to know what the two sides of the Deep Jungle are really angry about. Nulla and Gaffer Gorl each only talk to you while you're at peace with their side. To earn that, kill 20 of the other side.",
		"- Nulla (62, 150), at the south edge of the Ironhide village: kill Vine Orcs first.",
		"- Gaffer Gorl (330, 100), at the south edge of the logging camp: kill the tribe's Warriors, Hunters or War Totems first.",
		"Hear them both, in any order, then return to Envoy Josse. What they say goes into your quest log."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[93032] = {
	Title = "The Peacemaker: A Gesture",
	Description = {
		"Do one kind thing for each side of the Deep Jungle:",
		"- Untie the logger in the Ironhide village (50, 250).",
		"- Dig 3 saplings out of the Sacred Stumps in the logging camp and take them to Nulla (62, 150).",
		"Then return to Envoy Josse (194, 130). It's all marked on your minimap."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[93033] = {
	Title = "The Peacemaker: Terms",
	Description = {
		"Get Envoy Josse (194, 130) his signatures. Warboss Grukk (349, 190) signs for whoever beats him. Chief Ironhide (45, 215) won't sign at all, so beat him too, then open the Unmarked Crate behind his hut (40, 224). Return to Envoy Josse."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[93034] = {
	Title = "Totem Breaker",
	Description = {
		"Break 8 War Totems in the Ironhide village for Gaffer Gorl (330, 100), then return to him. Breaking one ends a truce with the tribe."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[93035] = {
	Title = "The Sacred Grove",
	Description = {
		"Plant a sapling in each of the 5 Sacred Stumps in the logging camp for Nulla (62, 150). They're marked on your minimap. Two Vine Orcs come for each one: keep them more than 2 cells away from it for 30 seconds."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[93036] = {
	Title = "The Lost Logger",
	Description = {
		"Walk Tam the Logger home, from the Ironhide village (50, 250) over the glade to the logging camp (330, 100). He stops when you're more than 10 cells away. The tribe comes after him unless you're at peace with it. Then see Gaffer Gorl."
	},
	Summary = "Deep Jungle"
}

-- The Sinkmire (npc/custom/sinkmire.txt)
QuestInfoList[93037] = {
	Title = "Six Good Frogs",
	Description = {
		"Catch six frogs for Benno (35, 268). They sit around the big pools and are marked on your minimap. One hops away from you when you come within 4 cells, but never into the water. After three hops, or with nowhere to go, it sits down and you can pick it up."
	},
	Summary = "The Sinkmire"
}
QuestInfoList[93038] = {
	Title = "What the Mud Took",
	Description = {
		"Four things of Benno's are in the mud. Stand still in the right patch until it holds you, and you come up with what's there. Bring all four back to Benno (35, 268). He told you where he lost them:",
		"- The pipe: \"I'd sat down to smoke it on the island with the stone ring, right up in its northeast corner.\"",
		"- The hat: \"Blew off the island in the south, the one with the footbridge, and came down in the water just east of it.\"",
		"- The boot: \"On dry land, would you believe it. Southwest corner, on the trail, a little way east of the old way out.\"",
		"- The net: \"Went off the east side of the biggest island, halfway to the far shore.\""
	},
	Summary = "The Sinkmire"
}

-- The Webwood (npc/custom/webwood.txt)
QuestInfoList[93039] = {
	Title = "Cut Loose: The Cocoons",
	Description = {
		"Open the six cocoons in the grove west of Squire Dalla (202, 290). They are marked on your minimap. Then return to her."
	},
	Summary = "Webwood"
}
QuestInfoList[93040] = {
	Title = "Cut Loose: The Trail",
	Description = {
		"Follow Sir Aldric's gear. The first piece is marked on your minimap. Each has a page in it that says where he went next, and your quest log keeps the last one you read."
	},
	Summary = "Webwood"
}
QuestInfoList[93041] = {
	Title = "Cut Loose: The Knight",
	Description = {
		"Free Sir Aldric in the hollow at the south end of the great glade (320, 120). Cut the three Anchor Webs around him first. Then return to Squire Dalla (202, 290)."
	},
	Summary = "Webwood"
}
QuestInfoList[93042] = {
	Title = "Burn It All",
	Description = {
		"Burn 15 webs with your Pitch Torch or with Fire attacks, then return to Squire Dalla (202, 290). A burned web is back after 3 minutes."
	},
	Summary = "Webwood"
}
QuestInfoList[93043] = {
	Title = "Gnat Bites",
	Description = {
		"Stand within 6 cells of a Blood Gnat for 40 seconds in all, around the pond south of Herbalist Mott (110, 113), then return to him. Every 5 seconds more of them notice you."
	},
	Summary = "Webwood"
}
QuestInfoList[93044] = {
	Title = "The Silk Trade",
	Description = {
		"Bring 20 Venom Silk to Corso (345, 282). The Webwood Weavers drop it. What's in your storage counts."
	},
	Summary = "Webwood"
}

-- The Spider Grotto (npc/custom/grotto.txt)
QuestInfoList[93045] = {
	Title = "Into the Nest: The Living Larder",
	Description = {
		"Cut four captives in the Spider Grotto free, and keep each of them alive for their minute beside you. The cocoons with somebody in them are marked on your minimap. Then return to Squire Dalla (252, 247)."
	},
	Summary = "Spider Grotto"
}
QuestInfoList[93046] = {
	Title = "Into the Nest: Why the Spiders Rose",
	Description = {
		"Find the diggers' three tools in the eastern tunnels, and defeat Venomhide. All of it is marked on your minimap. Then return to Squire Dalla (252, 247)."
	},
	Summary = "Spider Grotto"
}
QuestInfoList[93047] = {
	Title = "Into the Nest: The Grandweaver",
	Description = {
		"Defeat the Grandweaver in her cavern (242, 236). Then return to Squire Dalla (252, 247)."
	},
	Summary = "Spider Grotto"
}
QuestInfoList[93048] = {
	Title = "A Better Antivenom",
	Description = {
		"Bring 15 Black Eggshells and 15 Grotto Mandibles to Eskil (70, 37). The Brood Crawlers and the Grotto Centipedes drop them. What's in your storage counts."
	},
	Summary = "Spider Grotto"
}
QuestInfoList[93049] = {
	Title = "Leave the Eggs",
	Description = {
		"Walk through the Brood Chamber from mark to mark, from (210, 246) to (114, 264), without an egg sac breaking within 4 cells of you. Your minimap shows the next mark. If a sac breaks, or if you teleport, go back to the last mark you reached and walk on from there. Then return to Squire Dalla (252, 247)."
	},
	Summary = "Spider Grotto"
}

-- The Overgrown Ruins (npc/custom/ruins.txt)
QuestInfoList[93050] = {
	Title = "Wolves Among Raiders: A Raider's Colors",
	Description = {
		"Bring 8 Raider Armbands to Corin (114, 60), who has left the raiders and can sew you their colors. Ruin Raiders drop them. What's in your storage counts."
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[93051] = {
	Title = "Wolves Among Raiders: Inside the Dig",
	Description = {
		"Wear the Raider's Colors in the raiders' camp in the northwest. Bring the three crates to the cook, the clerk and the digger, and stand by each of three tents for 10 seconds to listen. All six are marked on your minimap. Then return to Sister Ione (269, 192).",
		"The colors last 10 minutes, and hitting a raider ends them. Corin (114, 60) has more."
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[93052] = {
	Title = "Wolves Among Raiders: The Water",
	Description = {
		"Flood the raiders' tunnel under the North Basin the way the gatekeepers' verse says:",
		"- \"Give the south its fill, then let the south give it back.\"",
		"Each of the four sluice gates empties its own canal into the next one: north into the temple's, the temple's into the east, the east into the south, and the south into the north. It takes two gates, the second while the south is still flooded. If the south is flooded already, you only need the second. They're on your minimap. Then return to Sister Ione (269, 192)."
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[93053] = {
	Title = "Wolves Among Raiders: What They Woke",
	Description = {
		"Defeat Raider Captain Sella in the raiders' camp (110, 360) and the Mossbound Idol on the temple steps (235, 215), in either order. Then return to Sister Ione (269, 192)."
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[93054] = {
	Title = "Drain the Old City",
	Description = {
		"Find a stone tablet in each of the city's four canals. Each lies in one of six piles of salvage on the bed, and you can only search them while the canal is empty: turn its sluice gate. A tablet is always in the same pile for you. Then return to Sister Ione (269, 192)."
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[93055] = {
	Title = "The Dryad's Grove",
	Description = {
		"Defeat 20 Ruin Raiders within 30 cells of Willa's pond (300, 310). Raiders you kill in the Raider's Colors don't count. Then return to Willa."
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[93056] = {
	Title = "Statues That Breathe",
	Description = {
		"Ten old statues are marked on your minimap, and five of them are only asleep. Stand near one and watch: a sleeping one breathes out a little dust every 10 seconds. Wake the five. Then return to Sister Ione (269, 192)."
	},
	Summary = "Overgrown Ruins"
}

-- The Sunken Archive (npc/custom/archive.txt)
QuestInfoList[93057] = {
	Title = "Lost Psalms",
	Description = {
		"Nine hymnals are marked on your minimap in the Sunken Archive, and six of them hold a psalm of Sister Maren's order. Read each one, and take only hers:",
		"- \"A true psalm names the sea before the shore. It has seven lines or fewer. And it never names a king.\"",
		"Then return to Thessaly (150, 40)."
	},
	Summary = "The Sunken Archive"
}

-- The Wreckers' Coast (npc/custom/wreckers_coast.txt)
QuestInfoList[93058] = {
	Title = "The Wrong Light",
	Description = {
		"Put out two of the four false beacons on the Wreckers' Coast, marked on your minimap (in purple once they're dark), and look at what's left in the ashes. Putting one out takes 4 seconds, and a hit stops you. A Wet Blanket does it at once. A beacon that's already dark counts too.",
		"Then return to Harbormaster Oyelaran (200, 185)."
	},
	Summary = "Wreckers' Coast"
}
QuestInfoList[93059] = {
	Title = "The Lampwing",
	Description = {
		"Bring down the Lampwing, a bird with a burning branch that lights the false beacons again. It sits over one of the four, marked in red on your minimap on the Wreckers' Coast. If it isn't there, put out all four, and it will come.",
		"Then return to Harbormaster Oyelaran (200, 185)."
	},
	Summary = "Wreckers' Coast"
}
QuestInfoList[93060] = {
	Title = "Where the Cargo Goes",
	Description = {
		"Search three wrecks on the Wreckers' Coast for what's left of their crates: (99, 244), (101, 49) and (330, 302). They're marked on your minimap. Each holds a piece of the same mark, and once you have all three, your quest log lists them in an entry of their own.",
		"Then take the mark to Harbormaster Oyelaran (200, 185)."
	},
	Summary = "Wreckers' Coast"
}
QuestInfoList[93061] = {
	Title = "What the Tide Leaves",
	Description = {
		"Bring 25 Brine Crystals to Shell-picker Nan (222, 108) on the Wreckers' Coast. The Rockpool Stars and Barnacle Crawlers in the pools around her drop them. Crystals in your Kafra storage and lockers count."
	},
	Summary = "Wreckers' Coast"
}
QuestInfoList[93062] = {
	Title = "Four in the Dark",
	Description = {
		"Put out all four false beacons on the Wreckers' Coast, in any order. Each time, three Wrecker Cutthroats come to light it again. A beacon you've put out still counts when it burns again. If one is already dark when you get there, light it and put it out again. If the Lampwing is sitting over one, kill it first.",
		"Then return to Harbormaster Oyelaran (200, 185)."
	},
	Summary = "Wreckers' Coast"
}

-- Smugglers' Cove (npc/custom/cove.txt)
QuestInfoList[93063] = {
	Title = "The Buyer",
	Description = {
		"Find out who orders the cargo of the lost ships, in Smugglers' Cove. Each step is marked in red on your minimap there:",
		"- Ask Jory (44, 250) about the mark. The way in from the coast's east side comes out next to him.",
		"- Take the ledger from Quartermaster Rusk, in the Stacks (175, 70).",
		"- Take the letter from whoever the ledger names, around (80, 70).",
		"Then return to Harbormaster Oyelaran (200, 185) on the Wreckers' Coast."
	},
	Summary = "Smugglers' Cove"
}
QuestInfoList[93064] = {
	Title = "Turncoat",
	Description = {
		"Cut Brannock's chain in the Stacks (175, 84), and walk him to the way out in the east, marked in green on your minimap (279, 61). He stays close behind you, and waits when you're more than 10 cells away.",
		"A blast within 3 cells of him scares him, and after the third he goes back to his chain. If you die or leave the Cove, or it takes longer than 8 minutes, he goes back as well, and you can try again right away.",
		"Then talk to him by the way out."
	},
	Summary = "Smugglers' Cove"
}
QuestInfoList[93065] = {
	Title = "Powder Monkey",
	Description = {
		"Blow up 15 Cargo Brutes in Smugglers' Cove: a keg you've lit, one that it lights in turn, or one of Brannock's Fused Kegs has to finish them off. The Brutes are in the Stacks, in the southeast. There are four powder racks, marked in brown on your minimap. The count shows on your screen.",
		"Then return to Brannock (276, 64)."
	},
	Summary = "Smugglers' Cove"
}

-- The Shipgraveyard (npc/custom/shipgraveyard.txt)
QuestInfoList[93066] = {
	Title = "What She Carried",
	Description = {
		"Bring Skipper Nance the sealed trunk from each of the five loose wrecks, one at a time. The wrecks that still have theirs are marked in yellow on your minimap.",
		"A trunk only comes loose while its ship goes down, after 12 kills aboard. You've got 20 seconds to pick it up and get back over the plank. If you go down with it, it's back the next time the ship sinks.",
		"Nance is at the landing, where you come in (156, 38)."
	},
	Summary = "The Shipgraveyard"
}

-- The Drowned Isle (npc/custom/drowned_isle.txt)
QuestInfoList[93067] = {
	Title = "The Road Home",
	Description = {
		"Find the three things Teodor's family left on the road. What he remembers about each of them is in your quest log, under The Road Home: What Teodor Said.",
		"The Drowned Pilgrims stop near them and stare. Look where they look.",
		"Teodor is at the edge of the chapel ruins on the Drowned Isle (105, 165)."
	},
	Summary = "Drowned Isle"
}

-- The Drowned Temple (npc/custom/drowned_temple.txt)
QuestInfoList[93068] = {
	Title = "Ring Them Again",
	Description = {
		"Ring the four bells on the first floor of the Drowned Temple in Old Marit's order:",
		"- The Nave's east bell, the west bell, the Ossuary's, and the Loft's.",
		"They're on your minimap, and the next one is green. Each brings more Drowned Choristers than the last. Then return to Old Marit (125, 160)."
	},
	Summary = "Drowned Temple"
}
QuestInfoList[93069] = {
	Title = "Still Waters",
	Description = {
		"Keep all six fonts on the second floor of the Drowned Temple clean at the same time for a minute. Holy Salt cleans one for 3 minutes: click the font, and don't get hit while you pour. They're on your minimap: red is foul, green is clean.",
		"Sister Maren (138, 175) makes Holy Salt out of Blessed Salt, two for one. Return to her when it's done."
	},
	Summary = "Drowned Temple"
}

-- The Tyrant's Throne (npc/custom/tyrants_throne.txt)
QuestInfoList[93070] = {
	Title = "Above the Tide",
	Description = {
		"Defeat the Drowned Tyrant (99, 93) without spending more than 10 seconds of any high tide in the water. The first comes when he's down to 70% of his HP, and each lasts 30 seconds. Three stones by the throne stay dry, each for 10 seconds once you stand on it. They're on your minimap while they're up.",
		"Then return to Sister Maren (100, 182)."
	},
	Summary = "Tyrant's Throne"
}

-- The Drowned God (npc/custom/drowned_isle.txt, drowned_temple.txt and tyrants_throne.txt)
QuestInfoList[93071] = {
	Title = "The Drowned God: The Landing",
	Description = {
		"Take one of the Drowned Isle's four cannons, and defeat 10 monsters with it. Defeat the two Gunners beside it, then use the powder next to the cannon and pick where it fires for the next minute. The cannons are on your minimap.",
		"Defeat the Hymnbreaker at the gate in the north (155, 225).",
		"Then return to Sister Maren (152, 66)."
	},
	Summary = "Drowned Isle"
}
QuestInfoList[93072] = {
	Title = "The Drowned God: The Choir",
	Description = {
		"Break the dirge on the Drowned Temple's first floor three times. Two of its three Lead Singers have to fall within a minute, and you have to be near one. They're red on your minimap, and the choir stand (134, 240) starts the dirge at once. The Belfry Gremlin's own dirge counts too when it falls.",
		"Defeat the Belfry Gremlin.",
		"Then find Sister Maren on the second floor (138, 175)."
	},
	Summary = "Drowned Temple F1"
}
QuestInfoList[93073] = {
	Title = "The Drowned God: The Rite",
	Description = {
		"Clean a font on the Drowned Temple's second floor six times. It takes one Holy Salt each time, and Sister Maren has given you six. The same font counts again once it's foul.",
		"Defeat the Font Devourer.",
		"Then return to Sister Maren (138, 175)."
	},
	Summary = "Drowned Temple F2"
}
QuestInfoList[93074] = {
	Title = "The Drowned God: An Empty Camp",
	Description = {
		"Somebody camped in the west of the Tyrant's Throne (30, 160). Look at the fire, the strongbox and the letter. The camp is on your minimap.",
		"Then return to Sister Maren at the entrance (100, 182)."
	},
	Summary = "Tyrant's Throne"
}
QuestInfoList[93075] = {
	Title = "The Drowned God: The Drowned Tyrant",
	Description = {
		"Defeat the Drowned Tyrant (99, 93). If he's gone, 20 Barnacled Plates at his gravestone bring him back at once.",
		"Then return to Sister Maren (100, 182)."
	},
	Summary = "Tyrant's Throne"
}

-- Act 4's side quests (npc/custom/act4_side.txt)
QuestInfoList[94001] = {
	Title = "The Hanged of the Heath",
	Description = {
		"The Gravedigger on Gallows Heath wants to bury the hanged. Bring 20 Decomposed Ropes from the Gallows Trees, 12 Old Manteaus from the Moor Butchers and 8 Hung Dolls. The Butchers are on Cauldron Moor, off the heath's northwest corner."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94002] = {
	Title = "The Dullahan's Plate",
	Description = {
		"The Bonesmith in the Weeping Fields reforges the Headless Knights' plate. Bring 15 Helms of Dullahan and 15 Armor Pieces of Dullahan from the knights in the Barrows, in the west of Gallows Heath, and 10 Tangled Chains from the Veiled Mourners."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94003] = {
	Title = "Still the Dead",
	Description = {
		"The Shore Warden wants the dead on the Nameless Shore put back in the sand. Defeat 18 Brinewalkers, the ones who walk up out of the surf, and 16 Shore Ghouls, the ones who crawl under the sheets, then return to the Shore Warden."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94004] = {
	Title = "The Lost Soul",
	Description = {
		"The Grieving Grandmother's grandson is chained behind one of the faint lights on the Damned City's second floor. Follow his crying to the right light, defeat his Soul Jailer and return to her."
	},
	Summary = "Damned City F2"
}
QuestInfoList[94005] = {
	Title = "Wanted: Elites",
	Description = {
		"The Bounty Board in Lanternhold pays for elite monsters. Defeat 5 elites anywhere in Act 4, then return to the Bounty Board. It posts a new bounty every day."
	},
	Summary = "Act 4"
}
QuestInfoList[94006] = {
	Title = "Ring the Drowned Bell",
	Description = {
		"Ring the bell half sunk in the sand of the Nameless Shore and hold it through three waves of monsters and the Bellringer, then claim your reward at the bell."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94007] = {
	Title = "The Lantern Road",
	Description = {
		"The Lamplighter in Lanternhold wants the road lanterns relit. Set a Burning Heart in each of the four: on Gallows Heath, in the Weeping Fields, on the Nameless Shore and on the Ashen Cathedral's first floor."
	},
	Summary = "Lanternhold"
}
QuestInfoList[94008] = {
	Title = "The Pale King's Name",
	Description = {
		"The Chronicler wants the Pale King's forgotten name. Read the epitaph on each floor of the Damned City, then speak the whole name at the nameless tomb in the Pale Throne."
	},
	Summary = "Damned City"
}

-- The Last List and Soulfall's side quests (npc/custom/pale_crypt.txt)
QuestInfoList[94009] = {
	Title = "The Last List: Torn Strips",
	Description = {
		"Nib, the Valkyrie Queen's clerk, never got to read out her last list of the dead. She still has the top half. The wind took the rest across the Wakeful Heath in five strips. The first went north of Nib, near the way in. Each strip says in the margin which way the wind took the next, and you can read a strip again where you found it. The last one points to a woman by the far wall, who picked up the corner. Talk to her once you've found all five."
	},
	Summary = "Wakeful Heath"
}
QuestInfoList[94010] = {
	Title = "The Last List: Forty Souls",
	Description = {
		"Sergeant Crane, in the north of the Burdened Fields, doesn't believe his company was sent up until he can count them. Carry 40 souls at once and talk to him. The Toll-Taker comes for anyone who carries that many."
	},
	Summary = "Burdened Fields"
}
QuestInfoList[94011] = {
	Title = "The Last List: Slow March",
	Description = {
		"Old Sorrel, the drummer on the Listening Shore, wants to hear the slow march. Defeat six monsters there in slow time, each 4 to 12 seconds after the last. A quicker one doesn't count, a slower one starts the count again, and your party's kills count too. Then talk to Old Sorrel."
	},
	Summary = "Listening Shore"
}
QuestInfoList[94012] = {
	Title = "The Last List: A Name in Hock",
	Description = {
		"Oona Oake sold her name to the Black Broker, and can't be read out without it. She's by the way into the Pale Crypt, under the abbey on the Listening Shore. Get it back for her in one of three ways: pay 150 Ferry Pennies, defeat 40 monsters on the first floor while you hold three of the Broker's bargains, or beat the Broker or take his chest. Then talk to Oona."
	},
	Summary = "Pale Crypt F1"
}
QuestInfoList[94013] = {
	Title = "The Last List: The One Who Chose",
	Description = {
		"The last name on the list is Ysmay, the Queen's other clerk, who wrote herself in as the one who chooses. On the Pale Crypt's second floor, each Pardoned you kill goes into one pan of the scales, and each Condemned into the other. Get at least 40 into each pan, within 10 of each other. The count shows over your head, and the scales keep it for 10 minutes after everyone leaves. Defeat the False Chooser when she comes down to the dais in the middle. Then tell Nib, by the stairs, what to do with the list."
	},
	Summary = "Pale Crypt F2"
}
QuestInfoList[94014] = {
	Title = "Six Fires",
	Description = {
		"Bettony, in the northwest of the Wakeful Heath, wants the six pyres lit from the one flame. Light a torch at her fire and click all six pyres. The torch burns for 3 minutes. If it goes out, light it again at her fire or at any pyre you've lit. Those stay lit. Then return to her."
	},
	Summary = "Wakeful Heath"
}
QuestInfoList[94015] = {
	Title = "Roll Call",
	Description = {
		"Quartermaster Dunn on the Listening Shore has forgotten the order five of the crew went into the water: Abel, Corrin, Fisk, Maud and Tull. Read the four scratched stones along the shore, work out the order and call the roll with him. Once you've read them all, your quest log keeps what they say."
	},
	Summary = "Listening Shore"
}
QuestInfoList[94016] = {
	Title = "Paid in Full",
	Description = {
		"The Auditor on the Pale Crypt's first floor buys up the Black Broker's debts. Bring 40 Burnt Promises from the Burning Debts and Grinning Lackeys, and 12 Wax Thumbprints from the Candle Readers, Crypt Bailiffs and Headless Ushers. What's in your storage counts too."
	},
	Summary = "Pale Crypt F1"
}

-- Gallows Heath (npc/custom/gallows_heath.txt)
QuestInfoList[94017] = {
	Title = "The Headsman's Due: Fresh Digging",
	Description = {
		"Search the five fresh graves on Gallows Heath, which your minimap marks, then return to Sexton Mabry (128, 246). Somebody may still be digging in them."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94018] = {
	Title = "The Headsman's Due: Follow the Sack",
	Description = {
		"A robber carries a sack south from the old graves on Gallows Heath (116, 210). Follow him, 4 to 10 cells behind, and stay well back when he stops to listen. If you lose him, he comes by again where your minimap shows it."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94019] = {
	Title = "The Headsman's Due: The Paid Diggers",
	Description = {
		"Read what the robbers left by their fire on Gallows Heath (140, 70). Then knock on the Great Barrow (98, 138), beat the Barrow King and return to Sexton Mabry (128, 246)."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94020] = {
	Title = "The Headsman's Due: The First Run",
	Description = {
		"Take the Rider's head from the Great Barrow on Gallows Heath (98, 138) and carry it to the coffin on Execution Hill (312, 138). The Headless Rider can't be hurt on the way. If he catches you, go back and take the head again. If the barrow has closed, knock and beat the Barrow King again."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94021] = {
	Title = "The Headsman's Due: The Axe",
	Description = {
		"Defeat the Headless Rider on Execution Hill, then return to Sexton Mabry (128, 246) on Gallows Heath. If the Rider has gone, knock on the coffin's lid (312, 138)."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94022] = {
	Title = "Cut Him Down",
	Description = {
		"Widow Hatchell's husband hangs on one of the six gibbets along the Hanging Road on Gallows Heath, with a red ribbon around his wrist. Find him and cut him down, which takes 6 seconds of standing still. Then return to Widow Hatchell (334, 262)."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94023] = {
	Title = "Honest Digging",
	Description = {
		"Get back five grave goods from the Grave Robbers on Gallows Heath, and bury each at the mound it belongs to. Each mound has a stone with a line about who lies there. Then return to Lark (118, 198)."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[94024] = {
	Title = "Lanterns Home",
	Description = {
		"Drive three Lantern Lads into the chapel ruin on Gallows Heath (104, 268), whose door is on its south side. They run straight away from you. Then return to Sexton Mabry (128, 246)."
	},
	Summary = "Gallows Heath"
}

-- Cauldron Moor (npc/custom/cauldron_moor.txt)
QuestInfoList[94025] = {
	Title = "Bay, Sage and Somebody's Thumb",
	Description = {
		"The Moor Butchers on Cauldron Moor, off Gallows Heath's northwest corner, have taken Yarrow's herbs. Get 10 bunches back from them, then return to Yarrow (283, 293)."
	},
	Summary = "Cauldron Moor"
}
QuestInfoList[94026] = {
	Title = "Too Many Cooks",
	Description = {
		"Tip over all three cauldrons on Cauldron Moor within 2 minutes: the red one (166, 151), the violet one (147, 184) and the green one (185, 184). Each takes 3 seconds, and it doesn't matter whether it's boiling. A tipped one is full again after a minute. Then return to Yarrow (283, 293)."
	},
	Summary = "Cauldron Moor"
}

-- The Weeping Fields (npc/custom/weeping_fields.txt)
QuestInfoList[94027] = {
	Title = "The Unburied: Listen",
	Description = {
		"On the Weeping Fields, carry 3 Sorrow or more and speak to three Kneeling Mourners: by the Grave Field's gate (163, 267), by the bridge (132, 158) and on the east side (268, 236). Stay within 6 cells of a Veiled Mourner when she lifts her veil, and you get one more. Sorrow lasts a minute after the last. Then return to Keeper Isaura (209, 277)."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94028] = {
	Title = "The Unburied: Four Clerks",
	Description = {
		"Find the graves of four clerks in the Grave Field and lay a willow blossom on each. Grief Willows in the west drop the blossoms. Each stone says only what somebody was hanged for, two stones for each charge, and what lies on it tells you which one is meant. Then return to Keeper Isaura (209, 277).",
		"The burial book: Barnaby Penn, for taking the light. Blind since he was four.",
		"Tom Inkley, who ran from the watch. Had one leg.",
		"Linus Rook, for talking. Never said a word in his life.",
		"Edmund Sumner, for signing the King's name. Had no hands."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94029] = {
	Title = "The Unburied: The Black Dog",
	Description = {
		"Something dug up Edmund Sumner and dragged him east. Go into the Black Lane on the east side of the Weeping Fields (312, 181). The Barghest howls three times, and only then can you hurt it. Defeat it, then return to Keeper Isaura (209, 277)."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94030] = {
	Title = "The Unburied: Letting Go",
	Description = {
		"On the Weeping Fields, carry 5 Sorrow and bring down a Weeping Widow in the Grave Field, and the drowned let you over the causeway for good."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94031] = {
	Title = "The Unburied: The Light",
	Description = {
		"Cross the causeway on the Weeping Fields (190, 134) to the island in the pool. Reach for the light (197, 216) and defeat the Will-o'-the-Mire, and search the coat in the reeds (189, 216). Then return to Keeper Isaura (209, 277)."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94032] = {
	Title = "Willow Wood",
	Description = {
		"Corran on the Weeping Fields (128, 238) needs 12 willow branches for his coffins. Bring down Grief Willows within 10 seconds of your first hit. Slower than that, and the wood is all knots. Then return to Corran."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94033] = {
	Title = "The Last Letter",
	Description = {
		"Read Hester's letter to her husband in four places around the pool on the Weeping Fields: (202, 264), (114, 214), (152, 154) and (190, 136), in this order. The ink only shows while you carry 2 Sorrow or more. Then return to Hester (274, 210)."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94034] = {
	Title = "Mourning Clothes",
	Description = {
		"Anywhere between Lanternhold and the Pale Throne, bring down three Gravebound elites that each take at least two other monsters with them: get those close to it, hit them until they stand at their last HP, and then bring down the elite. Then return to Keeper Isaura (209, 277) on the Weeping Fields."
	},
	Summary = "Weeping Fields"
}
QuestInfoList[94035] = {
	Title = "Names for the Nameless: Two Names",
	Description = {
		"Every monster on the Nameless Shore is a Nameless Dead to you, and hard to hurt. Each can carry a piece of its epitaph. Bring Namekeeper Ottilie (166, 178) five pieces from the same kind, and she reads you its name. Do that for two kinds.",
		"Your whole account knows a name from then on."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94036] = {
	Title = "Names for the Nameless: Under the Sheets",
	Description = {
		"Four of the twelve sheets on the Nameless Shore's strand have somebody under them who came with B. and his hatbox. Lift them, look at what lies there, and give each of the four his name. Then return to Namekeeper Ottilie (166, 178).",
		"Ottilie's list: Abel Coker. Dug for B. on the heath, and was the only one who came back up.",
		"Crispin Dole. Brought the coven its contracts, and stirred all three pots to see what would happen.",
		"Hamo Birch. Kept a black dog for B., for as long as he could hold on to it.",
		"Silas Venn. Copied his letters. Always wrote with the wrong hand."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94037] = {
	Title = "Names for the Nameless: The Black Water",
	Description = {
		"The ship's purser lies in the ink cove, in the southwest of the Nameless Shore (90, 106), and he has the key to the strongbox. Defeat Inkmaw, and search what it lets go of (98, 118)."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94038] = {
	Title = "Names for the Nameless: The Manifest",
	Description = {
		"Find the three pieces of the ship's manifest on the Bosun's wreck, in the northwest of the Nameless Shore: (66, 256), (79, 266) and (97, 276). Three Deckhands walk the deck, and put you ashore if you're in front of them. You keep the pieces you have."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94039] = {
	Title = "Names for the Nameless: All Hands Lost",
	Description = {
		"Ring the ship's bell on the wreck (84, 261) and defeat Bosun Crake. Then return to Namekeeper Ottilie (166, 178)."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94040] = {
	Title = "Proper Graves",
	Description = {
		"Three of the sheets on the Nameless Shore have a chalk mark: (216, 262), (263, 128) and (160, 84). Carry whoever is under them to the yard in the west (94, 170), one at a time. The women around the yard are Wailing Wives, and their wail makes you let go. Then return to Gravedigger Orla (108, 166)."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94041] = {
	Title = "The Fisherman's Son",
	Description = {
		"Old Ned's boy stands at the water on the Nameless Shore (158, 276), with a red scarf on. Tell him the kettle's on, and walk him home to Old Ned (234, 152). He sits down while a Shore Ghoul, the kind that crawls under the sheets, is close."
	},
	Summary = "Nameless Shore"
}
QuestInfoList[94042] = {
	Title = "Salt and Silence",
	Description = {
		"Bring down five Gravebound elites for Namekeeper Ottilie, anywhere in Act 4 outside Soulfall. Her salt keeps them down, whatever you hit them with. Then return to her (166, 178) on the Nameless Shore."
	},
	Summary = "Nameless Shore"
}

-- Drowner's Ford (npc/custom/drowners_ford.txt)
QuestInfoList[94043] = {
	Title = "Passage for Two",
	Description = {
		"Imke Teale wants to take her husband's name over to the Nameless Shore, and the ferryman charges 20 Ferry Obols for it. Every monster at Drowner's Ford carries some. Bring 20 to her, by the fire on the Middle Island (160, 157)."
	},
	Summary = "Drowner's Ford"
}
QuestInfoList[94044] = {
	Title = "The Locket",
	Description = {
		"A Mudlark has taken the locket with Imke Teale's husband's name in it. Kill Mudlarks that run away with something, before they reach their burrow: one in five has the locket, and the fifth has it for certain. They run once they've picked something up. If nothing is lying around, drop a Ferry Obol. Then return to Imke Teale (160, 157)."
	},
	Summary = "Drowner's Ford"
}

-- The Ashen Cathedral (npc/custom/ashen_cathedral.txt)
QuestInfoList[94045] = {
	Title = "The Burning Faith: Sanctuary",
	Description = {
		"Say Sister Ilse's office in each of the four gold circles in the nave of the Ashen Cathedral, on the first floor: (66, 238), (104, 258), (142, 238) and (164, 262). Click a circle to say it. It doesn't count while a fire monster stands inside, and the first time, two Charred Monks get up next to you. Then return to Sister Ilse in the side chapel (104, 302)."
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[94046] = {
	Title = "The Burning Faith: The Saints' Plates",
	Description = {
		"The gentleman with the hatbox took something from the saints' cells, around the cloister in the south of the Ashen Cathedral's first floor. Read the plates of the six niches: (207, 54), (247, 54), (287, 54), (184, 101), (184, 141) and (328, 157). Then tell Sister Ilse what's missing (104, 302). The statues are Ashen Saints, and wake when you come near."
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[94047] = {
	Title = "The Burning Faith: The Abbot's Confession",
	Description = {
		"Defeat the Pyre Abbot in his chapel, right inside the doors of the Ashen Cathedral (52, 44). If he isn't there, strike one of his matches (60, 40). Then return to Sister Ilse (104, 302)."
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[94048] = {
	Title = "The Burning Faith: Last Rites",
	Description = {
		"What falls in the crypt under the Ashen Cathedral (F2) leaves a body for 15 seconds. Click 20 of them to burn them before they get up. What you finish with fire or something holy leaves no body, and counts as burned. Then return to Sister Ilse, at the foot of the stair (143, 14)."
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[94049] = {
	Title = "The Burning Faith: The Bishop",
	Description = {
		"Defeat the Ash Bishop at the high altar, in the north of the crypt under the Ashen Cathedral (149, 238). If he isn't there, sit down in the front pew (149, 226). Then look into the case behind the altar (149, 254), and return to Sister Ilse, at the foot of the stair (143, 14)."
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[94050] = {
	Title = "Holy Ground",
	Description = {
		"Defeat 15 Flagellants while they stand in one of the gold circles on the first floor of the Ashen Cathedral. Four are in the nave, and one is in the Pyre Abbot's chapel. Then return to Sister Ilse (104, 302)."
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[94051] = {
	Title = "Saints in Ash",
	Description = {
		"Defeat 10 Ashen Saints before they get free. They stand in the cells around the cloister on the first floor of the Ashen Cathedral, start to crack when you come within 3 cells, and are free after 10 seconds. Then return to Brother Tam (323, 137)."
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[94052] = {
	Title = "The Bell Must Stop",
	Description = {
		"Defeat the Bellwarden in his loft (224, 251), in the northeast of the crypt under the Ashen Cathedral, without one body getting up for his bell. Burn the bodies within 10 cells of him, or don't leave any. If one gets up, walk away until he has calmed down. If he isn't there, pull his rope (231, 246). Then return to Sister Ilse, at the foot of the stair (143, 14)."
	},
	Summary = "Ashen Cathedral"
}

-- The Damned City (npc/custom/damned_gate.txt, damned_court.txt and damned_pit.txt)
QuestInfoList[94053] = {
	Title = "The Descent: Processed",
	Description = {
		"Pettigrew (134, 77), in the hall behind the gate, shows you the hatbox man's entry when you've been counted at two lockdowns and have three stamped passes. Be alive and on the Damned City's first floor from the start of a lockdown to its end. The Turnkey's horn starts one every 3 minutes, and the Gate Horn (60, 106) starts one at once. About one Damned Sellsword in three, in the barracks, has a pass."
	},
	Summary = "Damned City"
}
QuestInfoList[94054] = {
	Title = "The Descent: The Keys",
	Description = {
		"Defeat the Iron Turnkey in his lodge (192, 250), in the north of the Damned City's first floor. If he isn't there, knock at the Lodge Door (188, 244). Then take the stair behind the lodge, down to the Court, and talk to Sister Ilse (210, 36)."
	},
	Summary = "Damned City"
}
QuestInfoList[94055] = {
	Title = "The Descent: Unmasked",
	Description = {
		"Bring Sister Ilse (210, 36) three pieces of each of the court's four masks: Dark, Ghost, Fire and Water. A Masked Courtier leaves a piece of the mask the court is wearing. It changes masks every 2 minutes, and Fennick (130, 252) goes on to the next dance at once if you ask him."
	},
	Summary = "Damned City"
}
QuestInfoList[94056] = {
	Title = "The Descent: The Duchess",
	Description = {
		"Defeat the Painted Duchess in her gallery (186, 238), in the north of the Damned City's second floor. If she isn't there, move the Gilt Frame (182, 256). Then take the portrait out of the frame, and bring it to Sister Ilse (210, 36)."
	},
	Summary = "Damned City"
}
QuestInfoList[94057] = {
	Title = "The Descent: Renown",
	Description = {
		"Win 5 duels on the Damned City's third floor. When an Ash Duelist comes within 3 cells of you, he challenges you to a duel in a ring of fires. Nobody else can touch either of you. Stay inside the fires until he falls. Then return to Sister Ilse (262, 178)."
	},
	Summary = "Damned City"
}
QuestInfoList[94058] = {
	Title = "The Descent: The Champion",
	Description = {
		"Win duels, each within 3 minutes of the last, until you have 3 Renown. Then strike the Champion's Gong (161, 146) before it fades, and defeat the Pit Champion in his ring, in the middle of the Damned City's third floor. Then return to Sister Ilse (262, 178)."
	},
	Summary = "Damned City"
}
QuestInfoList[94059] = {
	Title = "Lost Paperwork",
	Description = {
		"Pull all four Gate Chains on the Damned City's first floor in one lockdown, within its 45 seconds: (57, 95), (118, 78), (186, 142) and (210, 148). The Gate Horn (60, 106) starts a lockdown, and your party's chains count, too. Then return to Pettigrew (134, 77)."
	},
	Summary = "Damned City"
}
QuestInfoList[94060] = {
	Title = "The Last Dance",
	Description = {
		"Under each of the court's four masks, kill 8 of the court on the Damned City's second floor, with no more than 15 seconds between two kills. A dance that's finished stays finished. Your party's kills count. Then return to Fennick (130, 252)."
	},
	Summary = "Damned City"
}
QuestInfoList[94061] = {
	Title = "By Proxy",
	Description = {
		"Win a duel against an Ash Duelist on the Damned City's third floor while 5 Crowd Shades cheer for him, within 8 cells of the middle of the ring. They come to watch a duel, and they stay: fight more than one in the same place. A Shade that falls during a duel counts for that one and for your next ones. Then return to Ysolde the Unbeaten (96, 70)."
	},
	Summary = "Damned City"
}

-- The Burning Deep (npc/custom/burning_mine.txt and burning_forge.txt)
QuestInfoList[94062] = {
	Title = "The Crown's Forging: The Order Book",
	Description = {
		"Read five orders off the ore carts on the Burning Deep's first floor. Loaded carts go around the mine on the rails, and the rails spark 2 seconds before one comes by. Three hits tip one over, at any level. Click it within 20 seconds, and read the order chalked on it. Then return to Sister Ilse (132, 72)."
	},
	Summary = "Burning Deep"
}
QuestInfoList[94063] = {
	Title = "The Crown's Forging: The Special Load",
	Description = {
		"Defeat the Slagforged Colossus in the pit (46, 50), in the southwest of the Burning Deep's first floor. When he lifts both fists, get 5 cells away. The Signal Bell (58, 62) calls him if he isn't there, and while you're fighting him, it sends a loaded cart down at him. Then return to Sister Ilse (132, 72)."
	},
	Summary = "Burning Deep"
}
QuestInfoList[94064] = {
	Title = "The Crown's Forging: Bram's Chains",
	Description = {
		"Break Bram's chain off the three Wall Rings in his room on the Burning Deep's second floor: (10, 104), (10, 92) and (22, 92). Magma Sprites come the first time you touch each one. Put them out, and then click it again: it takes 5 seconds, and a hit interrupts you. Then talk to Bram (18, 100)."
	},
	Summary = "Burning Deep"
}
QuestInfoList[94065] = {
	Title = "The Crown's Forging: The Heap",
	Description = {
		"Defeat the Slag Wyrm in the slag heap (172, 40), in the south of the Burning Deep's second floor. When she dives, walk 3 cells from where you stand. If she isn't there, rake up the Warm Slag (150, 61). Then bring Bram (18, 100) his half of the mold."
	},
	Summary = "Burning Deep"
}
QuestInfoList[94066] = {
	Title = "The Crown's Forging: The Smith-King",
	Description = {
		"Defeat the Emberlord at his anvil (140, 202), in the north of the Burning Deep's second floor. Put out the sprites when he works the bellows. When he forges a blade, stop him within 15 seconds, with 8% of his HP in damage or one hit with Water. If he isn't there, strike the Great Anvil. Then return to Bram (18, 100)."
	},
	Summary = "Burning Deep"
}
QuestInfoList[94067] = {
	Title = "Gritt's Quota",
	Description = {
		"Bring Gritt (128, 108), on the Burning Deep's first floor, 30 Spilled Ore. A loaded ore cart that's tipped over leaves 5, for anybody to pick up, and three hits tip one over. What's in your storage counts, too."
	},
	Summary = "Burning Deep"
}
QuestInfoList[94068] = {
	Title = "Rail Rider",
	Description = {
		"Get into an Empty Cart at any of the five stops on the Burning Deep's first floor, and ride all the way around the mine to where you got in. Hellhounds wait at the stops, and they bite. Then return to Gritt (128, 108)."
	},
	Summary = "Burning Deep"
}
QuestInfoList[94069] = {
	Title = "No Fusion",
	Description = {
		"Defeat 30 Magma Sprites on the Burning Deep's second floor while there's no Molten Mass within 14 cells of them. Three sprites within 2 cells of each other glow for 2 seconds and then fuse into one. Nothing takes back what you have, and your party's kills count. Then return to Bram (18, 100)."
	},
	Summary = "Burning Deep"
}

-- The Pale Throne (npc/custom/pale_court.txt)
QuestInfoList[94070] = {
	Title = "The Pale Crown: Into the Court",
	Description = {
		"When the court of the Pale Throne bows, sit down with it to be safe, or stay on your feet for the lash, which takes 20% of your Max HP and gives you Defiance. Do each once, and then either one a third time. Ring the Crier's Bell (50, 274) for a call at once. Then return to Sister Ilse (44, 274)."
	},
	Summary = "Pale Throne"
}
QuestInfoList[94071] = {
	Title = "The Pale Crown: The Dowagers' Grief",
	Description = {
		"Defeat 10 Keening Dowagers in the cloister of the Pale Throne. One keens 6 seconds after she notices you, and then up to three Pallid Shades come for you. Then look at the Fallen Veil (83, 230), and return to Sister Ilse (44, 274)."
	},
	Summary = "Pale Throne"
}
QuestInfoList[94072] = {
	Title = "The Pale Crown: An Audience",
	Description = {
		"Defeat the Pale Chamberlain in the antechamber of the Pale Throne, at (270, 95), in the east. If he isn't there, sign the Visitors' Book (262, 101). When he lifts his staff, get 4 cells away. Then talk to Sister Ilse (289, 101)."
	},
	Summary = "Pale Throne"
}
QuestInfoList[94073] = {
	Title = "The Pale Crown: The King and the Bearer",
	Description = {
		"Defeat the Pale King on his throne, at (192, 97). He receives you only while his Chamberlain is dead. If he isn't there, sit down on the Great Throne (192, 98). Then look behind it. When that's done, talk to Sister Ilse, who's beside the throne (199, 95)."
	},
	Summary = "Pale Throne"
}
QuestInfoList[94074] = {
	Title = "The Pale Crown: Paid in Full",
	Description = {
		"Take the headsman's wages out of the Royal Strongbox behind the Great Throne, at (192, 118). Put them into the Rider's Coffin on Execution Hill, on Gallows Heath, at (312, 138). Then return to Sister Ilse beside the throne (199, 95)."
	},
	Summary = "Pale Throne"
}
QuestInfoList[94075] = {
	Title = "A Prince's Due",
	Description = {
		"Stay on your feet when the court of the Pale Throne is told to kneel, until you have all 5 Defiance. Then do it twice more. Defiance lasts 150 seconds after the last one, and a death takes it. The Crier's Bell (50, 274) has a call made at once. Then return to Prince Florian (14, 236)."
	},
	Summary = "Pale Throne"
}
QuestInfoList[94076] = {
	Title = "Silence the Keening",
	Description = {
		"Defeat 5 Keening Dowagers in the cloister of the Pale Throne before they keen, which they do 10 seconds after they notice you. Nothing takes back what you have, and your party's kills count. Then return to Prince Florian (14, 236)."
	},
	Summary = "Pale Throne"
}
QuestInfoList[94077] = {
	Title = "No Bended Knee",
	Description = {
		"Defeat the Pale Chamberlain in the antechamber of the Pale Throne, at (270, 95), without kneeling to him. He calls every 30 seconds in the fight: stay on your feet each time. He won't fall before his first call. If you kneel, that fight doesn't count. The Visitors' Book (262, 101) calls him back. Then return to the Man with a Number (281, 88)."
	},
	Summary = "Pale Throne"
}

-- Windscar Heights (npc/custom/windscar_people.txt)
QuestInfoList[95031] = {
	Title = "Above the Storm: Storm Watch",
	Description = {
		"Three thunderclouds drift over Windscar Heights. They're marked on your minimap. Stand under each of them until you have all 5 Static, and then hit any monster to let it go. Mind the lightning: it strikes 2 seconds after the ground is marked. Then return to Skywarden Orla (187, 251)."
	},
	Summary = "Windscar Heights"
}
QuestInfoList[95032] = {
	Title = "Above the Storm: The Bridge Out",
	Description = {
		"Hammer the three anchor posts back in at the bridge to the south island of Windscar Heights. They're marked on your minimap, and each takes 4 seconds. The noise brings Thundergoats. Then return to Skywarden Orla (187, 251)."
	},
	Summary = "Windscar Heights"
}
QuestInfoList[95033] = {
	Title = "Above the Storm: Follow the Pull",
	Description = {
		"Carry Orla's lodestone over Windscar Heights. It hums longer the nearer you are to what the clouds go around. When you've found it, defeat the Thunderhead Owl, and then look into its nest. If the Owl isn't there, touch the nest. Then take the feather to Skywarden Orla (187, 251)."
	},
	Summary = "Windscar Heights"
}
QuestInfoList[95034] = {
	Title = "The Feral Herd",
	Description = {
		"Use Tamsin's Herd Bell behind 8 grazing Thundergoats on Windscar Heights, one at a time and from no more than 2 cells away. They only see what's in front of them, and they attack if they see you. Then return to Tamsin (108, 240)."
	},
	Summary = "Windscar Heights"
}
QuestInfoList[95035] = {
	Title = "Eggs in the Storm",
	Description = {
		"Collect 5 harpy eggs on Windscar Heights for Idris. They only glow while a thundercloud is over them, and only while you're under it, too. The clouds are marked on your minimap. Then return to Idris (294, 263)."
	},
	Summary = "Windscar Heights"
}
QuestInfoList[95036] = {
	Title = "Lightning Rod",
	Description = {
		"Let all 5 Static go into a Lodestone Golem, 5 times. The golems are on the south island of Windscar Heights, and a thundercloud crosses it. The clouds are marked on your minimap. Then return to Skywarden Orla (187, 251)."
	},
	Summary = "Windscar Heights"
}

-- Cloudbreak Ridge (npc/custom/cloudbreak_people.txt)
QuestInfoList[95002] = {
	Title = "The Shed Feather: Buried on the Ridge",
	Description = {
		"An avalanche buried the Mountain Guide's four climbers on Cloudbreak Ridge. The snowdrifts are marked on your minimap. Dig each climber out, which takes 5 seconds and brings two Thunderbeaks. Then return to the Mountain Guide (343, 135)."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[95037] = {
	Title = "The Shed Feather: Out of Sight",
	Description = {
		"Storm Eyes sit in the stones in the north of Cloudbreak Ridge. Let one get after you, and then lose it in the cloud. It can't see you in there from farther than 2 cells, unless you hit something. Do that with 3 different Storm Eyes. If there's no cloud, ring a Fog Bell (212, 208 or 103, 270). Then return to Hale (95, 264)."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[95038] = {
	Title = "The Shed Feather: A Peace Offering",
	Description = {
		"Pick up 3 Cloudpearls on Cloudbreak Ridge. They lie on the inner ledges for a minute after the cloud goes out, marked on your minimap. A Fog Bell (212, 208 or 103, 270) calls the cloud. Lay them in the Roc's Eyrie (200, 330), and then defeat Stormwing. If she isn't there, lift her egg. Then return to Hale (95, 264)."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[95039] = {
	Title = "The Shed Feather: What Hurt Her",
	Description = {
		"Look at three places in Stormwing's nest on Cloudbreak Ridge: where she came in, where she lies, and where she scratches. They're marked on your minimap. Then return to Hale (95, 264)."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[95040] = {
	Title = "Crest and Feather",
	Description = {
		"Hit a Thunderbeak while its crest is up, 6 times. When one that's after you raises its crest, there's a mark under your feet for a second. They're all over Cloudbreak Ridge. Then return to Kestrel (336, 124)."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[95041] = {
	Title = "Pearl Diver",
	Description = {
		"Hold 10 Cloudpearls at the same time. They lie on the inner ledges of Cloudbreak Ridge for a minute after the cloud goes out, marked on your minimap. A Fog Bell (212, 208 or 103, 270) calls the cloud. A Cloud Ray's sting knocks one out of your hand. Then return to Mira (112, 274). You keep the pearls."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[95042] = {
	Title = "The Strider's Path",
	Description = {
		"Walk around the southwest terrace of Cloudbreak Ridge past Hale's 8 flags, one after the other. The next one is marked on your minimap. If you step in one of the Squall Strider's puddles, you're back at the last flag. If the Strider isn't there, touch a flag. Then return to Hale (95, 264)."
	},
	Summary = "Cloudbreak Ridge"
}

-- The Wyrm's Roost (npc/custom/roost_people.txt)
QuestInfoList[95043] = {
	Title = "Scales in the Nest: Smell Like a Wyrm",
	Description = {
		"Bring Veyra 5 Wyrmling Musk. The Roost Wyrmlings have it. Then use the Scent Pouch she makes you, and look at the Winter Bed in the Warm Hall (91, 248). For a minute no wyrm but a boss notices you, as long as you don't hit anything. Then return to Veyra (258, 264)."
	},
	Summary = "Wyrm's Roost"
}
QuestInfoList[95044] = {
	Title = "Scales in the Nest: Stolen Futures",
	Description = {
		"Bring Veyra 3 Stolen Eggs. Eggthief Skulks take them from the clutches on the first floor of the Wyrm's Roost. Defeat one while it runs for its tunnel with an egg. Then return to Veyra (258, 264)."
	},
	Summary = "Wyrm's Roost"
}
QuestInfoList[95045] = {
	Title = "Scales in the Nest: The Clutchkeeper",
	Description = {
		"Defeat the Greenscale Clutchkeeper at the Great Clutch on the first floor of the Wyrm's Roost (222, 192). If she isn't there, knock on one of her eggs. Then return to Veyra (258, 264)."
	},
	Summary = "Wyrm's Roost"
}
QuestInfoList[95046] = {
	Title = "Scales in the Nest: A Lock Made of Greed",
	Description = {
		"Take gold from 5 heaps on the second floor of the Wyrm's Roost, and stand in front of the Elder Wyrm with it (100, 158). If he isn't there, look at the Oldest Gold. Each heap gives you gold once every 3 minutes. Defeat him, and then return to Veyra on the first floor (258, 264)."
	},
	Summary = "Wyrm's Roost"
}
QuestInfoList[95047] = {
	Title = "Orphans of the Roost",
	Description = {
		"Put a Stolen Egg into each of 6 picked nests on the first floor of the Wyrm's Roost. They're marked on your minimap. It has to be quiet: nothing within 7 cells of you may be fighting. Then return to Veyra (258, 264)."
	},
	Summary = "Wyrm's Roost"
}
QuestInfoList[95048] = {
	Title = "Tail the Thief",
	Description = {
		"Wait at the Wet Little Tracks (143, 266) on the first floor of the Wyrm's Roost, and follow the Skulk home. Stay 4 cells or more behind it, and stand still when it looks back. If it sees you 3 times, start again at the tracks. Go through its stash, and then return to Latch (150, 274)."
	},
	Summary = "Wyrm's Roost"
}
QuestInfoList[95049] = {
	Title = "Crowns for the Scholar",
	Description = {
		"Break the crowns of the Thrice-Crowned Wyrm in order, in one fight: fire, then frost, then the storm. The crown that glows when it's down to two thirds of its HP breaks, and then the one that glows at one third. If it isn't there, touch the scratched crowns (178, 138) on the second floor. Then return to Veyra on the first floor (258, 264)."
	},
	Summary = "Wyrm's Roost"
}
QuestInfoList[95050] = {
	Title = "Hoardbreaker",
	Description = {
		"Take gold from 10 heaps on the second floor of the Wyrm's Roost, and put it all into Latch's Strongbox (152, 274) at once. Each heap gives you gold once every 3 minutes. If you die, your gold lies where you fell for 5 minutes. Then return to Latch (150, 274)."
	},
	Summary = "Wyrm's Roost"
}

-- Rimeholt (npc/custom/rimeholt_people.txt)
QuestInfoList[95051] = {
	Title = "The Cold Beneath: First Fire",
	Description = {
		"Light 4 cold braziers on the first floor of Rimeholt. Any Fire attack lights one, and so does Troll Tallow: Frost Trolls drop it, and Brannoc sells it. Cold braziers are gray on your minimap, and orange once they burn. Then return to Brannoc (171, 27)."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95052] = {
	Title = "The Cold Beneath: The Vein",
	Description = {
		"Defeat the Frostvein Mineral in the northeast of Rimeholt's first floor (250, 228). If it isn't there, knock on the Cold Seam (250, 221). When it shuts itself in, light the brazier next to it. Then return to Brannoc (171, 27)."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95053] = {
	Title = "The Cold Beneath: A Key Made of Ice",
	Description = {
		"Bring the key made of ice from Brannoc (171, 27) to the Speaking Pipe (136, 160) by the well, within 90 seconds. Every second next to a fire that burns counts for 5. If it melts, Brannoc makes you another one."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95054] = {
	Title = "The Cold Beneath: Under the Ice",
	Description = {
		"Break the black ice in 3 places on Rimeholt's second floor, and see what's under it. 3 Rime Mammoths have to run across it, or a Rime Giant has to hit it once. Get off it when it splits. Then talk to Brannoc through the Speaking Pipe (144, 146)."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95055] = {
	Title = "The Cold Beneath: Keep the Flame",
	Description = {
		"Keep all 4 fires in the Great Hall on Rimeholt's third floor burning for 2 minutes in all, and stay in the hall with them. If one goes out, light it again: what's done counts. Then talk to Brannoc through the Speaking Pipe at the door (142, 28)."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95056] = {
	Title = "The Cold Beneath: Rimefang",
	Description = {
		"Defeat Rimefang in the Great Hall on Rimeholt's third floor (149, 190), and then look at the end of his chain (149, 198). If he isn't there, rattle it. Then talk to Brannoc through the Speaking Pipe at the door (142, 28), or at his gate (171, 27)."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95057] = {
	Title = "Tallow and Tinder",
	Description = {
		"Light 5 cold braziers in Rimeholt with Troll Tallow: stand within 3 cells of one, and use it. Frost Trolls drop it, and Brannoc sells it. Then return to Brannoc (171, 27) on the first floor."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95058] = {
	Title = "The Coven's Mirrors",
	Description = {
		"Break the 4 Ice Mirrors in the larder in the southeast of Rimeholt's first floor. They're marked on your minimap. Hit one only while there are eyes in it. They look out of one mirror at a time, for 5 seconds. Then return to Brannoc (171, 27)."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95059] = {
	Title = "Beneath the Snow",
	Description = {
		"Hit 6 Permafrost Beetles on Rimeholt's second floor while they're under the snow. They're southwest and northeast of the middle of the lake. Each digs in for a second and a half before it bites. Then return to the Rimesmith (160, 20) on the first floor."
	},
	Summary = "Rimeholt"
}
QuestInfoList[95060] = {
	Title = "Lanterns for the Dead",
	Description = {
		"Bring the 3 small lights on Rimeholt's third floor to a brazier that burns. They're marked on your minimap. Talk to one, and it follows you as long as you're warm and within 14 cells of it. Then return to the Rune-Reader (156, 30)."
	},
	Summary = "Rimeholt"
}

-- The Allfather's Temple (npc/custom/temple_people.txt)
QuestInfoList[95061] = {
	Title = "The Allfather's Silence: Worthy",
	Description = {
		"Be Chosen once, anywhere in the Allfather's Temple: kill 10 monsters, with never more than 10 seconds between them. Each kill gives you a Valor, and with 10 you're Chosen. Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95062] = {
	Title = "The Allfather's Silence: The Warden's Oath",
	Description = {
		"Break the Valhall Warden's seal, and then defeat him. He's on the gate island in the east of the first floor (302, 250). If he isn't there, try the lock. At half his HP he seals himself in and calls his guard: get Chosen on them, and walk up to him while you are. Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95063] = {
	Title = "The Allfather's Silence: The Rune Lantern",
	Description = {
		"Read the 5 rune stones on the second floor by the light of Sigrun's lantern. They're marked on your minimap. Light it at the lamp by the door (38, 187), or at a stone you've read. It has 3 flames, and a heavy blow that lands on you puts one out. Ordinary hits don't, but a Fly Wing puts it out at once. Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95064] = {
	Title = "The Allfather's Silence: A Fallen Sister",
	Description = {
		"Defeat the Fallen Valkyrie on the plaza in the south of the second floor (212, 112). If she isn't there, pull out her spear. When she carves a death rune on you, kill 3 monsters in 12 seconds. Then talk to Hrist where she fell (212, 116), and decide. Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95065] = {
	Title = "The Allfather's Silence: The High Seat",
	Description = {
		"On the third floor, go through the 3 gates around the high seat, each while you're Chosen or within 5 minutes of somebody who was. Defeat the Hlidskjalf Watcher in the middle (222, 180), and sit down (221, 190). If the Watcher isn't there, touch the chair. Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95066] = {
	Title = "Ravens Return",
	Description = {
		"Defeat 5 Memory Ravens after they've taken off, in the two ruins in the north of the first floor (225, 292 and 325, 325). One takes off when it's badly hurt, and it's gone after 10 seconds. Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95067] = {
	Title = "Silence the Horns",
	Description = {
		"Hit 8 Temple Heralds while they're lifting their horns, on the second floor: in the cloister (293, 297) and in the east (325, 215). You have 2 seconds each time. Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95068] = {
	Title = "Behind the Shield",
	Description = {
		"Hit a Shieldmaiden 5 times while her shield is behind her, in the 3 seconds after she has rushed you. There are many in the court on the first floor (162, 225). Then return to Sigrun (104, 140) on the first floor."
	},
	Summary = "Allfather's Temple"
}
QuestInfoList[95069] = {
	Title = "The Seeing-Stones",
	Description = {
		"Touch the 4 Seeing-Stones between the rings of the high seat on the third floor, each while the Eye's light is somewhere else. They're marked on your minimap. Then return to the Skald (109, 152) on the first floor."
	},
	Summary = "Allfather's Temple"
}

-- The Einherjar Forge and the Hall of the Slain (npc/custom/einherjar_people.txt)
QuestInfoList[95070] = {
	Title = "The Chooser of the Slain: Quench the Crucible",
	Description = {
		"Put out the 3 white furnaces along the back wall of the great forge in the north, with frost-stones from Brannoc's crate (131, 129). They're marked on your minimap. You can carry 3 at a time. One melts every 40 seconds, and one with every heavy blow that lands on you. Then return to Sigrun by the hearth (134, 131)."
	},
	Summary = "Einherjar Forge"
}
QuestInfoList[95071] = {
	Title = "The Chooser of the Slain: Break the Anvils",
	Description = {
		"Break 3 anvils: by the quenching pool in the northwest (50, 236), on the casting floor in the southwest (42, 66) and in the west of the great forge (102, 222). Feed one a Forge Slag, which everything here drops, and hit it 3 times while it glows. Then return to Sigrun by the hearth (134, 131)."
	},
	Summary = "Einherjar Forge"
}
QuestInfoList[95072] = {
	Title = "The Chooser of the Slain: The Warlord",
	Description = {
		"Defeat the Einherjar Warlord in the great forge (140, 212). If he isn't there, hit his anvil. Stand in the lane that stays dark when he calls his ranks. When he lies down on his anvil, hurt him, or hit it while it glows. Then return to Sigrun by the hearth (134, 131)."
	},
	Summary = "Einherjar Forge"
}
QuestInfoList[95073] = {
	Title = "The Chooser of the Slain: The Honor Guard",
	Description = {
		"In the Hall of the Slain, beat 6 of the 10 Knights along the carpet, one at a time. While one fights you, nothing reaches the others. The way there is in the southeast of the Forge (239, 78). Then return to Sigrun (45, 13)."
	},
	Summary = "Hall of the Slain"
}
QuestInfoList[95074] = {
	Title = "The Chooser of the Slain: The Queen",
	Description = {
		"Defeat the Valkyrie Queen at the end of the carpet (48, 54), and listen to what she has to say. Nothing reaches her while one of the 10 Knights stands. If she isn't there, touch her chair (48, 60). Then return to Sigrun (45, 13)."
	},
	Summary = "Hall of the Slain"
}
QuestInfoList[95075] = {
	Title = "The Chooser of the Slain: An Empty Throne",
	Description = {
		"Look at the Queen's chair (48, 60), and decide: Sigrun keeps the Hall, or nobody sits there again. Then talk to Sigrun next to it (45, 58)."
	},
	Summary = "Hall of the Slain"
}
QuestInfoList[95076] = {
	Title = "Tempered Steel",
	Description = {
		"Put an edge on your weapon at 5 different anvils in the Einherjar Forge, for a Forge Slag each. The 9 anvils are marked on your minimap. Then return to Ottar (147, 130)."
	},
	Summary = "Einherjar Forge"
}
QuestInfoList[95077] = {
	Title = "Hexed",
	Description = {
		"See to it that 6 Einherjar are in a Sorceress's circle when it closes, with you close by. The Sorceresses are in the shrine in the northeast (230, 218). Step out of the circle first. Then return to Ottar (147, 130)."
	},
	Summary = "Einherjar Forge"
}
QuestInfoList[95078] = {
	Title = "Let Them Rise",
	Description = {
		"Let the Smiths hammer 5 of the fallen back together, and then defeat those. They're called Reforged. A Smith has to see somebody fall, and nobody may hit his anvil. The great forge in the north has the most Smiths (140, 232). Then return to Ottar (147, 130)."
	},
	Summary = "Einherjar Forge"
}
QuestInfoList[95079] = {
	Title = "Worthy of the Hall",
	Description = {
		"Beat the Valkyrie Queen without anybody falling in the Hall from when her fight starts to when it ends. If she isn't there, touch her chair (48, 60). Try it as often as you like. Then return to Sigrun in the Hall of the Slain."
	},
	Summary = "Hall of the Slain"
}

-- Act 5's side quests (npc/custom/act5_side.txt)
QuestInfoList[95003] = {
	Title = "Rimesmith's Steel",
	Description = {
		"The Rimesmith on Rimeholt's first floor quenches steel in rime ice. Bring 15 Glacial Hearts, 15 Ice Cubics and 8 Dragon Scales from the Wyrm's Roost."
	},
	Summary = "Rimeholt F1"
}
QuestInfoList[95004] = {
	Title = "The Frozen Runes",
	Description = {
		"Touch the four rune stones on Rimeholt's third floor in the order of the Rune-Reader's verse: wind, ice, stone, fire. Defeat the Rune Warden that steps out of the ice, then return to the Rune-Reader."
	},
	Summary = "Rimeholt F3"
}
QuestInfoList[95005] = {
	Title = "Wanted: Elites",
	Description = {
		"The Bounty Board in Skyreach pays for elite monsters. Defeat 5 elites anywhere in Act 5, then return to the Bounty Board. It posts a new bounty every day."
	},
	Summary = "Act 5"
}
QuestInfoList[95006] = {
	Title = "Light the Signal Fire",
	Description = {
		"Light the signal fire on Cloudbreak Ridge and hold it through three waves of monsters and the Sky Wolf, then claim your reward at the fire."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[95007] = {
	Title = "The Valkyrie's Feathers",
	Description = {
		"The Featherwright in Skyreach wants a fallen valkyrie's golden feathers. Find the four: one on each floor of the Wyrm's Roost, one on Rimeholt's second floor and one in the Allfather's Temple."
	},
	Summary = "Skyreach"
}
QuestInfoList[95008] = {
	Title = "The Allfather's Questions",
	Description = {
		"The Skald wants the Allfather's hoard opened. Read the rune tablet on each floor of the Allfather's Temple, then answer the hoard's three questions in the Hall of the Slain."
	},
	Summary = "Hall of the Slain"
}

-- An Empty Chair and Skyfall's side quests (npc/custom/windscar_adrift.txt and cloudbreak_coil.txt)
QuestInfoList[95009] = {
	Title = "An Empty Chair: Cut From Above",
	Description = {
		"Something cut Skyreach's islands loose. Thought, a raven in a hat, waits by the waypoint on Windscar Adrift's middle island. Look at the four mooring rings on the outer islands: the southwest, far west and northwest rounds and the eastern crescent. Then tell Thought who did it. Your mini-map marks the rings you haven't seen, and once you've seen all four, your quest log keeps what you found."
	},
	Summary = "Windscar Adrift"
}
QuestInfoList[95010] = {
	Title = "An Empty Chair: Whose Side of the Door",
	Description = {
		"Two captains are fighting over the door to the Allfather's Vault. Bergthora of the giants wants it sealed for good, and Captain Sunniva of the wardens wants it guarded until its owner comes back. Both are by the parley stone on Cloudbreak Coil. Take one side's banner from the stone, have its captain blow the horn, and walk beside its standard until it gets through. The side you choose will remember it."
	},
	Summary = "Cloudbreak Coil"
}
QuestInfoList[95011] = {
	Title = "Letters to the Cut-Off",
	Description = {
		"Sigga, the scout on Windscar Adrift's rest island, has letters for five people who were cut off when the islands broke loose: Haldor, Signe, Solvi, Ketil and Runa. Each of them gives you a reply for one of the others. When all five have had a letter and a reply, go back to Sigga. Your mini-map marks everybody you have something for."
	},
	Summary = "Windscar Adrift"
}
QuestInfoList[95012] = {
	Title = "Truce Supper",
	Description = {
		"Gudny cooks for both armies on Cloudbreak Coil, at the pot on the round island. Bring her 8 Ogre Salt from the giants' side and 8 Storm Barley from the wardens'. You can't take anything from the army whose banner you carry. Then take a bowl each to Bergthora and Captain Sunniva by the parley stone. What's in your storage counts too."
	},
	Summary = "Cloudbreak Coil"
}
QuestInfoList[95013] = {
	Title = "An Empty Chair: Three Seals",
	Description = {
		"The Rune-Reader in Rimeholt Asunder has found a slab with giants' runes in the basin, behind three seals of ice. Only something heavy that slides into a seal, or is beaten within 4 cells of it, can break it. Frostfoals, Glimmerdrifts, Hoarhorns and Snowbell Anglers are heavy enough. They slip once they've lost half their HP, and your next hit sends them directly away from you. Break all three, read the slab and tell the Rune-Reader what it says. Your mini-map marks the seals."
	},
	Summary = "Rimeholt Asunder"
}
QuestInfoList[95014] = {
	Title = "An Empty Chair: Under Whose Rules",
	Description = {
		"The Armsbearer in the middle hall of the Allfather's Vault keeps his master's order book. He hands it over to whoever beats him after he has taken at least two relics, so leave at least two of the four shutters up. He doesn't start the fight, you do. Then go back to the Rune-Reader, in the same hall."
	},
	Summary = "Allfather's Vault F1"
}
QuestInfoList[95015] = {
	Title = "An Empty Chair: Say It Yourself",
	Description = {
		"On the Vault's second floor, a voice tells everybody which three kinds of monster should fall next. Obey it once, by killing them from first to last. Then defy it once, by killing them from last to first. Type @another for a different order. When you've done both, find Thought in the garden past the four courts."
	},
	Summary = "Allfather's Vault F2"
}
QuestInfoList[95016] = {
	Title = "An Empty Chair",
	Description = {
		"Sit in the empty chair at the top of the Allfather's Vault for a few seconds, and beat whoever comes to ask you to get up. Do what it says until it's down to half its HP. After that, only do what \"The Allfather says\". Then tell Thought in the garden."
	},
	Summary = "Allfather's Vault F2"
}
QuestInfoList[95017] = {
	Title = "The Rimesmith's Blocks",
	Description = {
		"The Rimesmith in Rimeholt Asunder lost three ingots, frozen in blocks on the round pool in the west. Click a block to shove it directly away from you, until it hits something or has gone 8 cells. Get one block onto each of the three marks. Everybody at the pool shoves the same blocks. The bell on the sled puts them back where they started."
	},
	Summary = "Rimeholt Asunder"
}
QuestInfoList[95018] = {
	Title = "Six Fakes",
	Description = {
		"Each of the Allfather's six relics hangs in two of the Vault's halls, and one of the two is a copy. Real relics hang on bronze nails and copies on iron ones. Read the four plaques and the two nails that can still be read, then tell the Cataloguer in the middle hall which of each pair is the copy. Your mini-map marks all six, and your quest log keeps what they say once you've read them all."
	},
	Summary = "Allfather's Vault F1"
}
QuestInfoList[95019] = {
	Title = "Where the Ravens Sit",
	Description = {
		"Memory whispered the last thing the Allfather told him to five old ravens, a few words each. They like corners: look where you'd only go if you were lost, on the Vault's second floor. Your quest log keeps the words once you've heard all five. Then say them to Thought in the garden."
	},
	Summary = "Allfather's Vault F2"
}
QuestInfoList[95020] = {
	Title = "Nobody's Hammer: A Name on the Board",
	Description = {
		"The Seer in Skyreach hears a hammer under the ruined Einherjar Forge every night, and can't see who's holding it. A stair at the forge's south end leads down to the Unlit Forge. Read its three order boards, which your mini-map marks, then talk to Brokka the smith, near the entrance."
	},
	Summary = "The Unlit Forge"
}
QuestInfoList[95021] = {
	Title = "Nobody's Hammer: Down the Line",
	Description = {
		"Wear Nib's blank tag and walk the line in its order: Plate Press, Grindstone, Bellows, Rune Bench, Quench Tank, then the hatch in the southeast. Your mini-map marks the next one, and the ones you've done stay done. Nothing in the Unlit Forge notices you while you wear the tag. If you hit something, it slips off, and it's back on 10 seconds after your last hit. Once the hatch has stamped it, show it to Nib."
	},
	Summary = "The Unlit Forge"
}
QuestInfoList[95022] = {
	Title = "Brokka's Hoist",
	Description = {
		"Brokka's hoist goes from the entrance of the Unlit Forge to the hatch on its far side, but it's missing three parts: a chain from any treasure chest there, a wheel from anything you finish at the crucible, and a hook from Piecework in the middle room. Find all three, then talk to Brokka. Your mini-map marks where to look."
	},
	Summary = "The Unlit Forge"
}
QuestInfoList[95023] = {
	Title = "Nobody's Hammer: The Empty Bed",
	Description = {
		"On the night the hammering started, somebody in the Restless Hall got up and never lay down again. Look at the four empty beds, in rooms 8, 21, 32 and 44, which your mini-map marks. Then lift the blanket on hers and tell Aslaug, in the south hall, what's under it. The hatch in the southeast of the Unlit Forge leads down to the hall."
	},
	Summary = "The Restless Hall"
}
QuestInfoList[95024] = {
	Title = "Nobody's Hammer: Who Vouches for the Living",
	Description = {
		"Nobody living goes down the pit unless the slain speak for them. Beat the five on the Third Bench, in the north of the Restless Hall, then talk to Aslaug in the south hall. They're back about 30 minutes after they fall. During the Feast they won't fight."
	},
	Summary = "The Restless Hall"
}
QuestInfoList[95025] = {
	Title = "Names for the Nameless",
	Description = {
		"Brokka gave you five tags and a list of eight names the Hall has lost. There are five cups turned over at the long table in the east hall of the Restless Hall, which your mini-map marks. Decide who sits at each and hang a tag on it, then tell Egil, in the south hall. There's no wrong choice, and you can take a name back until you've told him."
	},
	Summary = "The Restless Hall"
}
QuestInfoList[95026] = {
	Title = "Six Full Cups",
	Description = {
		"Carry Egil's six cups from the south hall of the Restless Hall to Vigdis at the high table, in the north, within 75 seconds. Each hit you take spills one, and a teleport spills them all. She takes four or more. If you lose them, Egil has more."
	},
	Summary = "The Restless Hall"
}
QuestInfoList[95027] = {
	Title = "Nobody's Hammer: What She Was Told",
	Description = {
		"The one with the hammer is in the west chamber of the Forge's Heart, down the pit in the Restless Hall. She thinks the Allfather gave her orders, and you know that they were Memory's. Tell her, or don't: you can't change it later. Then keep what the Heart brings away from her for nine strokes, 20 seconds each, and talk to her again. If one gets within 2 cells of her, she starts that stroke again."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[95028] = {
	Title = "Nobody's Hammer: The Last Order",
	Description = {
		"The forge made a king for a war nobody's coming to. Beat the Last Order in the northwest of the Forge's Heart, in the upper chamber, then talk to the one with the hammer in the west chamber. The king's own anvil glows every 12 seconds. Strike it while it glows, and the stroke goes right through him. He's back about an hour after he falls."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[95029] = {
	Title = "Cold Footprints",
	Description = {
		"Orm left the Restless Hall without waiting for the hammer. He leaves cold ground where he's stood, and you only see the next patch once you've found the last. Start north of the way into the Forge's Heart, past the anvil, where the cave turns east. Each patch tells you where the next one is, and your quest log keeps the latest clue. When you find Orm, talk to him."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[95030] = {
	Title = "Reforged",
	Description = {
		"Svava can make you over as a fourth class. The forge had already started on a casting of you, and that has to go first. Talk to her in the west chamber of the Forge's Heart, then fight the casting alone. Losing costs nothing. Then spend all your skill points, put away your mount, falcon and cart, and lie down on the anvil."
	},
	Summary = "The Forge's Heart"
}

-- The Unmade (npc/custom/loose_roots.txt)
QuestInfoList[90601] = {
	Title = "Outward",
	Description = {
		"Nib in the Forge's Heart found a hole that leads out of the world. Talk to Embla in Selvage, the camp on the other side. Then go north over the bridge to the Loose Roots, and defeat 8 creatures that you touched first and 8 that something else did: a root snare, a handful of gravel, or a Halfhatch that bursts beside them. The count shows on your screen after each. Then go back to Embla."
	},
	Summary = "The Loose Roots"
}
QuestInfoList[90602] = {
	Title = "What Nobody Finished: The Edge",
	Description = {
		"Three roots hold up Selvage, and nobody knows what they're tied to. Go to the end of each: in the northeast of the Loose Roots, in the west where three paths meet, and in the far southwest. They're marked on your map. Tying one takes 3 Loose Strands and 3 Bent Stitches. Then tell Embla in Selvage what you saw."
	},
	Summary = "The Loose Roots"
}
QuestInfoList[90603] = {
	Title = "What Nobody Finished: Half",
	Description = {
		"Embla drew a valley twice, once by day and once in the evening, an hour apart. Go through the southeast of the Loose Roots and talk to Half, just inside the Day Vale. Then look at the four things in his valley that he never put there. They're marked on your map once he has asked. Go back and tell him what they mean."
	},
	Summary = "The Day Vale"
}
QuestInfoList[90604] = {
	Title = "What Nobody Finished: Dan",
	Description = {
		"Step through any seam from the Day Vale, and somebody is standing in the Dusk Vale right where Half stands. Talk to him. Then read the three milestones in both vales: each has the first half of a sentence by day and the second at dusk. They're marked on your map in both. Then tell Dan who made the road."
	},
	Summary = "The Dusk Vale"
}
QuestInfoList[90605] = {
	Title = "What Nobody Finished: Half a Plan",
	Description = {
		"A crew is hammering past the northwest of the Day Vale, and Embla wants to know what they are building. Ask Tally, just inside the Raising Ground. Then have the Timekeeper at the gate in the northeast take you on: do only what the plan says, six orders running. Fetch the other half of the plan from the Overseer's desk on the hill behind the gate, and take it to Tally. The next place to go is marked on your map."
	},
	Summary = "The Raising Ground"
}
QuestInfoList[90606] = {
	Title = "What Nobody Finished: The Eraser",
	Description = {
		"Something is eating holes in what was finished. Follow the crumbs through the tunnel in the northeast of the Raising Ground, and talk to Margin, just inside First Drafts. There is a note at the bottom of each of the five piles of drafts, marked on your map, and you can only read it while the kind around that pile is on its third draft or later. Then tell Margin what the notes say."
	},
	Summary = "First Drafts"
}
QuestInfoList[90607] = {
	Title = "What Nobody Finished: The Gnawed Heart",
	Description = {
		"The two vales are coming apart. Ask Half in the Day Vale and Dan in the Dusk Vale what Embla should draw, one man or two, and tell her in Selvage. Then go through the door in the north of First Drafts, down to the Gnawed Heart, and beat the Gnawer in its hall in the far north. You can do that alone or in a party. Then talk to what is left of it, and go back to Embla. The last two notes in First Drafts were: \"I've finished! It's all done, and it's good. I've nothing left to throw away. I'd better tell it.\" and \"I didn't tell it.\""
	},
	Summary = "The Gnawed Heart"
}
QuestInfoList[90608] = {
	Title = "Slack Water",
	Description = {
		"There's a sea past Selvage's pier that has stopped. Whoever stands still on it stops what's around them too, and all that hits a stopped creature lands at once when it goes on. Walk out from the end of the pier, stand still until 3 of them are stopped around you at the same time, and let 5 of them fall to what has piled up on them. Your party's kills count too. Then go back to Quaymaster Halvard on the quay."
	},
	Summary = "The Standing Sea"
}
QuestInfoList[90609] = {
	Title = "One More Second: Out to Sea",
	Description = {
		"Three things are hanging over the Standing Sea that weren't part of the storm: a lantern on top of a wave not far out, a sailor just off the front of the ship, and a spark high up on the great wave. Look at each of them. They're marked on your map. Then go around the south end of the great wave and look into the Barrel, the tunnel under it. Tell Embla in Selvage what you saw."
	},
	Summary = "The Standing Sea"
}
QuestInfoList[90610] = {
	Title = "One More Second: What Were They Doing?",
	Description = {
		"Somebody has opened the Barrel from the inside. Go through it to Tarry, the town behind the great wave, and find Liv on the quay. Six people there are stopped halfway through something, and she can't tell what they're about to do. Look at each of them, and work it out. They're marked on your map, and a wrong guess costs nothing. Then make 4 of the townspeople go in a row. Minutemoths drop Spare Seconds, and somebody who's given one can set off the next. Tell Liv when you're done."
	},
	Summary = "Tarry"
}
QuestInfoList[90611] = {
	Title = "One More Second: In What Order?",
	Description = {
		"The big light came down behind the hill, in the Splash. Go up the Painter's ladder, at the end of Tarry's road, and look at six things that hang there in the middle of something. They're marked on your map, and what each one tells you goes into your quest log. And everything lands twice up there, 4 seconds apart: let 10 creatures fall to the second hit. When you have it all, Liv meets you at the top of the ladder, and you put the six in order."
	},
	Summary = "The Splash"
}
QuestInfoList[90612] = {
	Title = "One More Second: Older Than the Town",
	Description = {
		"Somebody in the cistern under Tarry was there when the second stopped, and has forgotten it. Go down the steps in the Splash, past the crater, and find First Rain in the first room. Walk with it to the silver pool in the southeast, and after that to the one in the northwest. It follows you, and it gets younger there and remembers more. Keep it out of the gold. The pools are marked on your map, and what it tells you goes into your quest log. Then tell Liv in Tarry."
	},
	Summary = "The Backwater"
}
QuestInfoList[90613] = {
	Title = "One More Second: Clear the Quay",
	Description = {
		"When the second is over, the wave comes up the quay as far as Liv's mother. Four people and a dog are still in its way. Give them one second at a time, from 22 in all, until they're all past the lamps, behind her. They walk the way they're looking. A crate or the string of lamps turns them around, and somebody who gets a push turns to go the same way. The dog runs until something stops him. You can take back the last one or start over as often as you like. Liv in Tarry takes you there."
	},
	Summary = "Tarry"
}
QuestInfoList[90614] = {
	Title = "One More Second: The Clock",
	Description = {
		"The quay's clear, but the second hasn't gone on. Something's holding it. Go through the last door in the Backwater, in the west, and look around the dial inside: at twelve, at one, and at the wheel underneath six. They're marked on your map, and what you find goes into your quest log. Then make the Escapement in the middle let go. The dial's hands are the only way in, from twelve. Liv's waiting for you in Tarry."
	},
	Summary = "The Last Second"
}
QuestInfoList[90615] = {
	Title = "Position Vacant",
	Description = {
		"Under the corner of paper in the west of Selvage is the Allfather's desk, where hundreds of small gods want his job. Toggle, small god of lost buttons, wants to see how you do. Step in one of the puddles of ink and run a ring around 3 creatures, back to where your line starts. Beat a small god that has nobody left beside it, and one that still has at least 3 followers there. Followers that fell in the last 60 seconds count, too, and so do your party's kills. Then go back to Toggle."
	},
	Summary = "The Long Desk"
}
QuestInfoList[90616] = {
	Title = "Who Gets the Pen: Three Signatures",
	Description = {
		"To stand for the pen, Toggle needs three gods to sign for her: Nodd, Ajar and Tally, in the camp in front of the blank page. They won't say what they want for it, but their followers do, and what they've told you is in your quest log. Seven things lie around the desk, all marked on your map. You can carry one at a time. A god tells you if it's the wrong one, and you keep it. When all three have signed, go back to Toggle in Selvage."
	},
	Summary = "The Long Desk"
}
QuestInfoList[90617] = {
	Title = "Who Gets the Pen: Proof of Existence",
	Description = {
		"The Registrar's office in Folio wants proof that anybody ever believed in Toggle. Her favorite button had four keepers, and she was there each time somebody came looking for it. Get it in writing from all four, starting with Hem, the tailor, in the west of the top shelf. Your map always marks the next one. Most of them need somebody in a certain hat first: wear it yourself, or use Toggle's Job Offer on a monster and bring it along. Second Hand, in the square, knows about hats. What the keepers tell you is in your quest log. Then have all four stamped at window 1, on the bottom shelf, and take them back to Toggle in the square."
	},
	Summary = "Folio"
}
QuestInfoList[90618] = {
	Title = "Who Gets the Pen: What Did He Lose?",
	Description = {
		"Hem, in Folio, cut two buttons out of the same piece of horn. Toggle's was the small one. The Allfather lost his, off his coat, and came back eleven times to ask for it. Whatever falls off up there ends up Underfoot. Finders, at the Landing, knows of fourteen things in the dust that she hasn't figured out yet. Your map marks them, and shows in gray which ones you've looked at. Pick one up and take it to Finders. You can carry one at a time. A wrong one costs you nothing. Brown, horn, four holes. And think about how big he was. Once you've found it, go back to Toggle, in the square in Folio."
	},
	Summary = "Underfoot"
}
QuestInfoList[90619] = {
	Title = "Who Gets the Pen: Five Wills",
	Description = {
		"There are five wills in the Bottom Drawer, all of them in the Allfather's name, and at least four of them aren't his. Read all five: your map marks them, and your quest log keeps how each one ends. He blotted what he wrote, and the blotter, in the middle of the drawer, still has the ends of his last lines on it, the wrong way around. Lay a last page against it to see if it fits. A wrong one costs you nothing. Once you've found the one that fits, tell Mothballs, at the Front, in the west."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[90620] = {
	Title = "Who Gets the Pen: Counting Heads",
	Description = {
		"Toggle gets the pen if four of the seven sisters in the Inkwell put up their hands for her. Each of them has a box at the back of the room, and your map marks them. Listen to each one: she wants something, and there may be something that she can't stand. Promise four of them what they want, and do it. Some of them want opposite things, so you can't promise both of them, but you can always take a promise back. What they've told you is in your quest log, and what you still have to do is on your map. Then tell After You, in the cloakroom."
	},
	Summary = "The Inkwell"
}
QuestInfoList[90621] = {
	Title = "Who Gets the Pen: The Pen",
	Description = {
		"The seven sisters have to sit, and somebody has to get past all seven of them, one at a time. Ring the Bell by the pen, in the middle of the Inkwell. If they've just gone home, After You, in the cloakroom, can hold the door for you. When they're beaten, talk to Toggle at the pen. What you tell her there is for good, but the reward's the same either way."
	},
	Summary = "The Inkwell"
}
QuestInfoList[90623] = {
	Title = "The Last Blow: Mind the Blow",
	Description = {
		"Nearly There, on the lane in the southwest of Selvage, wants to see you do three things down in Evenfall. Pin a creature: stand on its shadow, which falls to the east, and it can't move. Get a Hallmarked one to bring its blow down on at least two of them: stand in the middle, wait for the mark on the ground, and walk out. And beat one while it's Struck, in the first seconds after such a blow has hit it. Then go back to Nearly There."
	},
	Summary = "Evenfall"
}
QuestInfoList[90624] = {
	Title = "The Last Blow: No Such Address",
	Description = {
		"Nearly There would like to know whether the Allfather ever got to Evenfall. Ask around: your map marks everybody you can ask, and what you've heard is in your quest log. They're honest people, and nobody knows him by that name. Have a look at their shadows, too. If somebody won't show you his, find out what would bring him out into the sun."
	},
	Summary = "Evenfall"
}
QuestInfoList[90629] = {
	Title = "The Last Blow",
	Description = {
		"The End is sitting on the anvil that ^0000FFHarbard^000000 needs for one more blow. Beat it, on the anvil's face, up the side of the Last Anvil's hill. If somebody has been there before you, its gravestone brings it back. Then Harbard comes up himself, with the door handle. After that there's supper in ^0000FFEvenfall^000000, on the green, and then there's ^0000FFthe door^000000 at the east end of the road."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[90628] = {
	Title = "The Last Blow: Word of Mouth",
	Description = {
		"Harbard is giving a supper, for one person from each place that something of his got out into. He got as far as a gate once, and said he'd come about the drains, so you're asking them. They stand at the top of the five camps, where the work is given out: the ^0000FFCamp Elder^000000, the ^0000FFSheriff^000000, the ^0000FFShaman^000000, the ^0000FFLantern Warden^000000 and the ^0000FFSkyward Seer^000000. What each of them has to say to him is in your quest log. How much of it he hears from you is up to you. Then go back to ^0000FFHarbard^000000, in the yard of the Smithy."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[90627] = {
	Title = "The Last Blow: Unfinished",
	Description = {
		"Harbard makes a drawing before he starts on anything, of what it's for. Five of the things he never finished got tired of waiting and left as they were, and you've fought all five. The chimney has blown their drawings all over the Smithy, across the yard from the Small Country. Find them, and hang each one over the shelf that holds what's left of the one it shows. Your map marks the drawings and the shelves, and this log keeps what's on each drawing. A wrong one comes back to you. Once all five hang, go back to Harbard in the yard, at the chimney's foot."
	},
	Summary = "The Smithy"
}
QuestInfoList[90626] = {
	Title = "The Last Blow: The World at Knee Height",
	Description = {
		"Everything that has happened stands on the floor of Harbard's barn, at knee height, in the Small Country, over the bridge in the east of the Hammermill. The cat has been through five scenes that you're in. Put them back the way you left them: the wolf in the Howling Crown, whoever came when you blew the horn, what the smith under the vault got to see, where Liv went, and who has the pen. Your map marks them. There's a card under each for you to fill in, and once all five stand, somebody's waiting at the back door, in the east."
	},
	Summary = "The Small Country"
}
QuestInfoList[90625] = {
	Title = "The Last Blow: Hired Hand",
	Description = {
		"Harbard, at the smithy in Evenfall, will answer one question for a shift at the mill. Go down the south road to the Hammermill and find One More, by the hammer in the north. He has three pieces of iron for you. The north hammer makes a thing flat, the east one long and the south one round, and the sheet says which piece needs which, in which order: a plate, flat, for behind a hand; a pin, long and then round; and a bar, flat, then long, then round. Put a piece on a hammer's feeding stone, and get it out of the pool below. Your map marks both. When all six blows are done, look at the order book with One More, and work out what it's all for. Then go back to Harbard."
	},
	Summary = "The Hammermill"
}
QuestInfoList[99001] = {
	Title = "Something in Here",
	Description = {
		"The egg by the way into the Loose Roots is waiting for something to touch it, and it doesn't want that to be a sword. Bring it 10 Lengths of Fur, pick it up, and carry it to the place you like best of four: warm, humming, windy or cold. They're marked on your map while you carry it. After 10 knocks it rolls back to where it was. It does the same if you teleport, die or leave the map."
	},
	Summary = "The Loose Roots"
}
QuestInfoList[99002] = {
	Title = "Spot the Difference",
	Description = {
		"Twelve things are only in one of the Two Vales, six by day and six at dusk. Find them and look at each one. They aren't marked on your map: finding them is the point. The count shows on your screen after each. Embla in Selvage can tell you which quarter of which vale to try. Go back to her once you have all twelve."
	},
	Summary = "The Two Vales"
}
QuestInfoList[99003] = {
	Title = "The Blank Half",
	Description = {
		"Tell the crew what to put on the blank half of the plan. The crane, the cart of stone and the signpost each have a question, and want 10 Cut Stones and 5 Loose Nails to go with the answer. They're marked on your map. Hodmen always carry a Cut Stone. There's no wrong answer. Then go back to Tally."
	},
	Summary = "The Raising Ground"
}
QuestInfoList[99004] = {
	Title = "Room for Improvement",
	Description = {
		"Scratch is a worm in a jar, and he wants to see how the others get arms. With him in your pocket, stand still for 4 seconds within 3 cells of a Scribble that nobody has hurt: first on its second draft, then on its third, its fourth and its fifth. They live in the southeast of First Drafts, and the pile there says what draft they are on. Then take him back to where his jar was."
	},
	Summary = "First Drafts"
}
QuestInfoList[99006] = {
	Title = "Picky Eater",
	Description = {
		"In the room at the far northwest of the Gnawed Heart there is a very thin Nibbler that does not eat floor. It wants one thing that ordinary creatures in the Unmade leave behind. Hold them out to it, one at a time. How it chews tells you whether its food is hard or soft, and what it does next tells you whether it is long, small or flat. It keeps what you give it."
	},
	Summary = "The Gnawed Heart"
}
QuestInfoList[99007] = {
	Title = "Which Way Is Down",
	Description = {
		"The tip of a root came up through the floor in Selvage and went back down. Follow it down for three floors, for Wellsinker Dagny. Whatever dies within 7 cells of the tip feeds it, and once it has had enough it grows on, so go with it. Your party has three lanterns, and a death puts one out. If all three go out, start again. After the third floor, go back to Dagny."
	},
	Summary = "The World Root"
}
QuestInfoList[99008] = {
	Title = "Bottles in the Air",
	Description = {
		"The otter on Selvage's quay has a bottle with a letter in it. Five more are hanging over the Standing Sea, one after the other: each letter says where to look for the next. They aren't marked on your map. The letters so far are in your quest log. Take the last one back to the otter."
	},
	Summary = "The Standing Sea"
}
QuestInfoList[99009] = {
	Title = "The Long Run",
	Description = {
		"Liv's record is 7 townspeople in a row, and she wants 10. One person given a Spare Second can set off the next, and a chain also goes on if somebody else is given one within 8 seconds. There are two ways into the square, from two sides of town. Liv keeps a list of who sets off who, once you've seen it happen. She's on Tarry's quay."
	},
	Summary = "Tarry"
}
QuestInfoList[99010] = {
	Title = "The Cow",
	Description = {
		"There's a cow forty feet up in the Splash, on the piece of meadow she was standing on. Bring her down. Pick 3 apples out of the air at the orchard, and hang 3 steps around the hole under her. Each step takes 12 Hanging Timber and 8 Star Cinder. They're all marked on your map. Then go back to her."
	},
	Summary = "The Splash"
}
QuestInfoList[99011] = {
	Title = "Keepsake",
	Description = {
		"Liv has left a flowerpot in the Backwater's nursery, in the south. What's planted in it has to be exactly 47 days old, and she can't wait that long. Take a seed from the bag and carry it into the two waters. The gold makes it older, and the silver makes it younger, each by its own number of days a second. When it's 47 days old, plant it in the pot. The pot's marked on your map."
	},
	Summary = "The Backwater"
}
QuestInfoList[99012] = {
	Title = "Roll Call",
	Description = {
		"Drillmaster Goll, in the west of Selvage, has kept the Einherjar's practice hall ready since the last battle was put off. Everything in there weighs what you weigh, whatever you're wearing. Have her let you in, stand on the scales, and win one trial. Then tell Goll."
	},
	Summary = "The Proving Hall"
}
QuestInfoList[99013] = {
	Title = "The Last Biscuit",
	Description = {
		"Manners, in the camp in front of the blank page, wants somebody to eat the last piece of biscuit. It's next to the big cup in the northwest, right where the bite is. Take it to the two at the game board in the northeast, on foot. Everything that sees it comes along, and whatever gets next to you has a bite. It won't hurt you unless you hurt it first. If it's gone, there's another piece where you found it."
	},
	Summary = "The Long Desk"
}
QuestInfoList[99014] = {
	Title = "Long Overdue",
	Description = {
		"Shush, the librarian on the middle shelf, says you've had a book out for six hundred years. You can pay the fine of 219,000 zeny. Or you can argue with the help of Fine Print, in the square: he'll need three answers, and they're on the notices there. Or you can put the book on the pile of returns in the far east, when no Filing Clerk is near enough to see it, unless that one works for you. It's the same thanks for all three."
	},
	Summary = "Folio"
}
QuestInfoList[99015] = {
	Title = "Cat's Cradle",
	Description = {
		"Fidget, by the pincushion in the east of Underfoot, has nine pins and one piece of thread. Click a pin to start, then the next, until the thread has been around all nine, and then go back to the first. It can't cross itself, it can't go through a pin on the way to another one, and there's only just enough of it. Click the pin you're at to take a step back. If you've lost the end, ask Fidget for it again."
	},
	Summary = "Underfoot"
}
QuestInfoList[99016] = {
	Title = "The Other Sock",
	Description = {
		"Weepers, at the Landing in Underfoot, has lost one of a pair. She thinks that everybody else knows where it is. Ask Finders and Keepers, at the Landing, and Fidget, by the pincushion. What they say goes into your quest log. Then think about where a sock would go. What you tell Weepers afterward is up to you."
	},
	Summary = "Underfoot"
}
QuestInfoList[99017] = {
	Title = "Who's Who",
	Description = {
		"Whatsername, at the Front in the Bottom Drawer, has five names for the five people in the back row of a family picture, and can't put them together. The picture lies among the portraits, north of the middle. Five of the portraits around it have something written on their backs. Your map marks them all, and your quest log keeps what they say. When you know who's who, tell Whatsername. She can feel how many are right."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[99018] = {
	Title = "Home Before Dark",
	Description = {
		"Supper's ready, and three children haven't come in: Wick's in the barley, Tansy's by the sunflowers, and Osk's at the pond. Your map marks where each of them plays. They run when you come close, and stop when they're out of breath. Stand on a child's shadow, which falls to the east, and you've caught them. Then go back to Bettany, behind the supper table in the middle of Evenfall."
	},
	Summary = "Evenfall"
}
QuestInfoList[99024] = {
	Title = "The One That Got Away",
	Description = {
		"^0000FFWinkle^000000 had something very big on her hook once, and nobody believes her. The bottom of the whirlpool in the Standing Sea leads down to what the water remembers of the drowned temple. Whatever you beat within 7 cells of one of the crystals there stays in it, up to twelve, and from six on you can click the crystal to have it told. Twelve of one kind come back as a Whopper, and with all five kinds in it, the Deep Sea Kraken comes too. Beat 40 of what lives there, three Whoppers of different kinds and the Kraken. After three Krakens, anybody can wake the Deep Sea Witch, who stands among the crystals in front of the temple's steps. Beat her, and then talk to her. At the end of a story, a crystal says something else, in an older voice. You need to have heard three of those, and your quest log keeps them."
	},
	Summary = "The Standing Sea"
}
QuestInfoList[99023] = {
	Title = "As Meant",
	Description = {
		"^0000FFHarbard^000000 has finished his five villains, the way he meant them, and they'd like to know if they'd have been any good at it. Hang one of his drawings up on the board by the smithy's door in Morrow, with three ^0000FFDrawing Pins^000000, go in, and beat whoever's behind it. The first three pins are from him. There are more in the bosses of the Last Anvil's lands, in the guardians of Waystones of Tier 35, 40 and 45, in bosses from the Unmade that the Reckoner calls back, if you keep a vow, and in the Memory Instances from the Standstill on, once a day each."
	},
	Summary = "Morrow"
}
QuestInfoList[99022] = {
	Title = "One Last Thing",
	Description = {
		"A small god has been leaving the Last Anvil for six hundred years. What keeps him are three bent nails, as tall as trees. Only the great hammer could straighten one. It falls every 30 seconds, where the hardest hit of the last 10 seconds landed, so land that hit within 5 cells of the nail that's marked on your map, and then get out from under the hammer. Do that three times, and go back to ^0000FFOne Last Thing^000000, by the chimney."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[99021] = {
	Title = "A Proper Apprentice",
	Description = {
		"That'll Do has been apprenticed at the Smithy for nine hundred years, and he has never seen anything finished. Make him a nail. Step into a burning hearth, so that the iron glows, and you with it, and hammer a point before it's cold, on one of the anvils that your map marks. Do it again for the head. Then stay out of the water until it has cooled by itself. If it goes in hot, heat it again. You take half again as much damage while you glow. He's in the yard, at the chimney's foot."
	},
	Summary = "The Smithy"
}
QuestInfoList[99020] = {
	Title = "Lost in the Post",
	Description = {
		"Lettie, by the well in Evenfall, has a letter as big as a sesame seed, for somebody two inches tall: Tuppence, the Lighthouse, the Sea. That's in Harbard's barn, in the Small Country. Your map marks where to go next. If nobody's home, read the note on the door."
	},
	Summary = "The Small Country"
}
QuestInfoList[99019] = {
	Title = "Short Measure",
	Description = {
		"Hob Groat, by the grain barn in the Hammermill, fills his sacks to the top, and in the morning they're all a cup short. Who takes a cup? Look at the five things that your map marks around the mill, and then tell him who it is."
	},
	Summary = "The Hammermill"
}
QuestInfoList[99005] = {
	Title = "Wanted: Elites",
	Description = {
		"The Bounty Board in Selvage pays for elite monsters. Defeat 5 elites anywhere in the Unmade, then return to the Bounty Board. It posts a new bounty every day."
	},
	Summary = "The Unmade"
}

-- Act 2 (npc/custom/act2_quests.txt)
QuestInfoList[90101] = {
	Title = "The Embalmer",
	Description = {
		"Something in the crypt below Sunscorch Flats keeps wrapping the dead and sending them out. Put one of each canopic jar on the altar north of the great hall. The Tomb Guardian comes first, and then the Embalmer. The Sheriff of Dunewatch gives you the first four jars. Defeat the Embalmer, then go back to the Sheriff."
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[90102] = {
	Title = "The Hive Regent",
	Description = {
		"The bugs of Chittering Canyon pour out of the Burrow. Go down to its second floor and defeat the Hive Regent, then return to the Sheriff of Dunewatch."
	},
	Summary = "The Burrow F2"
}
QuestInfoList[90103] = {
	Title = "Old Sawtooth",
	Description = {
		"A huge old alligator has taken the Mirage Oasis, and a water carrier never came back from it. Find where he fell, by the water's west side, to draw it out. Defeat it, then return to the Sheriff of Dunewatch."
	},
	Summary = "Mirage Oasis"
}
QuestInfoList[90104] = {
	Title = "The Sun King",
	Description = {
		"The Sun King is stirring in his sanctum beneath the Valley of Kings, through the three floors of the Sun King's Descent. Defeat him, then return to the Sheriff of Dunewatch."
	},
	Summary = "Sun King's Sanctum"
}
QuestInfoList[90201] = {
	Title = "The Rotheart",
	Description = {
		"Something has rotted in the great tree's roots below Vinehaven. Go down through the Rootdeep and defeat the Rotheart in the middle of its second level, then return to the Shaman of Vinehaven."
	},
	Summary = "The Rootdeep F2"
}
QuestInfoList[90202] = {
	Title = "Chief Ironhide",
	Description = {
		"The Ironhide tribe of the Deep Jungle follows a war chief of the same name. Feed their war fire at the jungle's south end to call him out. Defeat him, then return to the Shaman of Vinehaven."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[90203] = {
	Title = "Captain Saltbones",
	Description = {
		"Smugglers led by Captain Saltbones, who drowned years ago and kept sailing, have taken the cove at the west end of the Wreckers' Coast. Defeat him, then return to the Shaman of Vinehaven."
	},
	Summary = "Smugglers' Cove"
}
QuestInfoList[90204] = {
	Title = "The Drowned Tyrant",
	Description = {
		"The Drowned Tyrant has woken in the deepest hall of the temple on the Drowned Isle. Take the ferry from the Wreckers' Coast, go down through the temple and defeat him, then return to the Shaman of Vinehaven."
	},
	Summary = "Tyrant's Throne"
}
QuestInfoList[90301] = {
	Title = "The Headless Rider",
	Description = {
		"A headless rider haunts Gallows Heath, outside Lanternhold. Knock on the Great Barrow (98, 138), beat the Barrow King, and carry the head you find to the coffin on Execution Hill (312, 138). The rider can't be hurt until it's there. Defeat him, then return to the Lantern Warden of Lanternhold."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[90302] = {
	Title = "The Ash Bishop",
	Description = {
		"The bishop of the cathedral on the Nameless Shore still preaches to his dead congregation. Take the ferry from the Weeping Fields, go down to the crypt under the cathedral (F2) and defeat the Ash Bishop at the high altar, in the north. If he isn't there, sit down in the front pew (149, 226). Then return to the Lantern Warden of Lanternhold."
	},
	Summary = "Ashen Cathedral F2"
}
QuestInfoList[90303] = {
	Title = "The Emberlord",
	Description = {
		"The Emberlord feeds the fires below the Damned City. Go down into the Burning Deep from the city's first floor and defeat him at the bottom, then return to the Lantern Warden of Lanternhold."
	},
	Summary = "Burning Deep F2"
}
QuestInfoList[90304] = {
	Title = "The Pale King",
	Description = {
		"The Pale King rules the dead from his throne past the Damned City. Go through the city and defeat him on the Pale Throne, then return to the Lantern Warden of Lanternhold."
	},
	Summary = "Pale Throne"
}
QuestInfoList[90401] = {
	Title = "Stormwing",
	Description = {
		"A giant roc rules the skies over Cloudbreak Ridge, past Windscar Heights. Lift the egg from her eyrie on the ridge's high ground to call her down. Defeat her, then return to the Skyward Seer of Skyreach."
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[90402] = {
	Title = "Rimefang",
	Description = {
		"A frost beast guards the way up through Rimeholt, the ice caves north of Cloudbreak Ridge. Climb to the third floor and defeat Rimefang in its great hall, then return to the Skyward Seer of Skyreach."
	},
	Summary = "Rimeholt F3"
}
QuestInfoList[90403] = {
	Title = "The Elder Wyrm",
	Description = {
		"The oldest dragon on the mountain sleeps in the Wyrm's Roost, the cave below Cloudbreak Ridge. Go down to the second floor and defeat the Elder Wyrm, then return to the Skyward Seer of Skyreach."
	},
	Summary = "Wyrm's Roost F2"
}
QuestInfoList[90404] = {
	Title = "The Valkyrie Queen",
	Description = {
		"The Valkyrie Queen chooses the slain from her hall at the top of the mountain. Climb through Rimeholt and the Allfather's Temple, cross the Einherjar Forge and defeat her in the Hall of the Slain, then return to the Skyward Seer of Skyreach."
	},
	Summary = "Hall of the Slain"
}

-- The Christmas event (npc/custom/christmas.txt)
QuestInfoList[90501] = {
	Title = "The Stolen Presents",
	Description = {
		"Present Thieves have stolen the presents from Santa's sleigh and scattered into Lutie Snowfield, south of Lutie. Defeat 30 of them, then return to Santa Claus in Lutie."
	},
	Summary = "Lutie Snowfield"
}
QuestInfoList[90502] = {
	Title = "The Toy Factory",
	Description = {
		"Something has gone wrong in the Toy Factory, north of Lutie, and its Jacks-in-the-Box have come alive. Smash 20 of them, then return to Santa Claus in Lutie."
	},
	Summary = "Toy Factory"
}
QuestInfoList[90503] = {
	Title = "The Blizzard Knight",
	Description = {
		"The Blizzard Knight has ridden out of the Toy Factory and roams Lutie Snowfield. Defeat him, then return to Santa Claus in Lutie."
	},
	Summary = "Lutie Snowfield"
}
QuestInfoList[90504] = {
	Title = "Krampus",
	Description = {
		"Krampus is behind it all, and waits on the Toy Factory's second floor. Defeat him, then return to Santa Claus in Lutie."
	},
	Summary = "Toy Factory F2"
}

-- The Hatter's hats (npc/custom/hatter.txt)
QuestInfoList[96001] = {
	Title = "Hat: Baseball Cap",
	Description = {
		"The Hatter in any camp will sew you a Baseball Cap for 30 Animal Skin, 50 Fluff, 20 Cobweb and 20,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[96002] = {
	Title = "Hat: Bunny Band",
	Description = {
		"The Hatter in any camp will sew you a Bunny Band for 40 Fluff, 30 Stem, 20 Raccoon Leaf and 15,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96003] = {
	Title = "Hat: Kitty Band",
	Description = {
		"The Hatter in any camp will sew you a Kitty Band for 30 Monkey Tail, 30 Fluff, 20 Animal Skin and 15,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96004] = {
	Title = "Hat: Renown Detective's Cap",
	Description = {
		"The Hatter in any camp will sew you a Renown Detective's Cap for 30 Black Hair, 20 Decayed Nail, 30 Fabric and 40,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Haunted Woods"
}
QuestInfoList[96005] = {
	Title = "Hat: Cowboy Hat",
	Description = {
		"The Hatter in any camp will sew you a Cowboy Hat for 20 Horseshoe, 30 Scorpion Tail, 30 Snake Scale and 60,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96006] = {
	Title = "Hat: Panda Hat",
	Description = {
		"The Hatter in any camp will sew you a Panda Hat for 50 Tough Scalelike Stem, 20 Frill, 30 Sprout and 60,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96007] = {
	Title = "Hat: Wandering Minstrel Hat",
	Description = {
		"The Hatter in any camp will sew you a Wandering Minstrel Hat for 30 Fabric, 30 Frill, 20 Strider Plume and 80,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96008] = {
	Title = "Hat: Sakkat",
	Description = {
		"The Hatter in any camp will sew you a Sakkat for 40 Maneater Root, 10 Tengu Nose, 20 Broken Liquor Jar and 100,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96009] = {
	Title = "Hat: Pirate Bandana",
	Description = {
		"The Hatter in any camp will sew you a Pirate Bandana for 30 Skel-Bone, 30 Cyfar, 20 Broken Liquor Jar and 100,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96010] = {
	Title = "Hat: Romantic Leaf",
	Description = {
		"The Hatter in any camp will make you a Romantic Leaf for 5 Huge Leaf, 30 Soft Blade of Grass, 30 Stem and 60,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96011] = {
	Title = "Hat: Romantic Flower",
	Description = {
		"The Hatter in any camp will make you a Romantic Flower for 5 Singing Plant, 30 Maneater Blossom, 20 Hinalle Leaflet and 100,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96012] = {
	Title = "Hat: Evil Wing Ears",
	Description = {
		"The Hatter in any camp will make you a pair of Evil Wing Ears for 10 Little Evil Wing, 30 Little Evil Horn, 30 Bat Wing and 150,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96013] = {
	Title = "Hat: Angel Wing Ears",
	Description = {
		"The Hatter in any camp will make you a pair of Angel Wing Ears for 30 Harpy Feather, 20 Soft Feather, 3 Valhalla's Flower and 200,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96014] = {
	Title = "Hat: Spore Hat",
	Description = {
		"The Hatter in the Act 1 camp will make you a Spore Hat for 25 Poison Spore, 20 Spore Cap and 15,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96015] = {
	Title = "Hat: Bandit Beard",
	Description = {
		"The Hatter in the Act 1 camp will make you a Bandit Beard for 25 Wolf Claw, 15 Briar Silk and 15,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96016] = {
	Title = "Hat: Oxygen Mask",
	Description = {
		"The Hatter in the Act 1 camp will make you an Oxygen Mask for 40 Poison Spore, 40 Sticky Mucus, 25 Brood Chitin and 25,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96017] = {
	Title = "Hat: Foxtail",
	Description = {
		"The Hatter in the Act 1 camp will make you a Foxtail for 40 Nine Tails, 25 Foxfire Ember and 30,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96018] = {
	Title = "Hat: Moon Eyepatch",
	Description = {
		"The Hatter in the Act 1 camp will make you a Moon Eyepatch for 30 Moonstone Chip, 30 Mourning Veil, 30 Tarnished Silver and 35,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96019] = {
	Title = "Hat: Dark Pumpkin-head",
	Description = {
		"The Hatter in the Act 1 camp will make you a Dark Pumpkin-head for 60 Pumpkin Lantern, 40 Jack o' Pumpkin, 60 Cursed Bark, 2 Silver Key and 50,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96020] = {
	Title = "Hat: Kitsune Mask",
	Description = {
		"The Hatter in the Act 1 camp will make you a Kitsune Mask for 80 Nine Tails, 50 Foxfire Ember, 50 Lacquer Shard, 5 Elunium and 60,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96021] = {
	Title = "Hat: Angled Glasses",
	Description = {
		"The Hatter in the Act 2 camp will make you a pair of Angled Glasses for 25 Glass Barb, 20 Grit and 40,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96022] = {
	Title = "Hat: Sombrero",
	Description = {
		"The Hatter in the Act 2 camp will make you a Sombrero for 30 Grit, 20 Whirlwind Grit and 50,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96023] = {
	Title = "Hat: Elven Sunglasses",
	Description = {
		"The Hatter in the Act 2 camp will make you a pair of Elven Sunglasses for 30 Sunscale Plate, 25 Mirage Frost, 30 Frill and 60,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96024] = {
	Title = "Hat: Welding Mask",
	Description = {
		"The Hatter in the Act 2 camp will make you a Welding Mask for 30 Gilt Rivet, 30 Metal Fragment, 25 Brimstone Lump and 80,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96025] = {
	Title = "Hat: White Snake Hat",
	Description = {
		"The Hatter in the Act 2 camp will make you a White Snake Hat for 40 Snake Scale, 30 Viper Fang, 30 Scorpion Tail and 70,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96026] = {
	Title = "Hat: Anubis Helm",
	Description = {
		"The Hatter in the Act 2 camp will make you an Anubis Helm for 30 Grave Linen, 40 Rotten Bandage, 20 Obelisk Shard and 80,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96027] = {
	Title = "Hat: Crown of Ancient Queen",
	Description = {
		"The Hatter in the Act 2 camp will make you a Crown of Ancient Queen for 60 Golden Hair, 50 Obelisk Shard, 40 Shining Scale, 2 Broken Pharaoh Emblem and 120,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96028] = {
	Title = "Hat: Assassin Mask",
	Description = {
		"The Hatter in the Act 2 camp will make you an Assassin Mask for 60 Scorpion Tail, 50 Viper Fang, 30 Brute Horn, 2 Great Nature and 120,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96029] = {
	Title = "Hat: Fish In Mouth",
	Description = {
		"The Hatter in the Act 3 camp will make you a Fish In Mouth for 30 Fin, 15 Gill, 20 Pike Fang and 70,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96030] = {
	Title = "Hat: Sea-Otter Hat",
	Description = {
		"The Hatter in the Act 3 camp will make you a Sea-Otter Hat for 30 Sea-Otter Fur, 30 Clam Shell and 80,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96031] = {
	Title = "Hat: Pirate Dagger",
	Description = {
		"The Hatter in the Act 3 camp will make you a Pirate Dagger for 30 Brigan, 30 Skel-Bone and 80,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96032] = {
	Title = "Hat: Frog Hat",
	Description = {
		"The Hatter in the Act 3 camp will make you a Frog Hat for 40 Scale Shell, 40 Sticky Mucus, 25 Jungle Venom and 110,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96033] = {
	Title = "Hat: Indian Headband",
	Description = {
		"The Hatter in the Act 3 camp will make you an Indian Headband for 40 Feather of Birds, 20 Shoulder Protector, 20 Elastic Band and 110,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96034] = {
	Title = "Hat: Scuba Gear",
	Description = {
		"The Hatter in the Act 3 camp will make you Scuba Gear for 30 Abyssal Brine, 15 Coral Reef, 30 Clam Shell and 120,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96035] = {
	Title = "Hat: Lion Mask",
	Description = {
		"The Hatter in the Act 3 camp will make you a Lion Mask for 30 Smoldering Fur, 40 Claw of Monkey, 30 Black Bear Skin and 130,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96036] = {
	Title = "Hat: Ship Captain Hat",
	Description = {
		"The Hatter in the Act 3 camp will make you a Ship Captain Hat for 60 Lantern Soot, 50 Blasting Powder, 50 Kraken Ink, 5 Elunium and 180,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96037] = {
	Title = "Hat: Chatty Parrot",
	Description = {
		"The Hatter in the Act 3 camp will make you a Chatty Parrot for 80 Feather of Birds, 50 Brigan, 3 Pearl and 180,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96038] = {
	Title = "Hat: Cyclop's Eye",
	Description = {
		"The Hatter in the Act 3 camp will make you a Cyclop's Eye for 40 Ancient Lips, 20 Crystalized Teardrop, 50 Abyssal Brine, 3 Mystic Frozen and 200,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96039] = {
	Title = "Hat: Candle",
	Description = {
		"The Hatter in the Act 4 camp will make you a Candle for 30 Lantern Wick, 30 Votive Ash and 120,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96040] = {
	Title = "Hat: Raven Cap",
	Description = {
		"The Hatter in the Act 4 camp will make you a Raven Cap for 30 Black Crepe, 30 Decomposed Rope and 120,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96041] = {
	Title = "Hat: Skull Hood",
	Description = {
		"The Hatter in the Act 4 camp will make you a Skull Hood for 30 Skull, 30 Clattering Skull and 130,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96042] = {
	Title = "Hat: Blank Eyes",
	Description = {
		"The Hatter in the Act 4 camp will make you a pair of Blank Eyes for 30 Grief Mote, 30 Old White Cloth, 25 River Mist and 160,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96043] = {
	Title = "Hat: Blinker",
	Description = {
		"The Hatter in the Act 4 camp will make you a Blinker for 30 Black Crepe, 30 Sea Glass, 20 Old White Cloth and 160,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96044] = {
	Title = "Hat: Hockey Mask",
	Description = {
		"The Hatter in the Act 4 camp will make you a Hockey Mask for 30 White Mask, 25 Cleaver Shard, 15 Rusty Kitchen Knife and 170,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96045] = {
	Title = "Hat: Decorative Golden Bell",
	Description = {
		"The Hatter in the Act 4 camp will make you a Decorative Golden Bell for 40 Bell Bronze, 30 Votive Ash, 20 Memento and 170,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96046] = {
	Title = "Hat: Whisper Mask",
	Description = {
		"The Hatter in the Act 4 camp will make you a Whisper Mask for 40 Ectoplasm, 30 Lantern Wick, 25 Widow's Lace and 190,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96047] = {
	Title = "Hat: Deviruchi Hat",
	Description = {
		"The Hatter in the Act 4 camp will make you a Deviruchi Hat for 60 Little Evil Horn, 50 Little Evil Wing, 50 Hellfire Fang, 5 Oridecon and 260,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96048] = {
	Title = "Hat: Zealotus Mask",
	Description = {
		"The Hatter in the Act 4 camp will make you a Zealotus Mask for 60 Hexed Soulstone, 50 Red Muffler, 50 Fabric, 2 Skirt of Virgin and 260,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96049] = {
	Title = "Hat: Close Helmet",
	Description = {
		"The Hatter in the Act 4 camp will make you a Close Helmet for 60 Helm of Dullahan, 50 Armor Piece of Dullahan, 50 Sellsword Rivet, 2 2carat Diamond and 280,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96050] = {
	Title = "Hat: Winter Hat",
	Description = {
		"The Hatter in the Act 5 camp will make you a Winter Hat for 30 Rime Splinter, 30 Winter Tear and 180,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96051] = {
	Title = "Hat: Shafka",
	Description = {
		"The Hatter in the Act 5 camp will make you a Shafka for 30 Tusk Sliver, 30 Antelope Skin and 190,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96052] = {
	Title = "Hat: Angel Spirit",
	Description = {
		"The Hatter in the Act 5 camp will make you an Angel Spirit for 20 Soft Feather, 30 Herald's Plume and 200,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96053] = {
	Title = "Hat: Ice Wing Ear",
	Description = {
		"The Hatter in the Act 5 camp will make you an Ice Wing Ear for 40 Rime Splinter, 40 Ice Cubic, 25 Winter Tear and 240,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96054] = {
	Title = "Hat: Dark Blinder",
	Description = {
		"The Hatter in the Act 5 camp will make you a Dark Blinder for 30 Fallen Memory, 30 Rune of Darkness, 25 Venom Pouch and 250,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96055] = {
	Title = "Hat: Odin Mask",
	Description = {
		"The Hatter in the Act 5 camp will make you an Odin Mask for 40 Rune of Darkness, 30 Greedwolf Fang, 25 Stormquill and 260,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96056] = {
	Title = "Hat: Wandering Wolf Helm",
	Description = {
		"The Hatter in the Act 5 camp will make you a Wandering Wolf Helm for 40 Greedwolf Fang, 20 Bloody Rune, 30 Antelope Horn and 260,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96057] = {
	Title = "Hat: Dark Randgris Helm",
	Description = {
		"The Hatter in the Act 5 camp will make you a Dark Randgris Helm for 30 Runeblade Shard, 30 Herald's Plume, 30 Forge Slag and 280,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96058] = {
	Title = "Hat: Valkyrie Helm",
	Description = {
		"The Hatter in the Act 5 camp will make you a Valkyrie Helm for 60 Herald's Plume, 50 Runeblade Shard, 50 Forge Heartcoal, 3 Valhalla's Flower and 380,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96059] = {
	Title = "Hat: Helm of Dragon",
	Description = {
		"The Hatter in the Act 5 camp will make you a Helm of Dragon for 80 Dragon Scale, 60 Hatchling Tooth, 50 Goldscale Pearl, 5 Tyrant Scale and 400,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96060] = {
	Title = "Hat: Valkyrie Circlet",
	Description = {
		"The Hatter in the Act 5 camp will make you a Valkyrie Circlet for 15 Crystal Mirror, 50 Winter Tear, 50 Fallen Memory, 2 Frozen Rose and 420,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96061] = {
	Title = "Hat: Camp Fire Hat",
	Description = {
		"The Hatter in the Act 1 camp will make you a Camp Fire Hat for 40 Forge Heartcoal, 30 Smoldering Hide, 30 Kindled Wing and 300,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96062] = {
	Title = "Hat: Desert Prince",
	Description = {
		"The Hatter in the Act 2 camp will make you a Desert Prince for 40 Fused Glass, 30 Storm Shard, 30 Glassheart Ember and 300,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 2"
}
QuestInfoList[96063] = {
	Title = "Hat: Nurse Cap",
	Description = {
		"The Hatter in the Act 1 camp will make you a Nurse Cap for 8 Bangungot Doll, 30 Ancient Grudge, 2 Piece of Bangungot's Spirit and 300,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 1"
}
QuestInfoList[96064] = {
	Title = "Hat: Octopus Hat",
	Description = {
		"The Hatter in the Act 3 camp will make you an Octopus Hat for 40 Rotmire Peat, 30 Stormtide Pearl, 30 Tidestone and 300,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 3"
}
QuestInfoList[96065] = {
	Title = "Hat: Valkyrie Feather Band",
	Description = {
		"The Hatter in the Act 4 camp will make you a Valkyrie Feather Band for 40 Oath-Rust, 40 Restless Marrow, 30 Chooser's Feather and 300,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 4"
}
QuestInfoList[96066] = {
	Title = "Hat: Gossip Raven",
	Description = {
		"The Hatter in the Act 5 camp will make you a Gossip Raven for 40 Everfrost Splinter, 20 Updraft Feather, 20 Storm Barley, 20 Bronze Nail, 20 Star Ash and 350,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[96075] = {
	Title = "Hat: Time Keeper Hat",
	Description = {
		"The Hatter in Selvage will make you a Time Keeper Hat for 40 Clock Tooth, 40 Wound Spring, 3 Stray Second and 800,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Standstill"
}
QuestInfoList[96076] = {
	Title = "Hat: Teacup Hat",
	Description = {
		"The Hatter in Selvage will make you a Teacup Hat for 60 Biscuit Crumb, 60 Dried Ink, 5 Rosette and 850,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Vacancy"
}
QuestInfoList[96077] = {
	Title = "Hat: Linguistic Book Hat",
	Description = {
		"The Hatter in Selvage will make you a Linguistic Book Hat for 120 Index Card, 5 Red Tape and 900,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Vacancy"
}
QuestInfoList[96078] = {
	Title = "Hat: Drooping Bunny",
	Description = {
		"The Hatter in Selvage will make you a Drooping Bunny for 120 Ball of Lint, 5 Darning Egg and 950,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Vacancy"
}
QuestInfoList[96079] = {
	Title = "Hat: Black Veil",
	Description = {
		"The Hatter in Selvage will make you a Black Veil for 120 Returned Letter, 5 Wax Seal and 1,000,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Vacancy"
}
QuestInfoList[96081] = {
	Title = "Hat: Straw Hat",
	Description = {
		"The Hatter in Selvage will make you a Straw Hat for 120 Scrap of Dusk, 5 Gilt Feather and 1,100,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[96085] = {
	Title = "Hat: Star Hat",
	Description = {
		"The Hatter in Selvage will make you a Star Hat for 120 Last Straw, 5 Epilogue and 1,300,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[96084] = {
	Title = "Hat: Kettle Hat",
	Description = {
		"The Hatter in Selvage will make you a Kettle Hat for 120 Unfinished Nail, 5 Odd Bit and 1,250,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[96083] = {
	Title = "Hat: Mini Tree",
	Description = {
		"The Hatter in Selvage will make you a Mini Tree for 120 Painted Splinter, 5 Mouser's Bell and 1,200,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[96082] = {
	Title = "Hat: Kerchief",
	Description = {
		"The Hatter in Selvage will make you a Kerchief for 120 Bolted Flour, 5 Worn Spindle and 1,150,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[96080] = {
	Title = "Hat: Little Feather Hat",
	Description = {
		"The Hatter in Selvage will make you a Little Feather Hat for 120 Folded Ballot, 5 Gavel and 1,050,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Vacancy"
}
QuestInfoList[96074] = {
	Title = "Hat: Cake Hat",
	Description = {
		"The Hatter in Selvage will make you a Cake Hat for 40 Drop of Silver, 40 Drop of Gold, 3 Unused Birthday and 750,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Standstill"
}
QuestInfoList[96073] = {
	Title = "Hat: Cow Hat",
	Description = {
		"The Hatter in Selvage will make you a Cow Hat for 40 Hanging Timber, 40 Star Cinder, 3 Double Footprint and 700,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Standstill"
}
QuestInfoList[96072] = {
	Title = "Hat: Party Hat",
	Description = {
		"The Hatter in Selvage will make you a Party Hat for 40 Minute Dust, 40 Paper Lantern, 3 Last Spark and 650,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Standstill"
}
QuestInfoList[96071] = {
	Title = "Hat: Sailor Hat",
	Description = {
		"The Hatter in Selvage will make you a Sailor Hat for 40 Still Water, 40 Scrap of Sail, 40 Held Foam, 3 Piece of Shore and 600,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Standstill"
}
QuestInfoList[96070] = {
	Title = "Hat: Well-Chewed Pencil",
	Description = {
		"The Hatter in Selvage will make you a Well-Chewed Pencil for 60 Root Bulb, 10 Fair Page, 2 Chipped Tooth and 550,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Unmade"
}
QuestInfoList[96069] = {
	Title = "Hat: Safety Helmet",
	Description = {
		"The Hatter in Selvage will make you a Safety Helmet for 40 Cut Stone, 40 Loose Nail, 3 Plumb Bob and 500,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Unmade"
}
QuestInfoList[96068] = {
	Title = "Hat: Umbrella Hat",
	Description = {
		"The Hatter in Selvage will make you an Umbrella Hat for 40 Bead of Noon, 40 Bead of Dusk, 3 Half a Shadow and 450,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "The Unmade"
}
QuestInfoList[96067] = {
	Title = "Hat: Small Loud Heart",
	Description = {
		"The Hatter in the Act 5 camp will make you a Small Loud Heart for 30 Cold Rivet, 30 Frayed Banner, 40 Heart Slag, 5 Spare Part, 5 Shared Cup, 5 Severed Link and 400,000 zeny. Type @hats to see how much of each you have."
	},
	Summary = "Act 5"
}
QuestInfoList[97001] = {
	Title = "Notes: The Gardener's Journal",
	Description = {
		"What the old gardener wrote about his monster.",
		"First year. I've put it by the pond, in the sun, where it can keep its feet wet. Nothing else would grow there. There's an old wall under that bed, and you can't get a spade in for the stones. It likes it. It likes it very much.",
		"Fourth year. As tall as the wall now. I give it what I'm having.",
		"Eleventh year. It only wakes when all the others are in flower. I think it's jealous. I think I'll stop planting the others."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[97002] = {
	Title = "Notes: The Maker's Marks",
	Description = {
		"What the smiths cut into the walls of Forgefall Crater's cold vents.",
		"On the rack, in order: Sten, Egil, Ragnar, Halvard.",
		"First on the rack. Finished. Sent up. Broke his sword on the first day.",
		"Second on the rack. Finished. Sent up, came back, finished again. Third one cracked in the water. Melted down.",
		"Last on the rack. Chest, head and one arm. She says hurry. I say you can't hurry an arm."
	},
	Summary = "Forgefall Crater"
}
QuestInfoList[97003] = {
	Title = "Notes: The Hymn Stones",
	Description = {
		"What the three hymn stones say. The reliquary is in the Tyrant's Throne.",
		"Before all things the Tide, that carried the faithful to the isle and will carry them home.",
		"After the Tide the Salt, that keeps what the sea gives, as the shore comes after the wave.",
		"Last of all the Silence, when the singing ends. Speak the three below the throne, each in its place."
	},
	Summary = "Drowned Temple"
}
QuestInfoList[97004] = {
	Title = "Notes: The Epitaphs",
	Description = {
		"What the three epitaphs say. The nameless tomb is in the Pale Throne.",
		"Here lies the queen of the first king, who wore the sun on his brow. His name began as the dawn begins: AU.",
		"Here lies his son, who died before him. His father's name went on as the river runs back to the sea: RE.",
		"Here lies his last servant. The king's name ended, as everything here ends, in a long sigh: LIAN."
	},
	Summary = "Damned City"
}
QuestInfoList[97005] = {
	Title = "Notes: The Rune Tablets",
	Description = {
		"What the three rune tablets say. The hoard is in the Hall of the Slain.",
		"The Allfather wanted wisdom more than sight, so he gave an eye for a drink from the well of knowing.",
		"He hung nine nights on the windswept tree, wounded by his own spear, and came down knowing the runes.",
		"At the end of all things he will ride out against the great wolf, and the wolf will swallow him."
	},
	Summary = "Hall of the Slain"
}
QuestInfoList[97006] = {
	Title = "Notes: The Dead Trees",
	Description = {
		"What the three trees near Tansy in the Hangman's Grove look like: first the one southwest of her, then the one by the water in the south, then the one just east.",
		"Good straight branches, all bare. Around the thickest one the bark's been worn away in a ring, as smooth as a banister.",
		"An iron number is nailed to the trunk: 17. Ivy has grown over the nail, but not over the number.",
		"The branches are crooked, and there's a nest in every fork. Some of them must be older than you are. Nobody's ever disturbed them."
	},
	Summary = "Hangman's Grove"
}
QuestInfoList[97065] = {
	Title = "Where Next: Emberfall",
	Description = {
		"When the Valkyrie Queen fell, a burning piece of her forge came down in Act 1. Scout Ylva waits by the scorched trail in the northwest corner of Greenwood Road, the field outside Hunter's Rest. The trail leads to Emberfall, for third classes from level 105 to 112."
	},
	Summary = "Greenwood Road"
}
QuestInfoList[97066] = {
	Title = "Where Next: The Unmade",
	Description = {
		"Nib has found a second hole in the Forge's Heart, and this one goes outside. Talk to her at the south end, near the way in. It leads to Selvage and the Unmade, for fourth classes from level 200 to 215."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[97067] = {
	Title = "Outward: What Touches Them First",
	Description = {
		"Embla: \"It hardens against the first thing that touches it. RES is against weapons, MRES against magic. Everything out here has a little of both, about a sixth off your damage. Touch it first, and it's a third. If something that isn't you gets there first, it stays soft: no RES, no MRES, and you learn a bit more from it. There are three ways: root snares, gravel, and Halfhatches, when they pop.\""
	},
	Summary = "Selvage"
}
QuestInfoList[97068] = {
	Title = "Dan: The First Stone",
	Description = {
		"By day: \"Here the day lies down, and it isn't\". At dusk: \"sorry to be going.\""
	},
	Summary = "The Two Vales"
}
QuestInfoList[97069] = {
	Title = "Dan: The Second Stone",
	Description = {
		"By day: \"What one hand puts away\". At dusk: \"the other will look for.\""
	},
	Summary = "The Two Vales"
}
QuestInfoList[97070] = {
	Title = "Dan: The Third Stone",
	Description = {
		"By day: \"Halfdan made this road, as far as\". At dusk: \"he could see it.\""
	},
	Summary = "The Two Vales"
}
QuestInfoList[97071] = {
	Title = "Half: Four Things",
	Description = {
		"A lamp on a hook. It's been trimmed and filled, and the glass is clean. It's never dark here. A door, leaning on a rock. There are two names scratched on it. One says HALF. The other one's lower down, and neater, and somebody has painted over it from this side. A glove, folded up small. It's for the left hand. A letter, in Half's handwriting: \"To whoever keeps moving my chair back. Thank you. I never remember where I\" And there it stops."
	},
	Summary = "The Day Vale"
}
QuestInfoList[97072] = {
	Title = "The Eraser: Five Notes",
	Description = {
		"The notes at the bottom of the piles in First Drafts, in order, counterclockwise from the southeast. Southeast: \"Another bad one. I put it on the floor, and it was gone in the morning. How very handy.\" East: \"It only takes what I've crossed out. I've been leaving a bit extra. It looks hungry.\" North: \"It's bigger. I don't think I'll make one of those again.\" West: \"I've finished! It's all done, and it's good. I've nothing left to throw away. I'd better tell it.\" Southwest: \"I didn't tell it.\" Margin wants to know what is doing the eating, and why."
	},
	Summary = "First Drafts"
}
QuestInfoList[97073] = {
	Title = "Bottles in the Air: The First Letter",
	Description = {
		"\"To anybody. The way out is shut. I can get my arm through, so I can throw. When you throw something out there it goes a long way, and then it stops, and I can see it from the window.\" \"I threw the next one at the whale. I think I got him behind the ear. Sorry, whale. L.\""
	},
	Summary = "The Standing Sea"
}
QuestInfoList[97074] = {
	Title = "Bottles in the Air: The Second Letter",
	Description = {
		"\"To anybody. I've counted everybody in town. It's a hundred and six, and the dog. Nobody's blinked. I know, because I've watched.\" \"I threw one down the big hole in the water, to see how deep it is. It didn't get to the bottom. It's on its way. L.\""
	},
	Summary = "The Standing Sea"
}
QuestInfoList[97075] = {
	Title = "Bottles in the Air: The Third Letter",
	Description = {
		"\"To anybody. It might be my birthday. I lit every lamp in the street at the same time, and I had a bun. The buns don't run out. That's one good thing.\" \"I threw one at the lightning. I thought it might start it off again. It didn't. L.\""
	},
	Summary = "The Standing Sea"
}
QuestInfoList[97076] = {
	Title = "Bottles in the Air: The Fourth Letter",
	Description = {
		"\"To anybody. There's a ship. The captain's looking straight at us. If she'd been a bit quicker, she'd have been home, and there'd be two of us. Or a hundred and eight.\" \"So I wrote to her. It took eleven tries, but it's on her deck now, right up at the front. L.\""
	},
	Summary = "The Standing Sea"
}
QuestInfoList[97077] = {
	Title = "Bottles in the Air: The Fifth Letter",
	Description = {
		"\"To the captain. I hope you don't mind. There's one bottle left, and I want everybody to see it.\" \"I've been climbing up inside the wave. There's a crack, at the very top, in the middle, where it's highest. I'm going to push it through. L.\""
	},
	Summary = "The Standing Sea"
}
QuestInfoList[97078] = {
	Title = "In What Order?: The Hen",
	Description = {
		"A hen, on her nest behind the farmhouse. She has just put her head up. One side of her is so bright that you can count the feathers, and the other side's still asleep. Under her, nothing has moved. Every straw lies where she put it."
	},
	Summary = "The Splash"
}
QuestInfoList[97079] = {
	Title = "In What Order?: The Bucket",
	Description = {
		"A bucket, a foot above the well it stood on, and the water, a foot above the bucket. The ground jumped, and they did too. The light throws the shadow of a scarecrow across the grass, all the way from the field. It has its hat on."
	},
	Summary = "The Splash"
}
QuestInfoList[97080] = {
	Title = "In What Order?: The Straw Hat",
	Description = {
		"A straw hat, on its side, at the height of your head. The wind has it, and it isn't giving it back. Across the fields you can see the cottage, with the evening in its windows. In all of them."
	},
	Summary = "The Splash"
}
QuestInfoList[97081] = {
	Title = "In What Order?: The Window",
	Description = {
		"The cottage's back window, on its way into the kitchen, in about ninety pieces. The wind's right behind it. Each piece has a bit of the meadow in it, and one of them has a cow. She's standing in the grass, on all four feet."
	},
	Summary = "The Splash"
}
QuestInfoList[97082] = {
	Title = "In What Order?: The Cow",
	Description = {
		"A cow, forty feet up, on the piece of meadow she was standing on. She was watching the star when the ground came up, and she still is, so you look where she's looking. There's a streak of light over the crater, and it's going up. It landed, and it bounced."
	},
	Summary = "The Splash"
}
QuestInfoList[97083] = {
	Title = "In What Order?: The Two Rings",
	Description = {
		"Dust, hanging over the crater in a ring as wide as a field. Inside it there's another ring, half as wide, and the light's still in it. Two stones make two rings. But there's only one hole."
	},
	Summary = "The Splash"
}
QuestInfoList[97084] = {
	Title = "Older Than the Town: The Man with the Ladder",
	Description = {
		"There was a man on the quay. He had a ladder under his arm, and paint on his cuffs, and he wasn't looking at the light. He was looking at a little girl with a lamp. And he said, quite quietly, \"Not yet.\""
	},
	Summary = "The Backwater"
}
QuestInfoList[97085] = {
	Title = "Older Than the Town: The Wave",
	Description = {
		"The big one stands up, and then it lies down! It goes all the way up the quay, as far as the lady who points, and then it's tired. And then it goes home, and it takes everything with it that isn't holding on."
	},
	Summary = "The Backwater"
}
QuestInfoList[97086] = {
	Title = "The Clock: The Wet Sky",
	Description = {
		"A part of it is still wet. Somebody was painting the night, and he had gotten as far as the star. There's a thumbprint where it comes out."
	},
	Summary = "The Last Second"
}
QuestInfoList[97087] = {
	Title = "The Clock: Page Two",
	Description = {
		"In the corner it says TARRY. DRAFT 1. PAGE 2. Under that is one line, and it has been rubbed out so many times that the paper has gone thin. \"The wave comes up as far as\""
	},
	Summary = "The Last Second"
}
QuestInfoList[97088] = {
	Title = "The Clock: The Pencil",
	Description = {
		"He didn't wreck the clock. He put his pencil in it, the way you'd put a finger in a book."
	},
	Summary = "The Last Second"
}
QuestInfoList[97089] = {
	Title = "Three Signatures: Nodd's Candle",
	Description = {
		"A follower who can't stop yawning: Nodd hasn't slept since he got here, and falling asleep is all he does. He sits down, his head goes, and then there's that candle."
	},
	Summary = "The Long Desk"
}
QuestInfoList[97090] = {
	Title = "Three Signatures: Nodd's Shade",
	Description = {
		"A follower with sore arms: they stand on one side of Nodd till noon and on the other after that, to keep the light off his face."
	},
	Summary = "The Long Desk"
}
QuestInfoList[97091] = {
	Title = "Three Signatures: Ajar's Visitors",
	Description = {
		"A follower in a scarf: in all his life, Ajar has never been alone in a room."
	},
	Summary = "The Long Desk"
}
QuestInfoList[97092] = {
	Title = "Three Signatures: Ajar's Evening",
	Description = {
		"A follower with a latch: they found Ajar holding a door shut one night, with both hands. It wouldn't stay, he said."
	},
	Summary = "The Long Desk"
}
QuestInfoList[97093] = {
	Title = "Three Signatures: Tally's Sewing",
	Description = {
		"A follower with one glove: Tally has something shiny on her left thumb. When she sewed, she pricked the right one, and she looked at it for the rest of the day."
	},
	Summary = "The Long Desk"
}
QuestInfoList[97094] = {
	Title = "Three Signatures: Tally's Question",
	Description = {
		"A follower with one boot: Tally asks if they've seen the other one. The other what? She puts her hand behind her back."
	},
	Summary = "The Long Desk"
}
QuestInfoList[97095] = {
	Title = "Proof of Existence: The Tailor",
	Description = {
		"Hem, the tailor: she cut that button for a red winter coat, for a girl. A week later the girl was back without it. She'd been crying since the schoolhouse. Hem cut a second one out of the same piece, for a big gentleman. He lost his, too, and he came back eleven times to ask if it had turned up."
	},
	Summary = "Folio"
}
QuestInfoList[97096] = {
	Title = "Proof of Existence: The School",
	Description = {
		"Quarter To, at the school: the button was gone in the middle of sums. The girl put up her hand, and then all thirty-one of them were on their knees, looking for it and saying \"please.\" The sweeper found it that night."
	},
	Summary = "Folio"
}
QuestInfoList[97097] = {
	Title = "Proof of Existence: The Lost and Found",
	Description = {
		"Ticket, at the lost and found: the girl with the red coat came in every week to ask for it, for fifty-one years. It was on shelf nine. She said it looked like a button."
	},
	Summary = "Folio"
}
QuestInfoList[97098] = {
	Title = "Proof of Existence: The Lullaby",
	Description = {
		"Hush, at the night light: it's a cloth rabbit's eye now. The girl with the red coat had gone gray by then, and she made up a song about it for her granddaughter, with a second verse. \"Button, button, who looked for you?\" And the child says, \"Me!\""
	},
	Summary = "Folio"
}
QuestInfoList[97099] = {
	Title = "The Other Sock: Finders",
	Description = {
		"Finders finds things that are lost. If something isn't lost, she says, then she can't have found it. So she hasn't."
	},
	Summary = "Underfoot"
}
QuestInfoList[97100] = {
	Title = "The Other Sock: Keepers",
	Description = {
		"Keepers is keeping his mouth shut. He looked to the south while he did it. It's warmer there than at the Landing, is all he's saying."
	},
	Summary = "Underfoot"
}
QuestInfoList[97101] = {
	Title = "The Other Sock: Fidget",
	Description = {
		"Fidget asks where you'd go if you'd been half of something all your life, and you wanted to be the only one in there. If you were a sock."
	},
	Summary = "Underfoot"
}
QuestInfoList[97102] = {
	Title = "The Other Sock: Found",
	Description = {
		"It's in the toe of the slipper, in the southwest. It walked there. It says that Weepers kept it warm for years, and that you can tell her so, or tell her that you didn't find it. Whichever's kinder."
	},
	Summary = "Underfoot"
}
QuestInfoList[97103] = {
	Title = "Five Wills: The horse",
	Description = {
		"LAST WILL. It ends: 'I was always better at making friends with animals. Don't sell the saddle. It isn't paid for.'"
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97104] = {
	Title = "Five Wills: The raven",
	Description = {
		"LAST WILL (NEW). It ends: 'Nobody was better at making things up. If you've heard anything else about the eye, it isn't true.'"
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97105] = {
	Title = "Five Wills: The wolf",
	Description = {
		"LAST WILL (FINAL). It ends: 'I was better at making promises than at keeping them. The other end of the leash isn't mine.'"
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97106] = {
	Title = "Five Wills: The tree",
	Description = {
		"LAST WILL (SIGNED). It ends: 'I was better at making things than at sharing them. Whatever is left over, it isn't mine anymore.' And then a signature, across the whole page."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97107] = {
	Title = "Five Wills: The hammer",
	Description = {
		"Nothing on the front. It ends: 'Gone back to the anvil. I was better at making things than at telling them what to do. The page is blank because it isn't mine.'"
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97108] = {
	Title = "Five Wills: The blotter",
	Description = {
		"The ends of his last lines, the wrong way around: 'sgniht gnikam ta retteb...' and '.enim t'nsi ti...' There's a third line that somebody has smudged, and nothing under it."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97109] = {
	Title = "Who's Who: Grandmother Ash",
	Description = {
		"Grandmother Ash. In every picture there's somebody right next to her on both sides. She saw to that."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97110] = {
	Title = "Who's Who: Stig",
	Description = {
		"Stig. Next to the one we don't talk about. He held the scissors, and he's never said a word about it."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97111] = {
	Title = "Who's Who: Signe",
	Description = {
		"Signe. At the end, on the right, so that nobody would have to stand behind her."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97112] = {
	Title = "Who's Who: Gunnar",
	Description = {
		"Gunnar. Right next to Grandmother, the whole afternoon. They didn't speak. He'd borrowed the cap."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97113] = {
	Title = "Who's Who: Odd",
	Description = {
		"Odd. As far from Signe as he could get. It was about the boat."
	},
	Summary = "The Bottom Drawer"
}
QuestInfoList[97114] = {
	Title = "Counting Heads: Mona",
	Description = {
		"Wants not one sound before noon. The Bell is the trouble: pull her bed sock over it. Can't stand Thora cracking forty nuts at sunup, or Sunna being rung in with twelve strokes."
	},
	Summary = "The Inkwell"
}
QuestInfoList[97115] = {
	Title = "Counting Heads: Tyra",
	Description = {
		"Wants three crooked benches measured, so that they can be nailed down straight. There's one hammer, the Sergeants have it as evidence, and it's to stay there until she needs it. So nobody is to give it back to somebody who cracks nuts with it."
	},
	Summary = "The Inkwell"
}
QuestInfoList[97116] = {
	Title = "Counting Heads: Oda",
	Description = {
		"Wants to know what's behind the two doors, Aye's in the east and Nay's in the west. Put your ear to both. Friga has the keys, and says it's nobody's business."
	},
	Summary = "The Inkwell"
}
QuestInfoList[97117] = {
	Title = "Counting Heads: Thora",
	Description = {
		"Wants her nut hammer back. The Sergeants-at-Arms have it as evidence, and it falls out when you've beaten three of them. She cracks her nuts at sunup, no matter who's asleep. Tyra wants the same hammer for her benches."
	},
	Summary = "The Inkwell"
}
QuestInfoList[97118] = {
	Title = "Counting Heads: Friga",
	Description = {
		"Wants four lanterns lit on the north side, so that everybody finds their way home when Friday's dance is over. A dance has to stop, and somebody should tell Sunna. And nobody is to listen at the doors."
	},
	Summary = "The Inkwell"
}
QuestInfoList[97119] = {
	Title = "Counting Heads: Lauga",
	Description = {
		"Wants four socks back that have blown off her lines. She doesn't mind what the others want."
	},
	Summary = "The Inkwell"
}
QuestInfoList[97120] = {
	Title = "Counting Heads: Sunna",
	Description = {
		"Wants it to go on being Sunday: a slip put up at the Board, and then ten of the Nays beaten. And when the sun comes up, the Bell is to be rung, loud, and everybody goes on dancing, and nobody goes home."
	},
	Summary = "The Inkwell"
}
QuestInfoList[90622] = {
	Title = "Your Name Here",
	Description = {
		"Window 2, in the middle of Folio, has a folder about you with one blank page in it. Take the page to Burin, next to the page on the wall in the west of Selvage. He cuts a keystone into it: one of two rules made for your class. Then beat 40 monsters on the Vacancy's maps with it: the Long Desk, Folio, Underfoot, the Bottom Drawer or the Inkwell. Only what you strike down yourself counts. Then take the page back to Window 2. Once the quest is done, you can change the keystone for free at any time."
	},
	Summary = "Folio"
}
QuestInfoList[97121] = {
	Title = "No Such Address: Bettany",
	Description = {
		"An Allfather? No. There's only Harbard, at the smithy, who has nobody. He never comes for his bread: she leaves it on his sill, where it's dark. Her shadow has a rolling pin under one arm. So does she."
	},
	Summary = "Evenfall"
}
QuestInfoList[97122] = {
	Title = "No Such Address: Mossop",
	Description = {
		"Harbard can't abide a squeak. The one time Mossop let the weathercock go dry, Harbard was out in the road in the sun, in his apron. So Mossop oils it every evening. Mossop's shadow has a little can in its hand, but he doesn't: he must have put it down somewhere."
	},
	Summary = "Evenfall"
}
QuestInfoList[97123] = {
	Title = "No Such Address: Rufus Tine",
	Description = {
		"Harbard shoes the horse from the doorway, and never takes one step out of it. It's lighter out here, Rufus said. \"That's what's the matter with it,\" said Harbard. Rufus's shadow leans on a pitchfork. So does he."
	},
	Summary = "Evenfall"
}
QuestInfoList[97124] = {
	Title = "No Such Address: Lettie",
	Description = {
		"Everything that's addressed to the Allfather goes back: no such address. Harbard told her once that he's out, if anybody writes, and he was pleased to hear that nobody had. Her shadow has a hat with a bird on it. The bird is made of straw."
	},
	Summary = "Evenfall"
}
QuestInfoList[97125] = {
	Title = "No Such Address: Grandad Poole",
	Description = {
		"He used to feel somebody looking at him from up there. It stopped about when Harbard moved in. The one time Harbard came to the pond, he stayed under the willow, and he was talking to his own shoulder. Two birds stand by Grandad's shadow. They're ducks."
	},
	Summary = "Evenfall"
}
QuestInfoList[97126] = {
	Title = "No Such Address: Harbard",
	Description = {
		"He says he doesn't know any Allfather. He does gates and hinges. He hasn't got a shadow to look at: he's standing in the smithy's, and when you step to the side, so does he. Sun's bad for the iron, he says."
	},
	Summary = "Evenfall"
}
QuestInfoList[97127] = {
	Title = "Hired Hand: The Order Book",
	Description = {
		"A plate, as wide as a palm, with room for a thumb. A pin, square in the middle, so that whatever's on it turns whatever it's in. A spring, a weak one, so that it comes back up by itself. A bar, a hand long, bent and smooth, because everybody's going to have hold of it. The same again, the other way around, for the other side. No lock: that's underlined twice."
	},
	Summary = "The Hammermill"
}
QuestInfoList[97128] = {
	Title = "Unfinished: The Lantern",
	Description = {
		"A woman on a dark road, walking ahead, with a lantern held up behind her, where it's no use to her at all. He wrote: FOR WHOEVER'S LATE GETTING HOME."
	},
	Summary = "The Smithy"
}
QuestInfoList[97129] = {
	Title = "Unfinished: The Numbers in a Ring",
	Description = {
		"A man standing very straight in a field, with numbers in a ring around him, and a line on the grass from his feet to the 3. He wrote: SO EVERYBODY GETS THE SAME."
	},
	Summary = "The Smithy"
}
QuestInfoList[97130] = {
	Title = "Unfinished: The Arms",
	Description = {
		"A man up to his waist in water, with his arms out, and a lot of small boats asleep behind his back. He wrote: HE ONLY HAS TO STAND THERE."
	},
	Summary = "The Smithy"
}
QuestInfoList[97131] = {
	Title = "Unfinished: The Long List",
	Description = {
		"A man reading from a list that goes down to the floor and out of the picture, and people looking up, one for each line. He wrote: SOMEBODY SHOULD KNOW."
	},
	Summary = "The Smithy"
}
QuestInfoList[97132] = {
	Title = "Unfinished: The Door",
	Description = {
		"A woman at a door, with her helmet under her arm and her spear against the wall, about to knock. He wrote: SHE ASKS FIRST."
	},
	Summary = "The Smithy"
}
QuestInfoList[97133] = {
	Title = "Word of Mouth: The Elder",
	Description = {
		"Everybody who went out of the gate after the Moonlit Lady's light left their walking stick with him. He can't burn them, and he can't give them away. He still puts a lamp out on the path every night, because somebody has to walk behind them."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[97134] = {
	Title = "Word of Mouth: The Sheriff",
	Description = {
		"His deputy walked into the valley at noon, and it was still noon when they found him. He was twenty-two. The Sheriff wants the man who made it to know the name. It was Cole."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[97135] = {
	Title = "Word of Mouth: The Shaman",
	Description = {
		"The sea took his lower village. The children fish from the roofs. They think it was always like that, and they say the fishing's good. He wants both halves of that told."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[97136] = {
	Title = "Word of Mouth: The Warden",
	Description = {
		"There are nine hundred souls with a lantern and no name, and they ask him every night. He says he'll look it up. He wants to know whether there was ever a list."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[97137] = {
	Title = "Word of Mouth: The Seer",
	Description = {
		"The Valkyrie Queen took the Seer's sister's three boys. None of them was ill, and there wasn't any war. Somebody should have knocked, she says."
	},
	Summary = "The Last Anvil"
}
QuestInfoList[97138] = {
	Title = "The One That Got Away: Forty",
	Description = {
		"What a crystal said last: \"...and the Witch held forty children under, and the sea turned black...\""
	},
	Summary = "Illusion of Underwater"
}
QuestInfoList[97139] = {
	Title = "The One That Got Away: One",
	Description = {
		"What a crystal said last, in an older voice: \"...she held the child under, they say, until it stopped kicking...\""
	},
	Summary = "Illusion of Underwater"
}
QuestInfoList[97140] = {
	Title = "The One That Got Away: Kick",
	Description = {
		"What a crystal said last, in the oldest voice: \"...kick, she told it. Kick! I've got you. She had her hand under its chin...\""
	},
	Summary = "Illusion of Underwater"
}
QuestInfoList[97141] = {
	Title = "The Burning Faith: The Plates",
	Description = {
		"What's on the plates in the Ashen Cathedral's cells, and what lies under them.",
		"- Saint Oswin the Late: \"Under the plate, on a cushion, is a left shoe.\"",
		"- Saint Aldith of the Well: \"Under the plate is the handle of a bucket.\"",
		"- Saint Cuthwin the Patient: \"Under the plate is the end of a candle, in a dish.\"",
		"- Saint Hild of the Crusts: \"Under the plate is a crust of bread. There are toothmarks in it, and they look recent.\"",
		"- Saint Merewen: \"Under the plate is a silver coin. Somebody has bitten it to see.\"",
		"- Saint ......, the Smith, with the name filed off: \"He was asked to make a thing stay on, and it stayed.\"",
		"- Under the Smith's: \"There's nothing under the plate. In the dust on the cushion is the shape of something as long as a finger, and quite thin.\""
	},
	Summary = "Ashen Cathedral"
}
QuestInfoList[97142] = {
	Title = "Notes: The Crew's Tags",
	Description = {
		"What the five miners scratched on their tags. Each says who was still there.",
		"- Wick: \"Pell stopped shouting behind me. I can see daylight. I should have gone when he told me to.\"",
		"- Pell: \"Tove's gone. I told the boy to run for the light. It's only the foreman and me now, and he keeps ringing.\"",
		"- Tove: \"Three of us left, and the foreman. He says dig on. I can hear them in the wall, right beside me.\"",
		"- Odda: \"First bell. We broke through, and it's hollow behind. Something's humming. I'm going in with the lamp.\"",
		"- Bram: \"I saw what took Odda. It carried her like a crumb. My lamp's going out.\""
	},
	Summary = "Rotwood Den"
}
QuestInfoList[97143] = {
	Title = "Notes: What Hurt Stormwing",
	Description = {
		"What you found in the Roc's Eyrie.",
		"- Where she came in: \"Four grooves in the rock, as deep as your arm. Stormwing has three claws.\"",
		"- Where she lies: \"Green scales, caught in her down. They're no bigger than a coin, and there are hundreds.\"",
		"- Where she scratches: \"One gold scale, as wide as a shield. It's still warm.\""
	},
	Summary = "Cloudbreak Ridge"
}
QuestInfoList[97144] = {
	Title = "Notes: The Crest",
	Description = {
		"What's left of the crest on Greenwood Road, as you found it.",
		"- The milestone: \"What's left is a moon, lying on its back with both horns up. The stone's broken off right under it, through the tops of some letters.\"",
		"- The signpost: \"Under some apple cores there's the top of a shield: a lantern, burning. Below that the board's snapped, and at the break two points stick up, like horns.\"",
		"- The bridge: \"For whoever's behind.\"",
		"- And on the bridge: \"There's nothing below them but the river.\""
	},
	Summary = "The Lady's Debt"
}
QuestInfoList[97145] = {
	Title = "Notes: Cuthbert's Wedding",
	Description = {
		"What Cuthbert says about the wedding, and what you have that says otherwise.",
		"- Cuthbert: \"It was a noon wedding. All decent weddings are. The sun was out, and there were larks.\"",
		"- Cuthbert: \"The old master stood right there, and he counted the carriages.\"",
		"- Cuthbert: \"It was Lord Vane's own house, and his own gate. He had it built for her.\"",
		"- Cuthbert: \"I stood here the whole night with my lantern. I never left.\"",
		"- Cuthbert: \"And she was happy. Anybody could see that.\"",
		"- The invitation: \"...the pleasure of your company, at midnight...\"",
		"- The crest: \"There's a lantern in it, and under the lantern a moon.\"",
		"- The locket: \"She's laughing, at somebody who isn't in the picture.\"",
		"- The back of the locket: \"to B., who keeps the wolves.\""
	},
	Summary = "The Lady's Debt"
}
QuestInfoList[97146] = {
	Title = "Notes: Bran's Journal",
	Description = {
		"What Isolde told Bran, from his journal.",
		"- \"She says that if they ever ask whether she came of her own will, she'll say, 'I was fetched.'\"",
		"- \"I asked her what she'd bring to a house, if it were hers. She said, 'A light, for whoever's behind me.'\"",
		"- \"She won't say 'till death.' She says that it's a stupid thing to promise anybody. She says, 'Till morning.' Every night.\""
	},
	Summary = "The Lady's Debt"
}
QuestInfoList[97147] = {
	Title = "Notes: Dorothea's Cake",
	Description = {
		"The 4 things that go into the cake, the way that Dorothea says them.",
		"- \"One's shouted about every morning, and it isn't the one who made it that shouts.\"",
		"- \"One went in gold and came out white, and it's been holding its breath in a sack since.\"",
		"- \"One has its hat on, and it's been waiting by the road since before you got up.\"",
		"- \"And one's from a house where everybody works, and nobody likes a visitor.\""
	},
	Summary = "The Lady's Debt"
}
QuestInfoList[97007] = {
	Title = "Where Next: The Glassfall",
	Description = {
		"The Valkyrie Queen's fire came down on the desert too. In Act 2, a glittering portal has opened in Sunscorch Flats, about 50 cells north of the waypoint. It leads to the Glassfall, for levels 112 to 125."
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[97008] = {
	Title = "Where Next: The Tidefall",
	Description = {
		"The Drowned Tyrant's sea has come back. In Act 3, a tidal portal has opened in the Deep Jungle, about 20 cells east of the waypoint. It leads to the Tidefall, for levels 125 to 140."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[97009] = {
	Title = "Where Next: Soulfall",
	Description = {
		"With the Valkyrie Queen gone, nobody chooses where the dead go. In Act 4, a portal has opened on Gallows Heath, north of the road just outside Lanternhold. It leads to Soulfall, for levels 140 to 160."
	},
	Summary = "Gallows Heath"
}
QuestInfoList[97010] = {
	Title = "Notes: The Glass Panes",
	Description = {
		"What Nadim's apprentice wrote on her three panes. Each one ends with an arrow to the Glasstorm Wastes, through the exit in the east of Glassrain Flats. Look for her beside the Sealed Door, in the middle of the wastes.",
		"Master, if you're reading this, you've worked out the mirrors, and I'm very proud of you. The glass won't cool because somebody's talking in it. Put your ear to a bead. I'm not joking.",
		"It's a man. He asks the same thing over and over: what do I look like? I said, I can't see you, sir. He was quiet for an hour. I felt terrible.",
		"He's under the storm. He's been there so long he's forgotten his own face. I make mirrors, Master. I'm going to go and help. Don't be cross. Feed the kiln cat."
	},
	Summary = "Glasstorm Wastes"
}
QuestInfoList[97011] = {
	Title = "Roll Call: The Stones",
	Description = {
		"Fisk hung back till there was nobody left behind him.",
		"Abel went in on Maud's heels, holding her coat.",
		"Tull wouldn't go until he'd seen Corrin do it.",
		"Corrin wasn't first, whatever he tells you."
	},
	Summary = "Listening Shore"
}
QuestInfoList[97012] = {
	Title = "Where Next: Skyfall",
	Description = {
		"Part of Skyreach has broken loose. In Act 5, a portal has opened on Windscar Heights, southwest of the waypoint. It leads to Skyfall, for levels 160 to 185."
	},
	Summary = "Windscar Heights"
}
QuestInfoList[97013] = {
	Title = "Cut From Above: The Rings",
	Description = {
		"The link is filed, not snapped. The filings lie on the island's side.",
		"The cut is too narrow for a finger.",
		"A black feather is stuck in the oil.",
		"Scratched next to the ring, very small: sorry."
	},
	Summary = "Windscar Adrift"
}
QuestInfoList[97014] = {
	Title = "Six Fakes: Plaques and Nails",
	Description = {
		"What the plaques and nails in the Vault say. One of each pair of relics is a copy.",
		"- \"Of the four halls that touch the middle one, two hold real relics.\"",
		"- \"The west arm holds one real relic.\"",
		"- \"The north arm holds one real relic.\"",
		"- \"The last relic you pass on the way to the stairs is a copy.\"",
		"- An iron nail holds up the Cup in the hall by the entrance. Copies hang on iron.",
		"- A bronze nail holds up the Ring in the middle hall of the east arm. Real relics hang on bronze.",
		"The Spear hangs in the south arm by the middle hall, and in the middle of the north arm.",
		"The Hammer hangs in the middle of the south arm, and in the east arm by the middle hall.",
		"The Cup hangs in the south arm by the entrance, and at the end of the east arm.",
		"The Ring hangs in the west arm by the middle hall, and in the middle of the east arm.",
		"The Horn hangs in the middle of the west arm, and in the north arm by the stairs.",
		"The Cloak hangs at the end of the west arm, and in the north arm by the middle hall."
	},
	Summary = "Allfather's Vault F1"
}
QuestInfoList[97015] = {
	Title = "The Ravens: What They Remember",
	Description = {
		"What the five old ravens said, from the way in to the garden:",
		"\"I'm tired.\"",
		"\"Mind the\"",
		"\"chair. You\"",
		"\"needn't say\"",
		"\"anything.\""
	},
	Summary = "Allfather's Vault F2"
}
QuestInfoList[97016] = {
	Title = "Nobody's Hammer: The Boards",
	Description = {
		"What the three order boards in the Unlit Forge say:",
		"- \"Four hundred blades, four hundred hammers. Filled.\"",
		"- \"One Queen. Struck out. Not made here.\"",
		"- \"One, to whoever put her down. Not started.\"",
		"Under the last one, still wet, is your own name."
	},
	Summary = "The Unlit Forge"
}
QuestInfoList[97017] = {
	Title = "The Commission: Scratched Orders",
	Description = {
		"What's scratched on the Unlit Forge's stations:",
		"Plate Press:",
		"- \"Stamp it, write on it, drown it. That's how you seal a thing.\"",
		"Grindstone:",
		"- \"Blow, press, grind. A smith's whole day in three words.\"",
		"Bellows:",
		"- \"Breath first, edge second, cold last. It comes out harder than it went in.\"",
		"Rune Bench:",
		"- \"Wet it before you write on it, and stamp it after, or the runes run.\"",
		"Quench Tank:",
		"- \"Flatten it, dunk it, fan the coals. Dinner.\""
	},
	Summary = "The Unlit Forge"
}
QuestInfoList[97018] = {
	Title = "Where Next: The Forge's Heart",
	Description = {
		"Somebody is hammering under the ruined Einherjar Forge. A stair at the forge's south end leads down to the Unlit Forge, for levels 185 to 189. If you've finished An Empty Chair, talk to the Skyward Seer in Skyreach first."
	},
	Summary = "Act 5"
}
QuestInfoList[97019] = {
	Title = "Nobody's Hammer: Four Beds",
	Description = {
		"The four empty beds in the Restless Hall:",
		"- Room 8: \"Boots under the bed. A glove on the nail. The blanket is folded.\"",
		"- Room 21: \"No boots. Nothing on the nail. The blanket is pressed flat along one edge, where somebody sat.\"",
		"- Room 32: \"Boots by the door. Nothing on the nail. The blanket is on the floor.\"",
		"- Room 44: \"No boots. A horn on the nail. The blanket has never been touched.\"",
		"- Aslaug: \"She never took her boots off. She brought nothing with her. She didn't sleep.\""
	},
	Summary = "The Restless Hall"
}
QuestInfoList[97020] = {
	Title = "Cold Footprints: Patch 1",
	Description = {
		"What you saw at the last patch you found:",
		"Boot prints, going east. They go on around the bend, and then through the low valve in the southeast."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[97021] = {
	Title = "Cold Footprints: Patch 2",
	Description = {
		"What you saw at the last patch you found:",
		"The prints go right past the anvil in the Sink. Then north, up the narrow passage, and along the wall on his right."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[97022] = {
	Title = "Cold Footprints: Patch 3",
	Description = {
		"What you saw at the last patch you found:",
		"He walked all the way around the lake, by the top. The prints go back down on the other side, to where the wall has a crack in it."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[97023] = {
	Title = "Cold Footprints: Patch 4",
	Description = {
		"What you saw at the last patch you found:",
		"He put his hand on the crack, and turned around. Then it's back past the anvil, out by the valve at the very top, and northwest until there's no more cave."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[97024] = {
	Title = "Cold Footprints: Patch 5",
	Description = {
		"What you saw at the last patch you found:",
		"He sat down here for a bit. The last ones go east, along the top wall, for as long as there's cave."
	},
	Summary = "The Forge's Heart"
}
QuestInfoList[97025] = {
	Title = "A Warm Coin",
	Description = {
		"A Sunscorched elite dropped a coin with the Sun King's face on it. Trademistress Ayla trades for coins like it at her stall on the Mirage Oasis, at the south end of the road from the Windswept Wastes."
	},
	Summary = "Mirage Oasis"
}
QuestInfoList[97026] = {
	Title = "The Sun Road: Six Plates",
	Description = {
		"The writing on the six plates, in the order they turned up:",
		"- \"there, where the dead kings point,\"",
		"- \"Traveler, the Sun King was never buried,\"",
		"- \"and not one of us has slept since.\"",
		"- \"So we sealed him under his own tomb,\"",
		"- \"with seven locks, and a key for each of us,\"",
		"- \"for he would not die when he was told to.\""
	},
	Summary = "Sunscorch Flats"
}
QuestInfoList[97027] = {
	Title = "The Seven Locks: The Ledger",
	Description = {
		"What Brother Halim says: \"The jackal keeps the stomach.\"",
		"The Embalmer's ledger, six pages of it:",
		"- \"Lungs to the baboon. He's the only one of the four who'd know what to do with them.\"",
		"- \"The cook came in heavier than anybody I've ever had on the table. I've made a note for his replacement.\"",
		"- \"Liver to the human. It's the one part of them that ever did any work.\"",
		"- \"The flute player's sister asked me if it hurts. I said I'd never had a complaint.\"",
		"- \"Bowels to the falcon. He'll complain. They all complain.\"",
		"- \"The king's order came today. Seven chambers. I asked who the seventh is for, and was told to leave it open.\""
	},
	Summary = "Embalmer's Crypt"
}
QuestInfoList[97028] = {
	Title = "Whispers: The Names",
	Description = {
		"What the wind said at the four old standards:",
		"- \"Ineni. Tell my mother the river never got me. We were so quiet.\"",
		"- \"Hori, son of Baki. I had one arrow left. I was saving it.\"",
		"- \"Meret. They all slept, so I didn't. I kept walking.\"",
		"- \"Old Teti. My arm's tired. I never put it down.\""
	},
	Summary = "Windswept Wastes"
}
QuestInfoList[97029] = {
	Title = "Sweet Water: Yusra's Signs",
	Description = {
		"Four signs of the well with sweet water at the bottom:",
		"- \"The sun comes up over the pit there.\"",
		"- \"Vipers sleep a stone's throw south of it.\"",
		"- \"Every bridge is south of it.\"",
		"- \"When the wind's right, I can hear its bucket from my bed.\""
	},
	Summary = "The Bitter Wells"
}
QuestInfoList[97030] = {
	Title = "Sweet Water: Yusra's Signs",
	Description = {
		"Four signs of the well with sweet water at the bottom:",
		"- \"The pit's south of it.\"",
		"- \"Nothing sleeps around it. The toads only pass through.\"",
		"- \"Every bridge is south of it.\"",
		"- \"The old north road starts behind it. Nobody walks it now.\""
	},
	Summary = "The Bitter Wells"
}
QuestInfoList[97031] = {
	Title = "Sweet Water: Yusra's Signs",
	Description = {
		"Four signs of the well with sweet water at the bottom:",
		"- \"The sun goes down over the pit there.\"",
		"- \"Leeches sleep all around it.\"",
		"- \"The bridge that runs straight across is south of it.\"",
		"- \"It has a cliff at its back, and the mornings are cold there.\""
	},
	Summary = "The Bitter Wells"
}
QuestInfoList[97032] = {
	Title = "Sweet Water: Yusra's Signs",
	Description = {
		"Four signs of the well with sweet water at the bottom:",
		"- \"The sun goes down over the pit there.\"",
		"- \"Leeches sleep between it and the pit.\"",
		"- \"The bridge that runs straight across is north of it.\"",
		"- \"Nobody ever walked that far for a drink twice.\""
	},
	Summary = "The Bitter Wells"
}
QuestInfoList[97033] = {
	Title = "Sweet Water: Yusra's Signs",
	Description = {
		"Four signs of the well with sweet water at the bottom:",
		"- \"The sun comes up over the pit there.\"",
		"- \"Vipers sleep all around it.\"",
		"- \"The bridge that runs straight across is north of it.\"",
		"- \"No well is further west.\""
	},
	Summary = "The Bitter Wells"
}
QuestInfoList[97034] = {
	Title = "The Tomb Robber: Four Clues",
	Description = {
		"What was in the four robbed tombs of the Valley of Kings:",
		"- The seal over the door is broken straight through. You press the pieces together: seven rings around a sun. It's the same seal as on the plates of the Sun Road.",
		"- The lid's off, and the soldier's gone. His gold is still here, rings, collar and all. Whoever broke in took the seal from the door, and nothing else.",
		"- There's a coin on the floor, old and green, and the sand under it is wet. You taste your finger. Salt. The nearest sea is a week from here.",
		"- Somebody dropped a list, in very neat writing. \"Flats, done. Wastes, done. Valley, nearly. Then DOWN.\" At the bottom there's a small drawing of a man in goggles, winking."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[97035] = {
	Title = "What He Knows: The Buyer",
	Description = {
		"What the robber told you:",
		"- \"It's Calloway's job. He opens the tombs, takes the seal, and leaves the rest. And he sells the seals to somebody who pays in old, wet coins and never comes ashore.\"",
		"- \"I don't know who. Vex doesn't either, and it's starting to bother him.\"",
		"- \"There's a map of the seals, too. There was. That big dead one with the sword took it off me. The Champion.\""
	},
	Summary = "Valley of Kings"
}
QuestInfoList[97036] = {
	Title = "The Cold Lantern",
	Description = {
		"The robber told you the name of a boat before you looked at the sky: the ^0000FFCold Lantern^000000. It belongs to whoever is buying the seals. There was nobody on board, and it was turning around."
	},
	Summary = "Valley of Kings"
}
QuestInfoList[97038] = {
	Title = "What the Fire Was For: Your Notes",
	Description = {
		"What you've found out on the way down:",
		"- On the plates of the Sun Road: \"Traveler, the Sun King was never buried,\"",
		"- In the Embalmer's ledger: \"The king's order came today. Seven chambers. I asked who the seventh is for, and was told to leave it open.\"",
		"- From the captured robber: \"It's Calloway's job. He opens the tombs, takes the seal, and leaves the rest. And he sells the seals to somebody who pays in old, wet coins and never comes ashore.\""
	},
	Summary = "Sun King's Descent F3"
}
QuestInfoList[97037] = {
	Title = "Six Kings: What They Said",
	Description = {
		"What you heard at the six statues:",
		"- \"Sekhar. I built this road, every stone of it. I walked it once. It was uphill.\"",
		"- \"Amentu. I burned the ledgers. Everybody owed me, and nobody was sleeping.\"",
		"- \"Merit. Forty years on the throne, and not one of them wrote down that I was a queen.\"",
		"- \"Khufet. I was king for nine days. It rained on every one of them. They still talk about it.\"",
		"- \"Ibara. I dug five wells in the desert. They were sweet when I left them.\"",
		"- Under the dust somebody has cut a line: \"For the Sun King, as soon as he is buried.\" Nobody ever came back to finish it."
	},
	Summary = "The Kings' Road"
}
QuestInfoList[97039] = {
	Title = "The Open Ledger: A Pay Slip",
	Description = {
		"Somebody paid Cartographer Liesel for her map, in advance. The slip says:",
		"- \"For a map of every way to the old temple. B.\"",
		"- Under it is a seal of black wax: an open ledger."
	},
	Summary = "Strangler's Path"
}
QuestInfoList[97040] = {
	Title = "The Hunter's Last Hunt: Day 1",
	Description = {
		"\"Day 1. It isn't afraid of the bears. It walked west, straight through the small cats, and not one of them moved. I'll sit in the clearing where the way from the north comes down, west of everything wet, and wait.\""
	},
	Summary = "Strangler's Path"
}
QuestInfoList[97041] = {
	Title = "The Hunter's Last Hunt: Day 3",
	Description = {
		"\"Day 3. It drinks. Not here: at the long bridge, where the path runs straight across the northern pond. I'll be in the middle of it, with water on both sides, so it can only come from the ends.\""
	},
	Summary = "Strangler's Path"
}
QuestInfoList[97042] = {
	Title = "The Hunter's Last Hunt: Day 4",
	Description = {
		"\"Day 4. It came from under the water. I've lost a boot. There's a clearing with the big pond on every side, southeast of here. I'll have an eye on all of it.\""
	},
	Summary = "Strangler's Path"
}
QuestInfoList[97043] = {
	Title = "The Hunter's Last Hunt: Day 6",
	Description = {
		"\"Day 6. It sat on the other bank and looked at me until it got dark. I think it's bored. I'm going where it can't hide: the open glade in the south, at its eastern side.\""
	},
	Summary = "Strangler's Path"
}
QuestInfoList[97044] = {
	Title = "A Way Through: The First Ribbon",
	Description = {
		"\"Linnet: if you're reading this, you came after me, and I owe you a drink. I'm going up the eastern side. Where the path splits and walks all the way around a hole, there's the next one.\""
	},
	Summary = "The Briarwood"
}
QuestInfoList[97045] = {
	Title = "A Way Through: The Second Ribbon",
	Description = {
		"\"Don't look into it, it looks back. I followed the branch west from there. It curls in on itself like a finger telling you to come here, and stops. So did I. Next one's at the tip.\""
	},
	Summary = "The Briarwood"
}
QuestInfoList[97046] = {
	Title = "A Way Through: The Third Ribbon",
	Description = {
		"\"Wrong branch. Right idea: they all end up in the same place, a cross of white stone with four arms. I don't like standing on it. I'm a few steps down the branch on its western side.\""
	},
	Summary = "The Briarwood"
}
QuestInfoList[97047] = {
	Title = "A Way Through: The Fourth Ribbon",
	Description = {
		"\"There's somebody behind me. Small. He sings. I'm going up over the long bridge to the round stone at the very top, because there's only one way onto it.\""
	},
	Summary = "The Briarwood"
}
QuestInfoList[97048] = {
	Title = "A Way Through: The Fifth Ribbon",
	Description = {
		"\"There's only one way off it, too. He says he's the king, and he wants a tribute. I gave him my last ribbon and he tied it in his crown. He's gone back to his court, the clearing in the east, down by the roots. I'm going the other way, over the edge. Don't follow me. Get the ribbon back if you can. P.\""
	},
	Summary = "The Briarwood"
}
QuestInfoList[97049] = {
	Title = "The Open Ledger: A Crew Lantern",
	Description = {
		"The lanterns of Foreman Hadley's night shift have a stamp in the brass: an open ledger. Whoever it belongs to paid for the crew's gear."
	},
	Summary = "The Rootdeep F1"
}
QuestInfoList[97050] = {
	Title = "The Open Ledger: A Crate of Iron",
	Description = {
		"A note from the crate behind Chief Ironhide's hut, sealed in black wax with the mark of an open ledger:",
		"- \"Iron for forty. Payable in noise. B.\""
	},
	Summary = "Deep Jungle"
}
QuestInfoList[97051] = {
	Title = "The Peacemaker: What Nulla Said",
	Description = {
		"Nulla, elder of the Ironhide tribe:",
		"- They cut the grove. Forty trees, and every one had a name.",
		"- My mother is in one of those trees. We bury our dead under a seed.",
		"- Now she's a bunkhouse.",
		"- I don't want their blood. My son does. I want them to stop, and I want somebody to say they know what they did."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[97052] = {
	Title = "The Peacemaker: What Gaffer Gorl Said",
	Description = {
		"Gaffer Gorl, who runs the logging camp:",
		"- We came here to build houses. Ours burned down, over the water.",
		"- So we built one. They burned it. We built it again. They burned it again.",
		"- Eleven times. There were little ones in the fourth.",
		"- Nobody told us the trees had names. You'd think somebody would have said."
	},
	Summary = "Deep Jungle"
}
QuestInfoList[97053] = {
	Title = "Cut Loose: The First Page",
	Description = {
		"\"Page 1. Dalla says leave word, so I am leaving word. The road runs south from here and opens into a great glade. I shall begin at its northwest corner. Morale excellent.\""
	},
	Summary = "Webwood"
}
QuestInfoList[97054] = {
	Title = "Cut Loose: The Second Page",
	Description = {
		"\"Page 2. Shield is stuck to a tree. Have left it with the tree. Just west of here a way goes north. Have gone up it, past the narrowest place. Morale good.\""
	},
	Summary = "Webwood"
}
QuestInfoList[97055] = {
	Title = "Cut Loose: The Third Page",
	Description = {
		"\"Page 3. Dead end, of course. Going back to where that way began, and then a little way west. When I stop, something else stops a moment later. Morale adequate.\""
	},
	Summary = "Webwood"
}
QuestInfoList[97056] = {
	Title = "Cut Loose: The Last Page",
	Description = {
		"\"Page 4. Took my helmet off to hear better. Wish I had not. She lives in the trees above the hollow, at the south end of the great glade. I can see strings. Morale\""
	},
	Summary = "Webwood"
}
QuestInfoList[97057] = {
	Title = "The Open Ledger: Nine Picks",
	Description = {
		"A tag tied to a pick in the Spider Grotto, sealed in black wax with the mark of an open ledger:",
		"- \"Nine picks, on loan. Return them clean, or not at all. B.\""
	},
	Summary = "Spider Grotto"
}
QuestInfoList[97058] = {
	Title = "The Open Ledger: The Page",
	Description = {
		"A letter from Raider Captain Sella's coat, sealed in black wax with the mark of an open ledger:",
		"- \"The page, not the gold. B.\""
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[97059] = {
	Title = "Wolves Among Raiders: Overheard",
	Description = {
		"What the raiders say in their tents, when they think you're one of them:",
		"- \"One page. That's all she wants out of there. Leave the gold where it is, she says. Who leaves gold?\"",
		"- \"It's under the temple steps. The tunnel goes in under the North Basin, and then it's straight on.\"",
		"- \"I've never seen who pays. Nobody has. There's a letter every week, and all it's signed with is a letter.\""
	},
	Summary = "Overgrown Ruins"
}
QuestInfoList[97064] = {
	Title = "The Open Ledger: Collected in Full",
	Description = {
		"A letter from the empty camp in the Tyrant's Throne, sealed in black wax with the mark of an open ledger:",
		"- \"Collected in full. Our client on the Pale Throne has been told to expect me. If the locals want the rest of him, they may have it. B.\""
	},
	Summary = "Tyrant's Throne"
}
QuestInfoList[97063] = {
	Title = "The Road Home: What Teodor Said",
	Description = {
		"Pilgrim Teodor said:",
		"- My mother sat down on the south road and wouldn't go another step. She left her comb where she sat.",
		"- My father never took a road if he could wade. His pipe is in the shallows in the west.",
		"- My sister ran ahead, all the way to the gate where the templars stood. She had a tin whistle.",
		"- The others remember us. When they stop and stare at nothing, look where they look."
	},
	Summary = "Drowned Isle"
}
QuestInfoList[97062] = {
	Title = "What She Carried: Whose They Were",
	Description = {
		"Skipper Nance's list of the five trunks from the loose wrecks:",
		"- A. Bell, cook: forty wooden spoons, each with a name burned into it.",
		"- Widow Karsen, passenger: a wedding dress, never worn, with sand in the hem.",
		"- Pip, ship's boy: a slingshot, a dead crab, and a letter home that says the food is good.",
		"- Dr. Osric Lume, surgeon: nine empty bottles and an apology.",
		"- Captain Saltbones: a good coat, and a bill with the mark of an open ledger. PAID IN VOYAGES, it says."
	},
	Summary = "The Shipgraveyard"
}
QuestInfoList[97061] = {
	Title = "The Open Ledger: One Voyage",
	Description = {
		"A line in Quartermaster Rusk's ledger, next to a black wax seal with the mark of an open ledger:",
		"- \"Owed by Capt. S.: one voyage, cargo not to be opened. B.\""
	},
	Summary = "Smugglers' Cove"
}
QuestInfoList[97060] = {
	Title = "Where the Cargo Goes: The Mark",
	Description = {
		"Three pieces of one mark, from the lids of crates in three wrecks:",
		"- \"The left half of a crate's lid. Half a ring is burned into it, with one notch, pointing left.\"",
		"- \"The top of a crate's lid. There's the upper part of a ring on it, with one notch, pointing up.\"",
		"- \"The bottom right corner of a crate's lid. The ring has one notch, pointing right, and none at the bottom.\"",
		"Harbormaster Oyelaran (200, 185) has a book of marks."
	},
	Summary = "Wreckers' Coast"
}
QuestInfoList[98001] = {
	Title = "The Under-Gardener: The Packet",
	Description = {
		"A packet of seeds has come to Mossgate Gardens in Act 1, addressed to \"the under-gardener\". There hasn't been one for 30 years. Groundskeeper Bryony has it, about 85 cells northeast of the waypoint. Without the waypoint, take Spore Hollow's southeast exit."
	},
	Summary = "Mossgate Gardens"
}
QuestInfoList[98002] = {
	Title = "The Under-Gardener: First Crop",
	Description = {
		"Take Bryony's packet to Fennel in the Market Square (@market). In the greenhouse, plant the Twinwort, water it, and pick it once it's ripe, about a minute later. Then talk to Fennel."
	},
	Summary = "The Market Square"
}
QuestInfoList[98003] = {
	Title = "The Under-Gardener: What It Likes",
	Description = {
		"Grow a perfect Twinwort in Fennel's greenhouse, with the right neighbor, the right compost and the right way of picking. You can try as often as you like. Then talk to Fennel.",
		"- \"Twinwort is happiest beside something bound for the pot.\"",
		"- \"Feed it odds and ends. Give it anything good and it gets ideas.\"",
		"- \"Pick it the moment it's ripe. Left alone, it argues with itself.\"",
		"Kitweed is for Poisons, Rumproot for Cooking and Hornbean for Forging."
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98004] = {
	Title = "The Under-Gardener: Good Neighbors",
	Description = {
		"Plant Twinwort, Kitweed, Rumproot and Hornbean in the four plots of Fennel's greenhouse, so that each one is beside something it likes. Corners don't count. Bryony's there if you're stuck.",
		"- \"Twinwort is happiest beside something bound for the pot.\"",
		"- \"Kitweed likes to be near a brewer's herbs. It wants to feel useful.\"",
		"- \"Rumproot settles down beside anything that'll meet a hammer one day.\"",
		"- \"Hornbean goes wherever the kitchen goes.\"",
		"Twinwort is for Brewing, Kitweed for Poisons, Rumproot for Cooking and Hornbean for Forging."
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98005] = {
	Title = "The Under-Gardener: Two Halves",
	Description = {
		"Talk to Bryony in Fennel's greenhouse, and settle who keeps the almanac."
	},
	Summary = "The Gathering Garden"
}

QuestInfoList[98006] = {
	Title = "A New Plant",
	Description = {
		"Fennel has an idea about two plants you've studied. Grow them side by side in the garden, and give each one a neighbor it likes. Then pick one of them.",
		"Fennel in the ^0000FFMarket Square^000000 says which two. So does the family tree in your Almanac, on the site."
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98007] = {
	Title = "A Good Eye",
	Description = {
		"Fennel wants to see a plant you've mastered. Grow one more perfect harvest of it in the garden. Any plant at Mastery I or above will do.",
		"A perfect harvest gives the plant all three things it likes: its neighbor, its compost and its way of picking. Fennel in the ^0000FFMarket Square^000000 can suggest a plant."
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98011] = {
	Title = "Six Empty Stands",
	Description = {
		"Fennel has nothing left to teach you about one of your plants: it's at Mastery IV. Read the brass plates on the show bench, by the door of Fennel's greenhouse. You can get there from the ^0000FFMarket Square^000000."
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98012] = {
	Title = "Company",
	Description = {
		"Visit a friend's garden: ask Fennel in the ^0000FFMarket Square^000000. Plant something you've Studied in the guest pot by the door. When it's ripe, you each get half."
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98013] = {
	Title = "The Wooden Guard",
	Description = {
		"Talk to the ^0000FFDrill Master^000000 by the Artisan in any camp and go to the Training Grounds, where the dummies count every hit. Start a test at one of the three Training Posts south of the river. Then set that dummy to ^0000FFEarth^000000 at its post, use a ^0000FFfire converter^000000 on your weapon (or cast a fire spell) and test it again. Any two different elements will do. Then tell the Drill Master which one hurt more."
	},
	Summary = "The Training Grounds"
}
QuestInfoList[98014] = {
	Title = "Something in Mind",
	Description = {
		"In every camp somebody opens the ^0000FFMemory Rift^000000. Ask any of them about it. Then type ^0000FF@rift^000000 and what you're looking for, such as ^0000FF@rift plant^000000. Pick a map that's open, choose ^0000FFGo there^000000 from a camp or a town, and beat any 10 monsters on it. Then tell whoever opens the rift in any camp how it went."
	},
	Summary = "Any camp"
}
QuestInfoList[98015] = {
	Title = "Not Like I Remember",
	Description = {
		"Every week a few of the maps in the ^0000FFMemory Rift^000000 are ^0000FFfeatured^000000: something on them isn't the way anybody remembers it. They come first in the rift's list in every camp, and ^0000FF@rift featured^000000 finds all of them. Beat any 25 monsters on them. Then tell whoever opens the rift in any camp."
	},
	Summary = "Any camp"
}
QuestInfoList[98008] = {
	Title = "The Lodgers: Something Next Door",
	Description = {
		"Something is moving behind the east door of Fennel's greenhouse. Enter the garden from the ^0000FFMarket Square^000000 and talk to Fennel inside.",
		"Then grow a perfect harvest of any plant, and choose \"For the step\" when you pick it. Leave the garden, and come back whenever you like."
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98009] = {
	Title = "The Lodgers: Three Complaints",
	Description = {
		"Three things are living in the east house. Talk to Fennel in the greenhouse. Then put the compost each one likes in the saucer in its room: the ^0000FFworkshop^000000 in the north, the ^0000FFbook room^000000 in the south and the ^0000FFbox room^000000 in the middle.",
		"From the workshop: \"Something is eating my clock. It leaves the wood and the glass. I found the pendulum with a bite in it.\"",
		"From the book room: \"Every night something licks the light off my candles and leaves the wax. I can't read in the dark.\"",
		"From the box room: \"I have forty crates, and it has been through them all. The silver's still here. It only took the string and the fluff.\""
	},
	Summary = "The Gathering Garden"
}
QuestInfoList[98010] = {
	Title = "The Lodgers: Room for Everyone",
	Description = {
		"Show Fennel, in the greenhouse, who's living in the east house. Then click one of your cleared plots for Box to live beside."
	},
	Summary = "The Gathering Garden"
}
