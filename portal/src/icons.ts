import { html, raw } from "hono/html";

/** Line drawings on a 24-unit grid, one per kind of bonus a Paragon node gives. */
const PATHS: Record<string, string> = {
  sword: "M20 4 9.5 14.5M20 4h-5M20 4v5M7 12.5l4.5 4.5M9 15l-4.5 4.5",
  size: "M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5",
  burst: "M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8",
  star: "M12 3l2.7 5.6 6.1.8-4.4 4.3 1 6.1L12 17l-5.4 2.8 1-6.1-4.4-4.3 6.1-.8Z",
  orb: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16ZM12 8.5l1.1 2.4 2.4 1.1-2.4 1.1L12 15.5l-1.1-2.4L8.5 12l2.4-1.1Z",
  hourglass: "M7 3h10M7 21h10M8 3v3l4 6-4 6v3M16 3v3l-4 6 4 6v3",
  target: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16ZM12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8Z",
  crosshair: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16ZM12 2v5M12 17v5M2 12h5M17 12h5",
  arrow: "M4 20 20 4M20 4h-6M20 4v6M4 20l2-5M4 20l5-2",
  bolt: "M13 2 5 14h6l-1 8 8-12h-6Z",
  heart: "M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z",
  shield: "M12 3l7 3v5c0 5-3.5 8.5-7 10-3.5-1.5-7-5-7-10V6Z",
  ward: "M12 3l7 3v5c0 5-3.5 8.5-7 10-3.5-1.5-7-5-7-10V6Z"
    + "M12 8.5l1.1 2.4 2.4 1.1-2.4 1.1L12 15.5l-1.1-2.4L8.5 12l2.4-1.1Z",
  flame: "M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 2-7 2 1 3 3 3 5 1-2 1-5 1-9Z",
  drop: "M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11Z",
  thrift: "M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11ZM9.5 14h5",
  clock: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16ZM12 8v4l3 2",
  renew: "M20 12a8 8 0 0 1-14 5.3M4 12a8 8 0 0 1 14-5.3M18 3v4h-4M6 21v-4h4",
  potion: "M10 3h4M10.5 3v5L6 15a4 4 0 0 0 3.5 6h5a4 4 0 0 0 3.5-6l-4.5-7V3M7.5 14h9",
};

/** Which drawing a node's text gets, first match wins; a base stat gets its name in a badge instead. */
const RULES: [RegExp, string][] = [
  [/^Critical damage/, "burst"], [/^Critical/, "star"], [/^MATK/, "orb"], [/^ATK/, "sword"],
  [/size/, "size"], [/^Cast time/, "hourglass"], [/race/, "target"], [/^HIT/, "crosshair"],
  [/^Ranged/, "arrow"], [/^ASPD/, "bolt"], [/^Max HP/, "heart"], [/^MDEF/, "ward"], [/^DEF/, "shield"],
  [/element/, "flame"], [/^Max SP/, "drop"], [/^SP cost/, "thrift"], [/delay/, "clock"], [/^SP regen/, "renew"],
  [/healing/, "potion"],
];

const STAT = /^(STR|AGI|VIT|INT|DEX|LUK) /;

/** The icon for a Paragon node, from its text ("ATK +%d"). */
export function nodeIcon(text: string) {
  const stat = STAT.exec(text);
  if (stat) {
    return html`<svg class="node-icon" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14"
      rx="3" fill="none" stroke="currentColor" stroke-width="1.6"/><text x="12" y="15.2" text-anchor="middle"
      font-size="8" font-weight="700" fill="currentColor">${stat[1]}</text></svg>`;
  }
  const name = RULES.find(([pattern]) => pattern.test(text))?.[1] ?? "star";
  return html`<svg class="node-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${raw(PATHS[name])}" fill="none"
    stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}
