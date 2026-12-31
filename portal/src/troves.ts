// What an account has opened of the Troves (#335, npc/custom/troves.txt).

/** The kinds, in the order of #Troves, whose first value counts them all. */
const KINDS = ["Coin Pot", "Shard Geode", "Smith's Stash", "Stray Parcel", "Trophy Post", "King's Hoard"];

/** The line on the Troves guide about what the account has opened, from its #Troves. */
export function trovesOpened([all, ...each]: number[]) {
  return `You've opened ${all}: ${KINDS.map((kind, i) => `${kind} ${each[i] ?? 0}`).join(", ")}.`;
}
