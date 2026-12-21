-- The server's own achievements (db/import/achievement_db.yml), appended to the translation's achievement list by
-- deploy/build-patch.py.

-- The title of a reborn character (npc/custom/rebirth.txt)
achievement_tbl[290001] = {
	UI_Type = 0,
	group = "JOB_CHANGE",
	major = 1,
	minor = 0,
	title = "Twice-Born",
	content = {
		summary = "Be reborn.",
		details = "Be reborn at the Job Master and begin a second journey."
	},
	resource = { [1] = { text = "Be reborn" } },
	reward = { title = 1100 },
	score = 50
}

-- The title for The Broken Oath (npc/custom/moonlit_hollows.txt)
achievement_tbl[290002] = {
	UI_Type = 0,
	group = "ADVENTURE",
	major = 1,
	minor = 0,
	title = "Captain's Oath",
	content = {
		summary = "Free the Lady's Sworn.",
		details = "Lay 15 Oath Ribbons on the grave of the Sworn's captain in the Moonlit Hollows."
	},
	resource = { [1] = { text = "Free the Lady's Sworn" } },
	reward = { title = 1101 },
	score = 20
}
