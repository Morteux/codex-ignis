/**
 * Requisitos de construcción de los edificios (ética, autoridad, civismos,
 * designación, tipo de cuerpo celeste, nivel del capital).
 *
 * Fuente: columna "Requirements" de las páginas de edificios de la wiki
 * (Buildings, Unity, Research, Industry y Resource buildings). Cada edificio
 * de planet-data.js puede traer `requires: [regla, ...]`; el edificio solo
 * está disponible si se cumplen TODAS. Las reglas disponibles:
 *   { type: "notGestalt" }                   no con Consciencia gestalt
 *   { type: "gestalt" }                      solo con Consciencia gestalt (P20)
 *   { type: "usesPriestJobs", value: bool }  "Uses Priest jobs" de la wiki:
 *                                            individualista y espiritualista
 *   { type: "usesConsumerGoods" }            "Empire uses Consumer Goods": no gestalt
 *                                            (la wiki dice que los empleos gestalt
 *                                            usan energía en vez de bienes de consumo)
 *   { type: "ethic", ids: [...] }            alguna de esas éticas elegida (la fanática cumple
 *                                            también el requisito de su versión base)
 *   { type: "notEthic", ids: [...] }         ninguna de esas éticas elegida
 *   { type: "authority", ids: [...] }        la autoridad elegida es alguna de esas
 *   { type: "notAuthority", ids: [...] }     la autoridad elegida no es ninguna de esas
 *   { type: "civic", keys: [...] }           alguno de esos principios elegido
 *   { type: "notCivic", keys: [...] }        ninguno de esos principios elegido
 *   { type: "notDesignation", ids: [...] }   designación planetaria no es ninguna de esas
 *   { type: "notCelestial", ids: [...] }     tipo de cuerpo celeste no es ninguno de esos
 *   { type: "celestial", ids: [...] }       tipo de cuerpo celeste es alguno de esos (P7.9)
 *   { type: "notSpecies", ids: [...] }       el tipo de especie no es ninguno de esos (P7.9)
 *   { type: "federation" } / { type: "notFederation" }   (P16) exige / está bloqueado por una federación; no se modelan, así que la primera nunca se cumple y la segunda siempre
 *   { type: "notAll", rules: [...] }         no se cumplen TODAS esas reglas a la vez (P10.10: p. ej.
 *                                            Pescadores en un mundo de clima húmedo)
 *   { type: "capitalTier", min: n }          nivel del edificio capital en números (I = 1 ... V = 5)
 *   { type: "branch", value: "legal"|"illegal" }  P19: branch office legality (ctx.branchLegality)
 *   { type: "anyOf", rules: [...] }          P19: one of the rules is met (an unmodelled one counts as met)
 *   { type: "species" | "ethicExact" | "building" | "zone" | "designation" | "planetModifier", ids }   T5101: species type,
 *                                            exactly one of those ethics, an active building, specialization, designation or
 *                                            planet modifier
 *   { type: "edict", ids }                  one of those edicts is active (ctx.edictIds, only in swapContext)
 *   { type: "empireCapital" }                T5107: this planet is the capital of the empire
 *   { type: "tradition", ids, i18nKey? }     T5614: one of those tradition trees is completed (ctx.traditionIds,
 *                                            js/tradition-data.js); i18nKey names the tradition for the card
 *   { type: "all", rules } / { type: "not", rule }   T5101: groups; { type: "swap", id }: conditions of a job swap met
 *   { type: "origin", ids, i18nKey } / { type: "notOrigin", ids, i18nKey }   P10.6: the empire origin is (not) one of
 *                                            those (ctx.originId; only Wilderness is modelled, see ORIGINS)
 *
 * Simplificaciones deliberadas (documentadas, no inventadas):
 *  - T5614: every technology counts as researched but the repeatable ones and the ones only an event gives
 *    (tools/extract/sim_conditions.py turns them into rules when it builds the data). Population requirements are ignored.
 *  - Los requisitos de origen (Moradores del vacío, Grilletes rotos...), de
 *    federación ("A Union of Faith") y de capital especial (Command Center)
 *    no se aplican: no se modelan aquí. P10.6: el origen Wilderness sí
 *    (reglas "origin" / "notOrigin").
 *    P10.10: los que la wiki marca (no Naturaleza salvaje, no Command Center,
 *    acción astral, trato con los Caravaneros, "Empire uses food") se
 *    muestran como `{ type: "unmodelled" }`, sin bloquear.
 *  - "Uses Priest jobs" se evalúa solo con la ética Espiritualista (normal o
 *    fanática), sin la rama de la federación.
 */

import { ethicsSatisfy, GESTALT_CONSCIOUSNESS } from "./empire-data.js";

function isGestalt(ctx) {
  return ethicsSatisfy(ctx.ethicIds || [], GESTALT_CONSCIOUSNESS.id);
}

function usesPriestJobs(ctx) {
  return !isGestalt(ctx) && ethicsSatisfy(ctx.ethicIds || [], "spiritualist");
}

function ruleMet(rule, ctx) {
  switch (rule.type) {
    case "notGestalt": return !isGestalt(ctx);
    case "gestalt": return isGestalt(ctx); // P20: only with Gestalt Consciousness (Drone living standard)
    case "nomadic": return !!ctx.nomadic; // T5612: the "Imperio nómada" box (`is_nomadic`)
    case "notNomadic": return !ctx.nomadic;
    case "usesPriestJobs": return usesPriestJobs(ctx) === (rule.value !== false);
    case "usesConsumerGoods": return !isGestalt(ctx);
    case "ethic": return rule.ids.some((id) => ethicsSatisfy(ctx.ethicIds || [], id));
    case "notEthic": return !rule.ids.some((id) => ethicsSatisfy(ctx.ethicIds || [], id));
    case "authority": return rule.ids.includes(ctx.authorityId);
    case "notAuthority": return !rule.ids.includes(ctx.authorityId);
    case "civic": return rule.keys.some((key) => (ctx.civicIds || []).includes(key));
    case "notCivic": return !rule.keys.some((key) => (ctx.civicIds || []).includes(key));
    case "notDesignation": return !rule.ids.includes(ctx.designationId);
    case "notCelestial": return !rule.ids.includes(ctx.celestialTypeId);
    case "celestial": return rule.ids.includes(ctx.celestialTypeId);
    case "notSpecies": return !rule.ids.includes(ctx.speciesType);
    case "origin": return rule.ids.includes(ctx.originId);
    case "notOrigin": return !rule.ids.includes(ctx.originId);
    case "notAll": return !rule.rules.every((inner) => ruleMet(inner, ctx)); // P10.10: blocked only when every inner rule is met
    case "capitalTier": return (ctx.capitalTierNumber || 1) >= rule.min;
    case "branch": return ctx.branchLegality === rule.value; // P19: legal / illegal branch office
    case "anyOf": return rule.rules.some((inner) => ruleMet(inner, ctx)); // P19: "Either: (...)"
    case "unmodelled": return true; // requirement the simulator does not model (origin, planetary feature, planet modifier...): never blocks, only shown
    case "notBlocker": return !rule.ids.some((id) => (ctx.blockerIds || []).includes(id)); // P10.8: an active blocker on the planet
    case "blocker": return rule.ids.some((id) => (ctx.blockerIds || []).includes(id)); // T5611: a deposit placed on the planet (`has_deposit`)
    case "deposit": return (ctx.depositSpecializations || []).includes(rule.specialization); // P10.8: a strategic deposit of this specialization can exist on the body
    case "districtBuildable": return (ctx.districtCaps || {})[rule.district] !== 0; // P10.4: habitat district cap (orbital deposits) not 0
    case "federation": return false; // las federaciones no se modelan: lo que exige una federación no está disponible (P16)
    // T5614: one of those tradition trees is marked as completed in the Empire tab (js/tradition-rules.js)
    case "tradition": return (rule.ids || []).some((id) => (ctx.traditionIds || []).includes(id));
    case "notFederation": return true; // sin federaciones, lo que se bloquea POR una federación siempre está disponible (P16)
    case "ethicExact": return rule.ids.some((id) => (ctx.ethicIds || []).includes(id));
    case "species": return rule.ids.includes(ctx.speciesType);
    case "building": return rule.ids.some((id) => (ctx.buildingIds || []).includes(id));
    case "zone": return rule.ids.some((id) => (ctx.zoneIds || []).includes(id));
    case "designation": return rule.ids.includes(ctx.designationId);
    case "planetModifier": return rule.ids.some((id) => (ctx.planetModifierIds || []).includes(id));
    case "edict": return rule.ids.some((id) => (ctx.edictIds || []).includes(id));
    case "empireCapital": return !!ctx.empireCapital; // this planet is the capital of the empire
    case "swap": return !!ctx.swapMet?.(rule.id); // conditions of a job swap (js/job-swaps.js)
    case "all": return rule.rules.every((inner) => ruleMet(inner, ctx));
    case "not": return !ruleMet(rule.rule, ctx);
    case "specialistSubject": return ctx.specialistSubjectType === rule.value; // T5601: subject type chosen for the overlord holdings
    case "branchPresent": return !!ctx.branchOfficePresent; // T5601: a branch office acts on this planet
    default: return true;
  }
}

/**
 * T5102: a condition of something the game gives (job output, job swap, building effect). Unlike a requirement, what the
 * simulator does not model is never met.
 */
export function ruleHolds(rule, ctx) {
  switch (rule.type) {
    case "unmodelled": return false;
    case "anyOf": return rule.rules.some((inner) => ruleHolds(inner, ctx));
    case "all": return rule.rules.every((inner) => ruleHolds(inner, ctx));
    case "not": return !ruleHolds(rule.rule, ctx);
    default: return ruleMet(rule, ctx);
  }
}

/** ¿Cumple el edificio todos sus requisitos con el contexto dado { ethicIds, authorityId, civicIds, designationId, celestialTypeId, capitalTierIndex }? */
export function buildingRequirementsMet(building, ctx) {
  return (building.requires || []).every((rule) => ruleMet(rule, ctx));
}

/** Reglas del elemento (edificio, designación...) que NO se cumplen con el contexto dado. */
export function unmetRequirements(item, ctx) {
  return (item.requires || []).filter((rule) => !ruleMet(rule, ctx));
}

/** Requisitos no modelados del elemento (se muestran al usuario, nunca bloquean); también los que van dentro de un "anyOf" (P19). */
export function unmodelledRequirements(item) {
  const collect = (rules) => rules.flatMap((rule) => (rule.type === "unmodelled" ? [rule] : rule.type === "anyOf" || rule.type === "all" ? collect(rule.rules) : []));
  return collect(item.requires || []);
}

/** Clave estable del contexto (para saber si ha cambiado algo relevante). */
export function requirementContextKey(ctx) {
  return [
    (ctx.ethicIds || []).join(","),
    ctx.authorityId,
    ctx.originId,
    !!ctx.nomadic, // T5613
    [...(ctx.civicIds || [])].sort().join(","),
    ctx.designationId,
    ctx.celestialTypeId,
    ctx.speciesType,
    ctx.capitalTierNumber,
    ctx.empireCapital,
    (ctx.traditionIds || []).join(","), // T5614
    (ctx.zoneIds || []).join(","),
    JSON.stringify(ctx.districtCaps || {})
  ].join("|");
}
