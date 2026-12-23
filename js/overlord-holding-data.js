/**
 * Overlord holdings (T5601): buildings the OVERLORD builds on a colony of its subject (the empire of this planet).
 *
 * Source: game files 4.6.0. `common/buildings/15_overlord_holdings.txt` (`owner_type = subject_holding`, `potential`,
 * `allow`, `planet_limit` / `empire_limit`), `common/defines/00_defines.txt` (BASE_PLANET_SUBJECT_HOLDING_BUILDING_SLOTS
 * = 0, MAX_PLANET_SUBJECT_HOLDING_BUILDING_SLOTS = 4), `common/agreement_term_values/00_agreement_term_values.txt`
 * (term `subject_holdings_limit`, values 0–4: `subject_holding_target_max_buildings_add`) and
 * `common/governments/civics/03_corporate_civics.txt` (Franchising: `subject_holding_owner_max_buildings_add = 1`).
 *
 * What a holding gives on the planet stays in js/game-building-data.js (generated, category "holding"); this module only
 * adds who may build it. In the game the `potential` and `allow` triggers are read from the subject's planet: `owner`
 * is the subject (this empire), `owner.overlord` the overlord. Every rule here has a `scope`:
 *  - "owner": evaluated with the overlord chosen in the tab (authority, ethics, civics, origin);
 *  - "host": evaluated with this planet and its empire (js/planet-sim-rules.js requirementContext), plus
 *    `specialistSubjectType` (the subject type chosen in the tab) and `branchOfficePresent`.
 * Technologies of the overlord count as researched (Requisitoriums), as everywhere else; what the simulator does not
 * model is an `unmodelled` rule: shown, never blocking.
 */

/** Holding building slots of a colony: base 0, at most 4 (defines). */
export const HOLDING_MAX_SLOTS = 4;
/** Values of the agreement term "Holdings limit" (`subject_holdings_limit_0` … `_4`). */
export const HOLDING_LIMIT_TERMS = [0, 1, 2, 3, 4];
/** Overlord civics that add holding slots on every subject planet (`subject_holding_owner_max_buildings_add`). */
export const HOLDING_SLOT_CIVICS = { civicFranchising: 1 };

/** Specialist subject types (`common/specialist_subject_types`), for the holdings that need one. */
export const SPECIALIST_SUBJECT_TYPES = [
  { id: "prospectorium", i18nKey: "gn:specialist_subject_types/specialist_prospectorium" },
  { id: "bulwark", i18nKey: "gn:specialist_subject_types/specialist_bulwark" },
  { id: "scholarium", i18nKey: "gn:specialist_subject_types/specialist_scholarium" }
];

/**
 * Overlord origins the holdings ask for (`has_origin` of `owner.overlord`). The empire profiles only model Wilderness
 * (js/empire-data.js ORIGINS), so the overlord's origin is chosen in the tab.
 */
export const OVERLORD_ORIGINS = [
  { id: "wilderness", i18nKey: "originWilderness" },
  { id: "progenitorHive", i18nKey: "gn:origins/origin_progenitor_hive" },
  { id: "treeOfLife", i18nKey: "gn:origins/origin_tree_of_life" },
  { id: "lithoid", i18nKey: "gn:origins/origin_lithoid" },
  { id: "toxicKnights", i18nKey: "gn:origins/origin_toxic_knights" }
];

const owner = (rule) => ({ ...rule, scope: "owner" });
const host = (rule) => ({ ...rule, scope: "host" });
const ownerCivic = (...keys) => owner({ type: "civic", keys });
const ownerOrigin = (id) => owner({ type: "origin", ids: [id], i18nKey: OVERLORD_ORIGINS.find((origin) => origin.id === id).i18nKey });
const hostNotCivic = (...keys) => host({ type: "notCivic", keys });
const hostNotMachine = host({ type: "notAuthority", ids: ["machineIntelligence"] });
const hostNotWilderness = host({ type: "notOrigin", ids: ["wilderness"], i18nKey: "reqNotWildernessOrigin" });
const hostCapital = host({ type: "empireCapital" });
const hostSubject = (value) => host({ type: "specialistSubject", value });
const hostUnmodelled = (i18nKey) => host({ type: "unmodelled", i18nKey });
const ownerUnmodelled = (i18nKey) => owner({ type: "unmodelled", i18nKey });
/** `is_artificial = no`: planet classes with `is_artificial_planet = yes` (ring worlds, habitats, the Synaptic Lathe). */
const ARTIFICIAL = ["ringworld", "shatteredRingworld", "habitat", "synapticLathe"];
const hostNotBody = (...ids) => host({ type: "notCelestial", ids: [...ids, ...ARTIFICIAL] });
/** `is_homicidal` (scripted trigger): these civics (the Behemoth menace perk is not modelled). */
const HOMICIDAL_CIVICS = ["civicFanaticPurifiers", "civicMachineTerminator", "civicDevouringSwarm", "civicScorchedEarth", "civicHiveScorchedEarth"];

/** Rules of each holding (game id, as in js/game-building-data.js). Absent = no rule. */
export const HOLDING_RULES = {
  holding_garrison: [],
  holding_orbital_assembly_complex: [hostNotBody()],
  holding_propaganda_office: [hostNotWilderness, hostCapital],
  holding_satellite_campus: [hostNotWilderness],
  holding_emporium: [hostNotWilderness, owner({ type: "notAuthority", ids: ["machineIntelligence", "hiveMind"] })],
  holding_aid_agency: [hostNotWilderness, owner({ type: "notCivic", keys: HOMICIDAL_CIVICS }), owner({ type: "notEthic", ids: ["xenophobe"] })],
  holding_energy_requisitorium: [],
  holding_material_requisitorium: [],
  holding_produce_requisitorium: [],
  holding_splinter_hive: [hostNotWilderness, owner({ type: "authority", ids: ["hiveMind"] }), owner({ type: "notOrigin", ids: ["wilderness"], i18nKey: "holdingReqOwnerNotWilderness" }),
    hostUnmodelled("holdingReqFreeDistrict"), hostUnmodelled("branchReqPops2500")],
  holding_distributed_processing: [hostNotWilderness, owner({ type: "authority", ids: ["machineIntelligence"] }), owner({ type: "notCivic", keys: ["civicMachineServitor"] })],
  holding_offspring_nest: [hostNotWilderness, owner({ type: "authority", ids: ["hiveMind"] }), ownerOrigin("progenitorHive")],
  holding_offworld_foundry: [hostNotWilderness, hostSubject("prospectorium")],
  holding_overlord_vigil_command: [hostNotWilderness, hostCapital, hostSubject("bulwark")],
  holding_parasitic_algorithms: [hostCapital, hostSubject("scholarium")],
  holding_noble_vacation_homes: [ownerCivic("civicAristocraticElite")],
  holding_dread_outpost: [hostNotWilderness, ownerCivic("civicReanimatedArmies"), hostNotCivic("civicReanimatedArmies"), hostNotMachine],
  holding_communal_housing_outreach: [ownerCivic("civicSharedBurdens"), hostNotCivic("civicSharedBurdens")],
  holding_idyllic_bloom: [ownerCivic("civicIdyllicBloom", "civicHiveIdyllicBloom"), hostNotBody("gaia", "city", "hive", "machine", "relic"),
    hostUnmodelled("holdingReqIdealPlanet")],
  holding_reemployment_center: [ownerCivic("civicPermanentEmployment"), hostNotCivic("civicPermanentEmployment"), hostNotMachine, hostNotWilderness],
  holding_recruitment_office: [hostNotWilderness, ownerCivic("civicCitizenService")],
  holding_park_ranger_lodge: [ownerCivic("civicEnvironmentalist"), hostNotCivic("civicEnvironmentalist"), hostNotBody("city", "hive", "machine", "relic"),
    hostNotWilderness, hostUnmodelled("holdingReqFreeDistrict")],
  holding_tree_of_life_sapling: [ownerOrigin("treeOfLife"), hostNotBody("city", "machine", "relic"), hostNotWilderness],
  holding_experimental_crater: [ownerOrigin("lithoid")],
  holding_organic_sanctuary: [ownerCivic("civicMachineServitor"), ownerUnmodelled("holdingReqNotForeverCruise"), hostNotMachine, hostNotWilderness],
  holding_franchise_headquarters: [hostNotWilderness, ownerCivic("civicFranchising"), host({ type: "branchPresent" })],
  holding_sacrificial_shrine: [ownerCivic("civicDeathCult", "civicCorporateDeathCult"), hostNotMachine, hostNotWilderness],
  holding_knight_commandery: [hostNotWilderness, ownerOrigin("toxicKnights"), ownerUnmodelled("holdingReqQuestNotAbandoned"), hostCapital, hostUnmodelled("branchReqPops5000")],
  holding_transcendental_retreat: [hostNotWilderness, ownerCivic("civicNaturalDesign", "civicHiveNaturalDesign")],
  holding_wilderness_glade: [ownerOrigin("wilderness"), hostNotWilderness,
    host({ type: "anyOf", rules: [{ type: "notAuthority", ids: ["machineIntelligence"] }, { type: "civic", keys: ["civicMachineServitor"] }] }),
    hostUnmodelled("holdingReqFreeDistrict"), hostUnmodelled("holdingReqWildernessHabitable"), hostUnmodelled("branchReqPops2500")]
};

/** Overlord civics the tab offers (custom overlord): every civic a holding rule names, plus the slot civics. */
export const OVERLORD_CIVICS = (() => {
  const keys = new Set(Object.keys(HOLDING_SLOT_CIVICS));
  const add = (rules) => rules.forEach((rule) => {
    if (rule.scope === "owner" && (rule.type === "civic" || rule.type === "notCivic")) rule.keys.forEach((key) => keys.add(key));
  });
  Object.values(HOLDING_RULES).forEach(add);
  return [...keys].sort();
})();

/** Holding slots of this colony: the agreement term plus the overlord's slot civics, at most HOLDING_MAX_SLOTS. */
export function holdingSlotCount(limitTerm, ownerCivicIds = []) {
  const term = HOLDING_LIMIT_TERMS.includes(limitTerm) ? limitTerm : 0;
  const bonus = Object.entries(HOLDING_SLOT_CIVICS).reduce((sum, [key, amount]) => sum + (ownerCivicIds.includes(key) ? amount : 0), 0);
  return Math.min(HOLDING_MAX_SLOTS, term + bonus);
}

/** Owner and host rules of a holding, split: { owner: { requires }, host: { requires } } (for js/building-requirements.js). */
export function holdingRuleSets(gameId) {
  const rules = HOLDING_RULES[gameId] || [];
  return { owner: { requires: rules.filter((rule) => rule.scope === "owner") }, host: { requires: rules.filter((rule) => rule.scope === "host") } };
}
