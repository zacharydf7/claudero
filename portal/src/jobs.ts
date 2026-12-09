// Pre-renewal job class ids (rAthena's enum e_job) to display names.
const JOB_NAMES: Record<number, string> = {
  0: "Novice", 1: "Swordman", 2: "Magician", 3: "Archer", 4: "Acolyte", 5: "Merchant", 6: "Thief",
  7: "Knight", 8: "Priest", 9: "Wizard", 10: "Blacksmith", 11: "Hunter", 12: "Assassin",
  14: "Crusader", 15: "Monk", 16: "Sage", 17: "Rogue", 18: "Alchemist", 19: "Bard", 20: "Dancer",
  23: "Super Novice", 24: "Gunslinger", 25: "Ninja",
  4001: "High Novice", 4002: "High Swordman", 4003: "High Magician", 4004: "High Archer",
  4005: "High Acolyte", 4006: "High Merchant", 4007: "High Thief",
  4008: "Lord Knight", 4009: "High Priest", 4010: "High Wizard", 4011: "Whitesmith", 4012: "Sniper",
  4013: "Assassin Cross", 4015: "Paladin", 4016: "Champion", 4017: "Professor", 4018: "Stalker",
  4019: "Creator", 4020: "Clown", 4021: "Gypsy",
  4023: "Baby Novice", 4024: "Baby Swordman", 4025: "Baby Magician", 4026: "Baby Archer",
  4027: "Baby Acolyte", 4028: "Baby Merchant", 4029: "Baby Thief",
  4046: "Taekwon", 4047: "Star Gladiator", 4049: "Soul Linker",
};

export function jobName(classId: number): string {
  return JOB_NAMES[classId] ?? `Job ${classId}`;
}
