// How an account has done against the villains in Harbard's drawings (#313, npc/custom/as_meant.txt).

/** Whose drawings there are, in the order of .Name$ there, with the unique only they leave. */
const DRAWINGS = [["the Lady", "Hall Light"], ["the Sun King", "Fair Share"], ["the Tyrant", "Oilskin"],
  ["the Pale King", "Reading Glasses"], ["the Queen", "Door Knocker"]];

/** Where the count toward their unique (#MeantFill) makes it certain, and how many heats there are. */
const CERTAIN = 360, HEATS = 10;

/** The account variables drawingsBeaten reads. */
export const DRAWING_NUMBERS = ["#MeantHeat", "#MeantWins", "#MeantBest", "#MeantFill"];

/** The line on the drawings' guide about the account's wins, from its variables of DRAWING_NUMBERS. */
export function drawingsBeaten(numbers: Map<string, number[]>) {
  const [heat] = numbers.get("#MeantHeat") ?? [0];
  const [wins, best, fill] = ["#MeantWins", "#MeantBest", "#MeantFill"].map((key) => numbers.get(key) ?? []);
  const each = DRAWINGS.map(([name, unique], i) => {
    const sure = `${unique} is ${Math.floor((fill[i] ?? 0) * 100 / CERTAIN)}% of the way to certain`;
    return wins[i] ? `You've beaten ${name} ${wins[i] === 1 ? "once" : `${wins[i]} times`} (best heat: ${best[i] ?? 1}), and ${sure}.`
      : `You haven't beaten ${name} yet.`;
  });
  return `${each.join(" ")} Heat ${Math.min(heat + 1, HEATS)} is the hottest you can pick.`;
}
