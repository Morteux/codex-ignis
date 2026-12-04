/**
 * What a building gives on this planet (T5102, GDD §4.3). Data: js/game-building-data.js, generated from the game files.
 *
 * buildingGives(building, ctx) adds the `conditional` entries whose condition holds to the unconditional fields. ctx =
 * effectContext() of js/planet-sim-rules.js; a condition the simulator does not model is never met. Fields of one copy:
 *  - jobs { job: ×100 }, housing and amenities (×100), upkeep and produces { resource: amount }, stability, crime and happiness
 *    (points), defenseArmies, navalCapacity.
 *  - jobModifiers { job: { resource: amount per staffed job } }, jobEfficiency and jobUpkeepMult { job: fraction }: a key
 *    "@category" is an economic category of jobs and "all" every job.
 *  - stratumOutput / stratumEfficiency { stratum: fraction }, jobResourcePct { resource or "all": % of what jobs produce },
 *    resourceMult { resource: fraction of the monthly production }, upkeepMult { buildings, districtEnergy: fraction }.
 *  - amenitiesPct, housingPct, crimePct, amenitiesUsagePct, housingUsagePct and popUpkeepPct (%).
 *  - automated { job: fraction of its jobs that need no pops }, perNeuralChips { resource or jobResourcePct: per 100 chips },
 *    maxDistricts { district group: more districts }, maxDistrictsAdd (Synaptic Lathe), perBlocker { jobs }.
 *  - info { game modifier: value }: not computed, shown on the card.
 */

import { ruleHolds } from "./building-requirements.js";

const isObject = (value) => value && typeof value === "object";
const clean = (value) => Math.round(value * 1e6) / 1e6;

function merge(target, source) {
  Object.entries(source).forEach(([key, value]) => {
    if (isObject(value)) target[key] = merge({ ...target[key] }, value);
    else target[key] = clean((target[key] || 0) + value);
  });
  return target;
}

export function buildingGives(building, ctx) {
  if (!building.conditional) return building;
  const { conditional, ...total } = building;
  conditional.forEach(({ when, ...effects }) => { if (ruleHolds(when, ctx)) merge(total, effects); });
  return total;
}
