/**
 * Simulator text helpers shared by the planet simulator (js/planet-sim-text.js), the Edicts tab
 * (js/edicts-ui.js) and the Sucursales tab (js/branch-offices-ui.js) (P23.9): signed numbers and
 * percentages, and resource and job names. Only depends on the i18n strings and the base data, so
 * any module can import it without pulling in the simulator.
 */

import { t } from "./i18n.js";
import { JOBS, RESOURCES } from "./planet-data.js";
import { GAME_JOBS, JOB_CATEGORY_PARENTS } from "./game-job-data.js";

/** "−" (U+2212) for negative values, "+" otherwise. */
export const sign = (value) => (value < 0 ? "−" : "+");
/** Signed number: +2, −0.5. */
export const num = (value) => `${sign(value)}${Math.abs(value)}`;
/** Signed percentage of a fraction, two decimals at most: 0.125 → +12.5%. */
export const pct = (fraction) => `${sign(fraction)}${Math.round(Math.abs(fraction) * 10000) / 100}%`;

/** Resource name in `lang`; the id itself if it is not a resource. */
export function resourceName(lang, resourceId) {
  return RESOURCES[resourceId] ? t(lang, RESOURCES[resourceId].i18nKey) : resourceId;
}

/** Jobs of an economic category and its subcategories ("planet_researchers"), without the swaps and the drones of the same job. */
function categoryJobs(category) {
  const inside = (cat) => { while (cat && cat !== category) cat = JOB_CATEGORY_PARENTS[cat]; return cat === category; };
  const own = Object.entries(GAME_JOBS).filter(([, job]) => !job.swapOf && inside(job.cat)).map(([id]) => id);
  const main = own.filter((id) => GAME_JOBS[id].gestalt);
  return (main.length ? main : own).slice(0, 3);
}

/** Job name in `lang` (JOBS has every game job once the simulator state is loaded). */
export function jobName(lang, jobId) {
  if (jobId.startsWith("@")) return categoryJobs(jobId.slice(1)).map((id) => jobName(lang, id)).join(", ") || jobId;
  return JOBS[jobId] ? t(lang, JOBS[jobId].i18nKey) : jobId;
}
