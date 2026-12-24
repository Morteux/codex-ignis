/**
 * T5614 (owner, 2026-12-24, T5607): completed tradition trees of the empire.
 *
 * The user marks the trees the empire has completed (js/tradition-data.js, from the game files). Rules:
 *  - at most MAX_TRADITION_TREES (7, @max_tradition_trees of the game);
 *  - a tree is offered only when its game `potential` holds for the empire (ethics, authority, civics, origin, species,
 *    nomadic and the other marked trees); ascension perks are not modelled, so those conditions never block;
 *  - at most one tree of an ascension path (each path perk of the game forbids the others).
 * A marked tree meets every "tradition" rule naming it (js/building-requirements.js): edicts, policies, buildings, jobs.
 */

import { buildingRequirementsMet, unmetRequirements } from "./building-requirements.js";
import { TRADITION_TREES, MAX_TRADITION_TREES } from "./tradition-data.js";

export { TRADITION_TREES, MAX_TRADITION_TREES };

const TREES_BY_ID = new Map(TRADITION_TREES.map((tree) => [tree.id, tree]));

export function getTraditionTree(id) {
  return TREES_BY_ID.get(id) || null;
}

/**
 * Why `tree` cannot be in the list of marked trees `chosen` (ids, with or without the tree) for the empire `ctx`, or null
 * when it can: { reason: "requirements", rules } | { reason: "ascension", other } | { reason: "limit" } (7 other trees).
 */
export function traditionTreeBlock(tree, ctx, chosen = []) {
  const others = chosen.filter((id) => id !== tree.id && TREES_BY_ID.has(id));
  const treeCtx = { ...ctx, traditionIds: others };
  if (!buildingRequirementsMet(tree, treeCtx)) return { reason: "requirements", rules: unmetRequirements(tree, treeCtx) };
  if (tree.ascension) {
    const other = others.find((id) => TREES_BY_ID.get(id).ascension);
    if (other) return { reason: "ascension", other };
  }
  if (others.length >= MAX_TRADITION_TREES) return { reason: "limit" };
  return null;
}

/**
 * Normalises a list of marked trees for the empire: unknown, repeated or no longer valid ids are dropped (never replaced),
 * in the order they were given, up to the limit. Returns { traditionIds, removed } (traditionIds in the game's order).
 */
export function resolveTraditions(traditionIds, ctx) {
  const wanted = [...new Set(Array.isArray(traditionIds) ? traditionIds.filter((id) => typeof id === "string") : [])];
  let kept = [];
  // A tree can need another one to be absent (Modularity / Nanotech / Virtuality): checked against the trees kept so far,
  // then again against the final list.
  wanted.forEach((id) => {
    const tree = TREES_BY_ID.get(id);
    if (tree && !traditionTreeBlock(tree, ctx, [...kept, id])) kept.push(id);
  });
  kept = kept.filter((id) => !traditionTreeBlock(TREES_BY_ID.get(id), ctx, kept));
  const order = TRADITION_TREES.map((tree) => tree.id).filter((id) => kept.includes(id));
  return { traditionIds: order, removed: wanted.filter((id) => !kept.includes(id)) };
}
