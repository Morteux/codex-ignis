/**
 * Reglas de apilado de modificadores por versión de datos (P8.3).
 *
 * Cada categoría de modificador (ver el panel "Modificadores activos" de
 * planet-sim.js) tiene aquí su regla: cómo se combinan entre sí los
 * modificadores de esa categoría (`combine`) y el límite inferior del factor
 * resultante (`floor`). El cálculo de computeTotals() y el panel de
 * modificadores leen estas reglas en vez de tenerlas escritas en el código,
 * de modo que una versión nueva del juego (otro rulesetId) puede cambiarlas sin
 * tocar la lógica.
 *
 *  - combine: "add"      → los valores se suman y el factor es 1 + suma.
 *             "multiply" → el factor es el producto de (1 + valor).
 *  - floor: el factor nunca baja de este valor (0 = una eficacia −150 % no
 *    produce recursos negativos).
 *  - pool: categorías que comparten un mismo montón de valores antes de
 *    combinarse (la eficacia de designación, edificios y estrato es un solo
 *    montón).
 *  - appliesTo: sobre qué cantidad actúa (texto i18n en `stacking`).
 *
 * ── Procedencia ─────────────────────────────────────────────────────────
 * Estado `unverified`: la wiki 4.5 no describe la fórmula de apilado (solo
 * dice que las subcategorías de empleo heredan los multiplicadores de su
 * categoría padre y solo algunas heredan los aditivos), así que las reglas
 * son las que el simulador ya usaba (todo aditivo, factor mínimo 0). No es una
 * regla del juego confirmada: revisar en P14 con los archivos del juego.
 *
 * Simplificación conocida: no se modela la herencia entre categorías de
 * empleo (p. ej. las Mega-Forjas también afectan a los Trabajadores de
 * fábrica extraños).
 */

import { CURRENT_RULESET_ID } from "./data-version.js";

const rule = (combine, floor, stacking, appliesTo, pool) => ({ combine, floor, stacking, appliesTo, ...(pool ? { pool } : {}) });

// T2530: the same rules for 4.6.0 (the stamp of new saves) and 4.5.2 (planets saved before); see the end of the object.
const STACKING_RULES = {
  "stellaris-pc-4.6.0": {
    jobFlat: rule("add", null, "modifierStackJobFlat", "jobUnitOutput"),
    jobEfficiency: rule("add", 0, "modifierStackJobEfficiency", "positiveJobOutput", "jobEfficiencyPool"),
    stratumEfficiency: rule("add", 0, "modifierStackJobEfficiency", "positiveJobOutput", "jobEfficiencyPool"),
    // T2528: % of the output of a stratum's jobs (step 4, like jobResourceMult), no longer part of the efficiency pool.
    stratumOutput: rule("add", null, "modifierStackJobResourceMult", "jobProducedResource"),
    jobUpkeep: rule("add", 0, "modifierStackJobUpkeep", "jobUpkeep"),
    jobResourceMult: rule("add", null, "modifierStackJobResourceMult", "jobProducedResource"),
    upkeepMult: rule("add", 0, "modifierStackUpkeepMult", "upkeep"),
    stabilityEffect: rule("add", null, "modifierStackStabilityEffect", "jobProducedResource"),
    tradeConversion: rule("add", null, "modifierStackTradeConversion", "jobTradeOutput"),
    resourceMult: rule("add", null, "modifierStackResourceMult", "totalPositiveProduction"),
    resourceFlat: rule("add", null, "modifierStackExternal", "externalIncome"),
    flat: rule("add", null, "modifierStackFlat", "monthlyTotal"),
    conditionFlat: rule("add", null, "modifierStackConditionFlat", "conditions"),
    popUpkeep: rule("add", null, "modifierStackPopUpkeep", "pops"),
    popUpkeepMult: rule("add", 0, "modifierStackPopUpkeepMult", "pops"),
    popOutput: rule("add", null, "modifierStackPopOutput", "pops")
  }
};
// T6202: 4.6.2 (the current data set, the stamp of new saves) keeps the same engine rules.
STACKING_RULES["stellaris-pc-4.6.2"] = STACKING_RULES["stellaris-pc-4.6.0"];
STACKING_RULES["stellaris-pc-4.5.2"] = STACKING_RULES["stellaris-pc-4.6.0"];

/** Orden en que computeTotals() aplica los pasos (claves i18n de la lista del panel). */
const CALCULATION_ORDER = {
  "stellaris-pc-4.6.0": ["modifierOrder1", "modifierOrder2", "modifierOrder3", "modifierOrder4", "modifierOrder4a", "modifierOrder4b", "modifierOrder5", "modifierOrder6", "modifierOrder7"]
};
CALCULATION_ORDER["stellaris-pc-4.6.2"] = CALCULATION_ORDER["stellaris-pc-4.6.0"];

export function getStackingRules(rulesetId) {
  return STACKING_RULES[rulesetId] || STACKING_RULES[CURRENT_RULESET_ID];
}

export function getCalculationOrder(rulesetId) {
  return CALCULATION_ORDER[rulesetId] || CALCULATION_ORDER[CURRENT_RULESET_ID];
}

/** Valor combinado (como fracción) de una lista de modificadores según la regla: suma, o producto de (1+v) menos 1. */
export function combineFraction(stackingRule, values) {
  if (!values.length) return 0;
  if (stackingRule.combine === "multiply") return values.reduce((product, value) => product * (1 + value), 1) - 1;
  return values.reduce((sum, value) => sum + value, 0);
}

/** Factor final (1 + fracción) respetando el límite inferior de la regla, si lo tiene. */
export function stackFactor(stackingRule, values) {
  const factor = 1 + combineFraction(stackingRule, values);
  return stackingRule.floor == null ? factor : Math.max(stackingRule.floor, factor);
}
