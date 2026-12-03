/**
 * Game icons of the site's concepts (ICONS.md, T2602). Shared by the planet simulator, wiki, tech tree card,
 * Testellaris and bingo (T2605-T2609). Paths are relative to STELLARIS_ASSETS_BASE.
 * Rule: the icon replaces or precedes the word, the word stays as the icon's tooltip and accessible name.
 */

import { STELLARIS_ASSETS_BASE } from "./asset-config.js";

const CONCEPT_PATHS = {
  housing: "text_icons/tooltip_housing.png",
  amenities: "text_icons/tooltip_amenities.png",
  amenitiesGestalt: "text_icons/tooltip_amenities_no_happiness.png",
  stability: "text_icons/tooltip_stability.png",
  crime: "text_icons/tooltip_crime.png",
  happiness: "text_icons/tooltip_happiness.png",
  pop: "text_icons/icon_text_pop.png",
  popUpkeep: "text_icons/pop_modifier.png",
  job: "text_icons/tooltip_job.png",
  unemployed: "text_icons/unemployed.png",
  buildTime: "text_icons/time.png",
  buildSpeed: "modifiers/mod_planet_building_build_speed_mult.png",
  upgrade: "text_icons/tooltip_upgrade.png",
  district: "text_icons/tooltip_district.png",
  zone: "text_icons/tooltip_zone.png",
  building: "text_icons/tooltip_building.png",
  tradeValue: "text_icons/trade_value.png",
  empireModifier: "text_icons/empire_modifier.png",
  civilian: "pop_categories/pop_cat_civilian.png",
  civilianGestalt: "pop_categories/pop_cat_maintenance_drone.png",
  ruler: "pop_categories/pop_cat_ruler.png",
  specialist: "pop_categories/pop_cat_specialist.png",
  worker: "pop_categories/pop_cat_worker.png",
  complexDrone: "pop_categories/pop_cat_complex_drone.png",
  simpleDrone: "pop_categories/pop_cat_simple_drone.png",
  slave: "pop_categories/pop_cat_slave.png",
  bioTrophy: "pop_categories/pop_cat_bio_trophy.png",
  // Military and diplomacy concepts of the wiki articles (T4802, ICONS.md section 3)
  hull: "ship_stats/ship_stats_hit_points.png",
  armor: "ship_stats/ship_stats_armor.png",
  shield: "ship_stats/ship_stats_shield.png",
  evasion: "ship_stats/ship_stats_evasion.png",
  speed: "ship_stats/ship_stats_speed.png",
  cloaking: "ship_stats/cloaking_strength_icon.png",
  energyWeapon: "combat_stats/combat_stat_damage_energy.png",
  kineticWeapon: "combat_stats/combat_stat_damage_kinetic.png",
  explosiveWeapon: "combat_stats/combat_stat_damage_explosive.png",
  strikeCraft: "combat_stats/combat_stat_damage_strike_craft.png",
  pointDefense: "combat_stats/combat_stat_damage_point_defence.png",
  flak: "ship_components/ship_part_flak_batteries_1.png",
  slotS: "text_icons/text_ship_s_slot.png",
  slotM: "text_icons/text_ship_m_slot.png",
  slotL: "text_icons/text_ship_l_slot.png",
  slotX: "text_icons/text_ship_xl_slot.png",
  slotT: "text_icons/text_ship_t_slot.png",
  slotG: "text_icons/text_ship_g_slot.png",
  slotH: "text_icons/text_ship_h_slot.png",
  combatComputer: "ship_components/ship_part_computer_default.png",
  fleet: "icons/fleet_size_icon.png",
  fleetPower: "interface/system/fleet_offensive_power.png",
  commandLimit: "icons/fleet_capacity_icon.png",
  navalCapacity: "icons/text_navy_size.png",
  corvette: "text_icons/text_ship_size_military_1.png",
  frigate: "text_icons/text_ship_size_military_1_torpedo.png",
  destroyer: "text_icons/text_ship_size_military_2.png",
  cruiser: "text_icons/text_ship_size_military_4.png",
  battleship: "text_icons/text_ship_size_military_8.png",
  titan: "text_icons/text_ship_size_military_16.png",
  colossus: "text_icons/text_ship_size_military_32.png",
  mauler: "text_icons/text_ship_size_mauler_stage_3.png",
  weaver: "text_icons/text_ship_size_weaver_stage_3.png",
  harbinger: "text_icons/text_ship_size_harbinger_stage_3.png",
  stinger: "text_icons/text_ship_size_stinger_stage_3.png",
  starbase: "text_icons/text_ship_size_military_station.png",
  defensePlatform: "text_icons/text_ship_size_military_station.png",
  ionCannon: "text_icons/text_ship_size_military_station.png",
  spaceCitadel: "text_icons/text_ship_size_military_station.png",
  spaceFauna: "text_icons/text_ship_size_crystalline_entity.png",
  alloys: "resources/Resource_alloys.png",
  food: "resources/Resource_food.png",
  technology: "concepts/concept_technology.png",
  edict: "concepts/concept_edicts.png",
  opinion: "text_icons/text_opinion.png",
  trust: "text_icons/text_trust.png",
  envoy: "text_icons/text_envoy.png",
  federation: "text_icons/text_federation.png"
};

/** Gestalt empires have no happiness: amenities and civilians use their gestalt sprites. */
const GESTALT_VARIANTS = { amenities: "amenitiesGestalt", civilian: "civilianGestalt" };

/** Stratum (simulator JOB_STRATA id) → concept; gestalt rulers and specialists are complex drones, workers simple drones. */
const STRATUM_CONCEPTS = { ruler: "ruler", specialist: "specialist", worker: "worker", special: "civilian" };
const GESTALT_STRATUM_CONCEPTS = { ruler: "complexDrone", specialist: "complexDrone", worker: "simpleDrone", special: "civilianGestalt" };

export function conceptIconPath(concept, { gestalt = false } = {}) {
  const key = gestalt && GESTALT_VARIANTS[concept] ? GESTALT_VARIANTS[concept] : concept;
  return CONCEPT_PATHS[key] || null;
}

export function conceptIconUrl(concept, options) {
  const path = conceptIconPath(concept, options);
  return path ? `${STELLARIS_ASSETS_BASE}${path}` : null;
}

/** Game resource key of the modifier icons (StellarisAssets modifiers/mod_<key>_<suffix>.png) for each simulator resource id. */
export const MODIFIER_RESOURCE_KEYS = {
  energy: "energy", minerals: "minerals", food: "food", alloys: "alloys", consumer_goods: "consumer_goods", unity: "unity",
  physics: "physics_research", society: "society_research", engineering: "engineering_research", trade: "trade", influence: "influence",
  volatile_motes: "volatile_motes", rare_crystals: "rare_crystals", exotic_gases: "exotic_gases", minor_artifacts: "minor_artifacts",
  astral_threads: "astral_threads", advanced_logic: "advanced_logic", nanites: "nanites", zro: "sr_zro", biomass: "biomass"
};

/**
 * StellarisAssets path of the modifier icon of a resource (simulator id or game key); kind: upkeep_add, upkeep_mult,
 * produces_add, produces_mult. Amenities use the planet amenities modifier; null for an unknown resource.
 */
export function resourceModifierIconPath(resource, kind) {
  if (resource === "amenities") return `modifiers/mod_planet_amenities_${kind.endsWith("mult") ? "mult" : "add"}.png`;
  const key = MODIFIER_RESOURCE_KEYS[resource] || (Object.values(MODIFIER_RESOURCE_KEYS).includes(resource) ? resource : null);
  return key ? `modifiers/mod_${key}_${kind}.png` : null;
}

export function resourceModifierIconUrl(resource, kind) {
  const path = resourceModifierIconPath(resource, kind);
  return path ? `${STELLARIS_ASSETS_BASE}${path}` : null;
}

export function stratumConcept(stratum, { gestalt = false } = {}) {
  return (gestalt ? GESTALT_STRATUM_CONCEPTS : STRATUM_CONCEPTS)[stratum] || null;
}

/**
 * <img> of a concept. `label` is the word the icon stands for: it becomes the tooltip and, unless `decorative`
 * (the word is also visible next to the icon), the alt text.
 */
export function conceptIcon(concept, { label = "", gestalt = false, decorative = false, className = "concept-icon" } = {}) {
  const url = conceptIconUrl(concept, { gestalt });
  if (!url) return null;
  const img = document.createElement("img");
  img.className = className;
  img.src = url;
  img.loading = "lazy";
  img.alt = decorative ? "" : label;
  if (label) img.title = label;
  img.dataset.concept = gestalt && GESTALT_VARIANTS[concept] ? GESTALT_VARIANTS[concept] : concept;
  return img;
}
