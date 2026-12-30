import { html } from "hono/html";
import type { ActRespawn } from "./acts.ts";
import type { Theme } from "./rifts.ts";
import type { RespawnTimer } from "./store.ts";

// Each respawn timer counts down to when its monster is back.
export const RESPAWN_SCRIPT = `const timers = document.querySelectorAll("[data-back]");
const show = () => timers.forEach(el => {
  const left = Math.max(0, Math.floor((Number(el.dataset.back) - Date.now()) / 1000));
  const h = Math.floor(left / 3600), m = Math.floor(left / 60) % 60, s = String(left % 60).padStart(2, "0");
  el.textContent = !left ? "any moment now" : "in " + (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + s;
});
show();
setInterval(show, 1000);`;

/** How long a slow spawn takes to come back, in hours from 3 hours on: "20–30 min", "4–4.5 hours". */
export function waitText(spawn: ActRespawn) {
  const [shortest, longest] = spawn.minutes;
  const hours = shortest >= 180;
  const [low, high] = [shortest, longest].map((minutes) => hours ? Math.round(minutes / 6) / 10 : minutes);
  return `${low === high ? low : `${low}–${high}`} ${hours ? "hours" : "min"}`;
}

/** Whether a slow spawn's monsters are all alive, or how many are and when the next is back, from the dead ones'
 * `timers` (the soonest back first). RESPAWN_SCRIPT counts the time down. It gives no numbers on a map that's Crowded by
 * its featured `theme`, which can have more of them than the spawn's amount. */
export function respawnStatus(spawn: ActRespawn, timers: RespawnTimer[], theme?: Theme) {
  const crowded = theme?.name === "Crowded";
  const dead = timers.filter((timer) => timer.map === spawn.map && timer.mobId === spawn.mob);
  const left = dead.length ? Math.max(0, Math.floor((dead[0].respawnAt.getTime() - Date.now()) / 1000)) : 0;
  const [h, m, s] = [Math.floor(left / 3600), Math.floor(left / 60) % 60, String(left % 60).padStart(2, "0")];
  return !dead.length
    ? html`<span class="up">${spawn.amount > 1 ? `All ${crowded ? "" : `${spawn.amount} `}alive` : "Alive"}</span>`
    : html`${spawn.amount === 1 ? "Back " : crowded ? "Next back "
      : `${Math.max(0, spawn.amount - dead.length)} of ${spawn.amount} alive, next back `}<span class="countdown" data-back="${dead[0].respawnAt.getTime()}">${!left ? "any moment now"
      : `in ${h ? `${h}:${String(m).padStart(2, "0")}` : m}:${s}`}</span>`;
}

/** The slow spawns a page shows, with the timers of their dead monsters and the week's featured maps. */
export interface SlowSpawns {
  spawns: ActRespawn[];
  timers: RespawnTimer[];
  themes: Map<string, Theme>;
}

export const NO_SLOW_SPAWNS: SlowSpawns = { spawns: [], timers: [], themes: new Map() };
