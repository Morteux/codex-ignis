/**
 * T5615: save reader of the data version stellaris-pc-4.6.2 (saves of the game "Corona Borealis v4.6.2").
 *
 * Kept as it is when newer data versions are added: each version has its own reader (js/save-import.js lists them) and
 * its own game-key file (keys-stellaris-pc-4.6.2.js, generated). Layout of a 4.6.2 gamestate read here:
 *  - player = { { name country } }: the first player is the imported empire;
 *  - country = { <id> = { ethos = { ethics = { … } } government = { authority civics = { … } origin } founder_species_ref
 *    active_policies = { { policy selected } … } edicts = { { edict … } … } traditions = { … } ascension_perks = { … }
 *    tech_status = { technology level … } modules = { standard_species_rights_module = { primary = { living_standard } } } } };
 *  - species_db = { <ref> = { traits = { trait … } } }.
 * The empire name is the one of `meta` (the name the game shows).
 *
 * readEmpire() returns { name, config, notes }: `config` has the shape of an Architect empire profile
 * (js/empire-profiles.js) with Architect ids; `notes` lists what was not read, each { field, reason, keys }:
 *  - reason "unknown": game keys with no Architect equivalent (they are dropped, never guessed);
 *  - reason "partialTree": tradition trees adopted but not completed (Architect marks completed trees only);
 *  - reason "notModelled": data Architect does not model (ascension perks, species traits) or models in another way
 *    (technologies: Architect counts every technology as researched, T5614);
 *  - reason "missing": the save has no such data.
 *
 * T5616, planets. The country's `owned_planets` are colony ids; then
 *  colony = { <id> = { districts = { … } pop_jobs = { … } final_designation carrier = { type = planet reference } } }
 *  → planets = { planet = { <id> = { planet_class planet_size name = { key } colony } } }
 *  → districts = { <id> = { type level zone_slots = { … } } } → zone_slots = { <id> = { zone_slot zone } }
 *  → zones = { <id> = { type buildings = { … } } } → buildings = { <id> = { type position } }
 *  and pop_jobs = { <id> = { type pop_groups = { { pop_group amount } … } } } (amounts ×100, 100 = 1 pop).
 * listPlanets() gives the player's colonies; readPlanet() one of them with game ids and their Architect ids (null when
 * Architect has none). Turning it into an Architect planet depends on the chosen body: js/save-planet.js does it.
 */

import { get, getAll, values, node, topLevelBlock, childBlock, parseBlock } from "../save-file.js";
import { GAME_KEYS, TRADITION_TREES as SAVE_TREES, SIM_IDS } from "./keys-stellaris-pc-4.6.2.js";
import { ETHIC_OPTIONS, AUTHORITIES, ORIGINS, MUTUALISTIC_INTELLIGENCE } from "../empire-data.js";
import { PRINCIPLE_BINGO } from "../bingo-items.js";
import { POLICY_GROUPS } from "../policy-data.js";
import { EDICTS } from "../edict-data.js";
import { LIVING_STANDARDS } from "../living-standard-data.js";
import { TRADITION_TREES } from "../tradition-data.js";

export const RULESET_ID = "stellaris-pc-4.6.2";
export const GAME_VERSION = "4.6.2";

/** Species traits that give the Architect species type (game files 4.6.2, common/traits): anything else is organic. */
const SPECIES_TYPE_TRAITS = { trait_lithoid: "lithoid", trait_infernal: "infernal", trait_mechanical: "machine", trait_machine_unit: "machine" };

const byI18n = (list) => new Map(list.map((entry) => [entry.i18nKey, entry]));
const ETHICS_BY_I18N = byI18n(Object.values(ETHIC_OPTIONS));
const AUTHORITIES_BY_I18N = byI18n(AUTHORITIES);
const CIVIC_KEYS = new Set(PRINCIPLE_BINGO.map((civic) => civic.i18nKey));
const POLICY_BY_I18N = new Map(POLICY_GROUPS.flatMap((group) => group.options.map((option) => [option.i18nKey, { group: group.id, option: option.id }])));
const EDICTS_BY_I18N = byI18n(EDICTS);

/** Value of a `meta` / gamestate line `key="value"` at the top of the text. */
function headerValue(text, key) {
  const m = new RegExp(`(?:^|\\n)${key}="([^"]*)"`).exec(text.slice(0, 4096));
  return m ? m[1] : null;
}

/** Id of the player's country (the first player of `player = { … }`), or null. */
function playerCountryId(text) {
  const players = parseBlock(text, topLevelBlock(text, "player"));
  const first = (players || []).find(([, v]) => Array.isArray(v));
  return first ? get(first[1], "country") ?? null : null;
}

/** Splits game keys into Architect ids (found by `map`) and the unknown ones. */
function mapKeys(keys, map) {
  const ids = [];
  const unknown = [];
  keys.forEach((key) => {
    const id = map(key);
    if (id) { if (!ids.includes(id)) ids.push(id); } else unknown.push(key);
  });
  return { ids, unknown };
}

function speciesType(text, ref) {
  const species = parseBlock(text, childBlock(text, topLevelBlock(text, "species_db"), ref));
  if (!species) return { type: null, traits: [] };
  const traits = getAll(node(species, "traits"), "trait");
  const type = traits.map((trait) => SPECIES_TYPE_TRAITS[trait]).find(Boolean) || "organic";
  return { type, traits };
}

/** Completed trees (Architect ids) and the adopted trees that are not complete (game ids). */
function readTraditions(adopted) {
  const have = new Set(adopted);
  const completed = [];
  const partial = [];
  Object.entries(SAVE_TREES).forEach(([gameId, tree]) => {
    const touched = have.has(tree.adopt) || tree.traditions.some((id) => have.has(id));
    if (!touched) return;
    const done = (tree.finish && have.has(tree.finish)) || (tree.traditions.length > 0 && tree.traditions.every((id) => have.has(id)));
    const architect = TRADITION_TREES.find((entry) => entry.game === gameId);
    if (done && architect) completed.push(architect.id);
    else partial.push(gameId);
  });
  const known = new Set(Object.values(SAVE_TREES).flatMap((tree) => [tree.adopt, tree.finish, ...tree.traditions]));
  return { completed, partial, unknown: adopted.filter((id) => !known.has(id)) };
}

/**
 * The player's empire of a 4.6.2 save ({ meta, gamestate } texts). Returns { name, countryId, config, notes } or
 * { error: "noPlayer" | "noCountry" }.
 */
export function readEmpire({ meta, gamestate }) {
  const text = gamestate;
  const countryId = playerCountryId(text);
  if (countryId === null) return { error: "noPlayer" };
  const country = parseBlock(text, childBlock(text, topLevelBlock(text, "country"), countryId));
  if (!country) return { error: "noCountry" };
  const notes = [];
  const note = (field, reason, keys = []) => { if (reason === "missing" || keys.length) notes.push({ field, reason, keys }); };

  const ethics = mapKeys(values(node(node(country, "ethos"), "ethics")).concat(getAll(node(country, "ethos"), "ethic")),
    (key) => ETHICS_BY_I18N.get(GAME_KEYS.ethics[key])?.id);
  note("ethics", "unknown", ethics.unknown);
  if (!ethics.ids.length && !ethics.unknown.length) note("ethics", "missing");

  const government = node(country, "government");
  const authorityKey = get(government, "authority");
  const authorityI18n = GAME_KEYS.authorities[authorityKey];
  // The Mutualistic Intelligence is the Hive Mind of a Wilderness empire in Architect (P10.6).
  const authorityId = authorityI18n === MUTUALISTIC_INTELLIGENCE.i18nKey ? "hiveMind" : AUTHORITIES_BY_I18N.get(authorityI18n)?.id || null;
  if (authorityKey && !authorityId) note("authority", "unknown", [authorityKey]);
  if (!authorityKey) note("authority", "missing");

  const civics = mapKeys(values(node(government, "civics")), (key) => (CIVIC_KEYS.has(GAME_KEYS.civics[key]) ? GAME_KEYS.civics[key] : null));
  note("civics", "unknown", civics.unknown);

  const originKey = get(government, "origin");
  const origin = ORIGINS.find((entry) => entry.gameId === originKey) || null;
  if (originKey && !origin) note("origin", "unknown", [originKey]);

  const species = speciesType(text, get(country, "founder_species_ref"));
  if (!species.type) note("species", "missing");
  note("speciesTraits", "notModelled", species.traits.filter((trait) => !SPECIES_TYPE_TRAITS[trait] && trait !== "trait_organic"));

  const policyIds = {};
  const unknownPolicies = [];
  node(country, "active_policies").forEach(([, entry]) => {
    if (!Array.isArray(entry)) return;
    const selected = get(entry, "selected");
    const found = POLICY_BY_I18N.get(GAME_KEYS.policies[selected]);
    if (found) policyIds[found.group] = found.option;
    else if (selected) unknownPolicies.push(selected);
  });
  note("policies", "unknown", unknownPolicies);

  const edicts = mapKeys(node(country, "edicts").map(([, entry]) => (Array.isArray(entry) ? get(entry, "edict") : null)).filter(Boolean),
    (key) => EDICTS_BY_I18N.get(GAME_KEYS.edicts[key])?.id);
  note("edicts", "unknown", edicts.unknown);

  const rights = node(node(country, "modules"), "standard_species_rights_module");
  const livingStandardKey = get(node(rights, "primary"), "living_standard") || get(node(rights, "default"), "living_standard");
  const livingStandard = LIVING_STANDARDS.find((entry) => entry.gameId === livingStandardKey) || null;
  if (livingStandardKey && !livingStandard) note("livingStandard", "unknown", [livingStandardKey]);

  const traditions = readTraditions(values(node(country, "traditions")));
  note("traditions", "partialTree", traditions.partial);
  note("traditions", "unknown", traditions.unknown);
  note("ascensionPerks", "notModelled", values(node(country, "ascension_perks")));
  note("technologies", "notModelled", getAll(node(country, "tech_status"), "technology"));

  return {
    name: headerValue(meta, "name") || headerValue(text, "name") || "",
    countryId,
    config: {
      ethicIds: ethics.ids,
      authorityId,
      originId: origin ? origin.id : null,
      // Architect's nomadic choice is the one the origin needs (T5609); the save has no other sign of it read here.
      nomadic: origin ? origin.nomadic === true : false,
      civicIds: civics.ids,
      speciesType: species.type || "organic",
      policyIds,
      edictIds: edicts.ids,
      livingStandardId: livingStandard ? livingStandard.id : null,
      traditionIds: traditions.completed
    },
    notes
  };
}

/* ── T5616: planets ───────────────────────────────────────────────────── */

/** Every entry `<id> = { … }` of a top-level block, parsed once: Map id → node. */
function indexBlock(text, key) {
  const map = new Map();
  (parseBlock(text, topLevelBlock(text, key)) || []).forEach(([id, value]) => { if (id !== null && Array.isArray(value)) map.set(id, value); });
  return map;
}

/** Shown name of a planet: its own name, or null when the save only has a localisation key (generated names). */
function planetName(planet) {
  const name = node(planet, "name");
  const key = get(name, "key");
  if (!key || get(name, "variables") !== undefined || /^[A-Z0-9_]+$/.test(key)) return null;
  return key;
}

/** The player's colonies: [{ colonyId, planetId, name, planetClass, celestialTypeId, size, capital }] (game order). */
export function listPlanets({ gamestate: text }, countryId) {
  const country = parseBlock(text, childBlock(text, topLevelBlock(text, "country"), countryId));
  if (!country) return [];
  const colonies = topLevelBlock(text, "colony");
  const planets = childBlock(text, topLevelBlock(text, "planets"), "planet");
  const capital = get(country, "capital");
  const ids = [...new Set([...values(node(country, "owned_planets")), ...values(node(country, "controlled_colonies"))])];
  return ids.map((colonyId) => {
    const colony = parseBlock(text, childBlock(text, colonies, colonyId));
    const carrier = node(colony, "carrier");
    if (!colony || get(carrier, "type") !== "planet") return null;
    const planetId = get(carrier, "reference");
    const planet = parseBlock(text, childBlock(text, planets, planetId));
    if (!planet) return null;
    const planetClass = get(planet, "planet_class") || null;
    return {
      colonyId, planetId, name: planetName(planet), planetClass,
      celestialTypeId: SIM_IDS.planet_classes[planetClass] || null,
      size: Number(get(planet, "planet_size")) || null,
      capital: colonyId === capital
    };
  }).filter(Boolean);
}

/**
 * One colony of the player (an entry of listPlanets) with what Architect can use:
 * { ...entry, designation: { game, id }, districts: [{ game, i18nKey, level, zones: [{ slot, game, id, buildings:
 * [{ game, id, position }] }] }], jobs: [{ game, id, amount }] }. `id` fields are Architect ids (null = none).
 */
export function readPlanet(save, entry) {
  const text = save.gamestate;
  const colony = parseBlock(text, childBlock(text, topLevelBlock(text, "colony"), entry.colonyId));
  if (!colony) return null;
  const districts = indexBlock(text, "districts");
  const zoneSlots = indexBlock(text, "zone_slots");
  const zones = indexBlock(text, "zones");
  const buildings = indexBlock(text, "buildings");
  const popJobs = indexBlock(text, "pop_jobs");
  const designation = get(colony, "final_designation") || null;
  const readBuilding = (building) => {
    const type = get(building, "type");
    return { game: type, id: SIM_IDS.buildings[type] || null, position: Number(get(building, "position")) || 0 };
  };
  const readZone = (slot) => {
    const zone = zones.get(get(slot, "zone"));
    const zoneGame = zone ? get(zone, "type") : null;
    return {
      slot: get(slot, "zone_slot"),
      game: zoneGame,
      id: SIM_IDS.zones[zoneGame] || null,
      buildings: values(node(zone, "buildings")).map((id) => buildings.get(id)).filter(Boolean).map(readBuilding)
    };
  };
  return {
    ...entry,
    designation: { game: designation, id: SIM_IDS.designations[designation] || null },
    districts: values(node(colony, "districts")).map((id) => districts.get(id)).filter(Boolean).map((district) => {
      const game = get(district, "type");
      return {
        game,
        i18nKey: GAME_KEYS.districts[game] || null,
        level: Number(get(district, "level")) || 0,
        zones: values(node(district, "zone_slots")).map((slotId) => zoneSlots.get(slotId)).filter(Boolean).map(readZone)
      };
    }),
    jobs: values(node(colony, "pop_jobs")).map((id) => popJobs.get(id)).filter(Boolean).map((job) => {
      const game = get(job, "type");
      const amount = node(job, "pop_groups").reduce((sum, [, group]) => sum + (Array.isArray(group) ? Number(get(group, "amount")) || 0 : 0), 0);
      return { game, id: SIM_IDS.jobs[game] || game, amount };
    })
  };
}
