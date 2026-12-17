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
