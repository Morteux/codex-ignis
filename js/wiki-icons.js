/**
 * Wiki: game icons of the concepts (ICONS.md, T2607) inside article texts.
 *
 * Syntax in js/content.js texts: `[[icon:<concept>]]`, `[[icon:<kind>:<resource>]]` or either with `|<label>`:
 *   [[icon:housing]] · [[icon:stability|Estabilidad]] · [[icon:upkeep:energy]] · [[icon:production:minerals|+2 minerales]]
 * `[[icon+:…]]` shows the icon next to its word (the icon is then decorative: empty alt, concept name as tooltip, so
 * `[[icon+:energyWeapon|lanza de taquiones]]` says "Armas de energía" on hover); without `+` the icon stands instead of the word.
 * Concepts are the ones of js/concept-icons.js (housing, amenities, amenitiesGestalt, stability, crime, happiness, pop,
 * popUpkeep, job, unemployed, buildTime, buildSpeed, upgrade, district, zone, building, tradeValue, empireModifier and
 * the strata ruler, specialist, worker, complexDrone, simpleDrone, civilian, slave, bioTrophy), and the military and
 * diplomacy ones (T4802): hull, armor, shield, evasion, speed, cloaking; energyWeapon, kineticWeapon, explosiveWeapon,
 * strikeCraft, pointDefense, flak; slotS, slotM, slotL, slotX, slotT, slotG, slotH; combatComputer, fleet, fleetPower,
 * commandLimit, navalCapacity; corvette, frigate, destroyer, cruiser, battleship, titan, colossus, mauler, weaver,
 * harbinger, stinger, starbase, defensePlatform, ionCannon, spaceCitadel, spaceFauna; alloys, food, technology, edict;
 * opinion, trust, envoy, federation. Resource kinds: upkeep,
 * production (flat bonus), efficiency (% of output), upkeepChange, with a simulator resource id (energy, minerals,
 * physics…) or game key. The label (default: the translated concept word) is the visible word (`+`) or the icon's tooltip
 * and alt text, so hover and screen readers keep the word. An unknown concept or resource is left as plain label text.
 */

import { t } from "./i18n.js";
import { conceptIconUrl, resourceModifierIconUrl } from "./concept-icons.js";

const TOKEN = /\[\[icon(\+)?:([A-Za-z]+)(?::([a-z_]+))?(?:\|([^\]]+))?\]\]/g;

const RESOURCE_KINDS = { upkeep: "upkeep_add", production: "produces_add", efficiency: "produces_mult", upkeepChange: "upkeep_mult" };

const LABEL_KEYS = {
  upkeep: "wikiIconUpkeep", production: "wikiIconProduction", efficiency: "wikiIconEfficiency", upkeepChange: "wikiIconUpkeepChange",
  housing: "wikiIconHousing", amenities: "wikiIconAmenities", amenitiesGestalt: "wikiIconAmenities", stability: "wikiIconStability",
  crime: "wikiIconCrime", happiness: "wikiIconHappiness", pop: "wikiIconPop", popUpkeep: "wikiIconPopUpkeep", job: "wikiIconJob",
  unemployed: "wikiIconUnemployed", buildTime: "wikiIconBuildTime", buildSpeed: "wikiIconBuildSpeed", upgrade: "wikiIconUpgrade",
  district: "wikiIconDistrict", zone: "wikiIconZone", building: "wikiIconBuilding", tradeValue: "wikiIconTradeValue",
  empireModifier: "wikiIconEmpireModifier", ruler: "wikiIconRuler", specialist: "wikiIconSpecialist", worker: "wikiIconWorker",
  complexDrone: "wikiIconComplexDrone", simpleDrone: "wikiIconSimpleDrone", civilian: "wikiIconCivilian", slave: "wikiIconSlave",
  bioTrophy: "wikiIconBioTrophy",
  hull: "wikiIconHull", armor: "wikiIconArmor", shield: "wikiIconShield", evasion: "wikiIconEvasion",
  speed: "wikiIconSpeed", cloaking: "wikiIconCloaking", energyWeapon: "wikiIconEnergyWeapon",
  kineticWeapon: "wikiIconKineticWeapon", explosiveWeapon: "wikiIconExplosiveWeapon", strikeCraft: "wikiIconStrikeCraft",
  pointDefense: "wikiIconPointDefense", flak: "wikiIconFlak", slotS: "wikiIconSlotS", slotM: "wikiIconSlotM",
  slotL: "wikiIconSlotL", slotX: "wikiIconSlotX", slotT: "wikiIconSlotT", slotG: "wikiIconSlotG", slotH: "wikiIconSlotH",
  combatComputer: "wikiIconCombatComputer", fleet: "wikiIconFleet", fleetPower: "wikiIconFleetPower",
  commandLimit: "wikiIconCommandLimit", navalCapacity: "wikiIconNavalCapacity", corvette: "wikiIconCorvette",
  frigate: "wikiIconFrigate", destroyer: "wikiIconDestroyer", cruiser: "wikiIconCruiser",
  battleship: "wikiIconBattleship", titan: "wikiIconTitan", colossus: "wikiIconColossus", mauler: "wikiIconMauler",
  weaver: "wikiIconWeaver", harbinger: "wikiIconHarbinger", stinger: "wikiIconStinger", starbase: "wikiIconStarbase",
  defensePlatform: "wikiIconDefensePlatform", ionCannon: "wikiIconIonCannon", spaceCitadel: "wikiIconSpaceCitadel",
  spaceFauna: "wikiIconSpaceFauna", alloys: "wikiIconAlloys", food: "wikiIconFood", technology: "wikiIconTechnology",
  edict: "wikiIconEdict", opinion: "wikiIconOpinion", trust: "wikiIconTrust", envoy: "wikiIconEnvoy",
  federation: "wikiIconFederation"
};

const escapeAttr = (text) => String(text).replace(/&(?!#?\w+;)/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function tokenParts(lang, concept, resource, label) {
  const src = resource ? (RESOURCE_KINDS[concept] ? resourceModifierIconUrl(resource, RESOURCE_KINDS[concept]) : null) : conceptIconUrl(concept);
  const name = LABEL_KEYS[concept] ? t(lang, LABEL_KEYS[concept]) : concept;
  return { src, name, word: label || name };
}

/** Icon tokens of an already escaped HTML text → <img> with the word as alt and title (plain word if unknown). */
export function formatWikiIcons(html, lang) {
  return html.replace(TOKEN, (match, withWord, concept, resource, label) => {
    const { src, name, word } = tokenParts(lang, concept, resource, label);
    if (!src) return word;
    const alt = withWord ? "" : escapeAttr(word);
    const img = `<img class="wiki-concept-icon" src="${src}" alt="${alt}" title="${escapeAttr(withWord ? name : word)}" data-concept="${concept}${resource ? `:${resource}` : ""}" loading="lazy" />`;
    return withWord ? `${img}${word}` : img;
  });
}

/** Icon tokens → their words, for the search text of an entry. */
export function wikiIconText(text, lang) {
  return String(text || "").replace(TOKEN, (match, withWord, concept, resource, label) => tokenParts(lang, concept, resource, label).word);
}
