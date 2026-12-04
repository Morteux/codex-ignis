/**
 * Job engine (T5102, GDD §6.1). Data: js/game-job-data.js, generated from the game files.
 *
 * - registerSwapJobs(): at load, every game job joins JOBS (js/planet-data.js); the jobs already there keep their name key.
 * - baseJob(jobId): a job that only exists as a swap is created as its base job (Educator → Enforcer); the swap conditions
 *   decide what it becomes.
 * - empireJob(jobId, ctx): the job that takes its place in this empire (the drones of a gestalt empire).
 * - resolveJobSwaps(ctx): for each base job, the swaps whose conditions are met; the highest weight wins (ties: data order).
 * - jobGives(jobId, ctx): resources, stats (stability, crime...) and % of job output of one staffed job under the conditions
 *   of the planet. A swapped job uses the data of its base job.
 * - jobChain(jobId): the jobs whose modifiers it gets, nearest first: itself, the job it replaces, the individualist job of a
 *   drone, and the economic categories ("@planet_farmers").
 *
 * ctx = swapContext() of js/planet-sim-rules.js. A condition the simulator does not model is never met.
 */

import { GAME_JOBS, GAME_JOB_SWAPS, JOB_CATEGORY_PARENTS } from "./game-job-data.js";
import { JOBS } from "./planet-data.js";
import { JOB_CATEGORIES } from "./planetary-features-data.js";
import { ruleHolds } from "./building-requirements.js";

const SWAPS_BY_ID = new Map();
GAME_JOB_SWAPS.forEach((swap) => { if (!SWAPS_BY_ID.has(swap.id)) SWAPS_BY_ID.set(swap.id, swap); });

/** Drone job → individualist jobs it takes the place of. */
const DRONE_OF = {};
Object.entries(GAME_JOBS).forEach(([id, job]) => { if (job.gestalt) DRONE_OF[job.gestalt] = [...(DRONE_OF[job.gestalt] || []), id]; });

/** Hive swaps of the Coordinator: the simulator data names the Synapse Drone for a hive. */
const ALSO_GETS = { choirsymbiont: ["synapse_drone"], chronicle_drone: ["synapse_drone"] };

const chains = new Map();
export function jobChain(jobId) {
  if (!chains.has(jobId)) {
    const jobs = [jobId, ...(ALSO_GETS[jobId] || [])];
    for (let i = 0; i < jobs.length; i += 1) {
      const id = jobs[i];
      [GAME_JOBS[id]?.swapOf, ...(DRONE_OF[id] || [])].forEach((next) => { if (next && !jobs.includes(next)) jobs.push(next); });
    }
    const categories = [];
    for (let cat = GAME_JOBS[jobId]?.cat; cat; cat = JOB_CATEGORY_PARENTS[cat]) categories.push(`@${cat}`);
    chains.set(jobId, { jobs, categories });
  }
  return chains.get(jobId);
}

let registered = false;
export function registerSwapJobs() {
  if (registered) return;
  registered = true;
  Object.entries(GAME_JOBS).forEach(([id, job]) => {
    JOBS[id] = { i18nKey: JOBS[id]?.i18nKey || `gn:jobs/${job.game}`, img: job.img, stratum: job.stratum, ...(job.swapOf ? { swapOf: job.swapOf } : {}) };
  });
  Object.values(JOB_CATEGORIES).forEach((jobs) => {
    const own = [...jobs];
    Object.keys(GAME_JOBS).forEach((id) => { if (!jobs.includes(id) && jobChain(id).jobs.some((job) => own.includes(job))) jobs.push(id); });
  });
}

export const baseJob = (jobId) => GAME_JOBS[jobId]?.swapOf || jobId;
/** Job the empire has instead of `jobId`: the drone of a gestalt empire, the elite Enforcer of a Dystopian Society. */
export function empireJob(jobId, ctx) {
  if (ctx.gestalt) return GAME_JOBS[jobId]?.gestalt || jobId;
  return (ctx.civicIds || []).includes("civicDystopianSociety") && GAME_JOBS[`dystopian_${jobId}`] ? `dystopian_${jobId}` : jobId;
}

/** Conditions of a swap met (js/building-requirements.js asks for the { type: "swap" } rules through ctx). */
const swapMet = (swap, ctx) => !!swap && swap.requires.every((rule) => ruleHolds(rule, withSwaps(ctx)));
const withSwaps = (ctx) => (ctx.swapMet ? ctx : { ...ctx, swapMet: (id) => swapMet(SWAPS_BY_ID.get(id), ctx) });

export function swapRuleMet(rule, ctx) {
  return ruleHolds(rule, withSwaps(ctx));
}

/** Winning swap per base job: { [base job id]: { winner, met: [swaps by weight] } }. */
export function resolveJobSwaps(ctx) {
  const result = {};
  GAME_JOB_SWAPS.forEach((swap) => {
    if (!swapMet(swap, ctx)) return;
    result[swap.base] = result[swap.base] || { winner: null, met: [] };
    result[swap.base].met.push(swap);
  });
  Object.values(result).forEach((entry) => {
    entry.met.sort((a, b) => b.weight - a.weight); // stable: data order on ties
    entry.winner = entry.met[0];
  });
  return result;
}

/** Base job id -> winning swapped job id. */
export function swapMap(resolved) {
  return Object.fromEntries(Object.entries(resolved).map(([base, entry]) => [base, entry.winner.id]));
}

/** Swap `jobId` as a job of `base` (some swaps have two bases), or undefined. */
export function swapOfBase(jobId, base) {
  return GAME_JOB_SWAPS.find((swap) => swap.id === jobId && swap.base === base);
}

const add = (target, values, factor = 1) => Object.entries(values || {}).forEach(([key, value]) => { target[key] = Math.round(((target[key] || 0) + value * factor) * 1e6) / 1e6; });

/**
 * What one staffed job gives: { out: { resource: amount }, scaled: { resource: amount }, stats, pct, eff, info } (eff: what it
 * changes on the other jobs and pops). `scaled` is the
 * part that depends on the staffed jobs with a tag (ctx.tagPops, Thermotechnic Mentor). `base`: the job it is a swap of.
 */
export function jobGives(jobId, ctx, base = baseJob(jobId)) {
  const total = { out: {}, scaled: {}, stats: {}, pct: {}, eff: {}, info: {} };
  const full = withSwaps(ctx);
  (GAME_JOBS[base]?.gives || []).forEach((entry) => {
    if (entry.when && !ruleHolds(entry.when, full)) return;
    if (entry.per) {
      add(total.scaled, entry.out, Math.min(entry.per.max, ctx.tagPops?.[entry.per.tag] || 0));
      return;
    }
    add(total.out, entry.out);
    add(total.stats, entry.stats);
    add(total.pct, entry.pct);
    add(total.eff, entry.eff);
    add(total.info, entry.info);
  });
  return total;
}

/** Tags of a job (a swapped job has the ones of its base job). */
export const jobTags = (jobId) => GAME_JOBS[baseJob(jobId)]?.tags || [];

const needsUnmodelled = (rule, ctx) => {
  if (rule.type === "unmodelled") return true;
  if (rule.type === "anyOf" || rule.type === "all") return rule.rules.some((inner) => needsUnmodelled(inner, ctx));
  if (rule.type === "swap") return blockedByUnmodelled(SWAPS_BY_ID.get(rule.id), ctx);
  return false;
};
const unmetRules = (swap, ctx) => swap.requires.filter((rule) => !swapRuleMet(rule, ctx));

/** Every unmet condition of the swap involves one the simulator does not model: it could apply in the game. */
export function blockedByUnmodelled(swap, ctx) {
  if (!swap) return false;
  const unmet = unmetRules(swap, ctx);
  return unmet.length > 0 && unmet.every((rule) => needsUnmodelled(rule, ctx));
}

/** Swaps of these base jobs that are not applied only because of conditions the simulator does not model. */
export function unappliedSwaps(baseIds, ctx) {
  return GAME_JOB_SWAPS.filter((swap) => baseIds.includes(swap.base) && blockedByUnmodelled(swap, ctx));
}

/** Unmodelled conditions inside a rule list (flattened, swaps followed). */
export function unmodelledSwapRules(rules, ctx) {
  return rules.flatMap((rule) => {
    if (rule.type === "unmodelled") return [rule];
    if (rule.type === "anyOf" || rule.type === "all") return unmodelledSwapRules(rule.rules, ctx);
    if (rule.type === "swap") { const other = SWAPS_BY_ID.get(rule.id); return other ? unmodelledSwapRules(unmetRules(other, ctx), ctx) : []; }
    return [];
  });
}
