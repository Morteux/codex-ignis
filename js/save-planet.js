/**
 * T5616 (owner, 2026-12-24, T5608): turns a planet read from a saved game (readPlanet of a js/save-readers/ reader) into
 * an Architect planet configuration (the format of js/planet-library.js, applied with applyPlanetConfig). Version
 * independent: the reader gives game ids with their Architect ids; this module places them in Architect's model.
 *
 * Call it after the save's celestial body is selected (setCelestialType): the districts and specializations of
 * Architect depend on the body. Rules (what does not fit is listed in `notes`, never guessed):
 *  - a district with a government zone slot (slot_city_government) or the body's primary district is the primary
 *    district (urban): its levels add up; its other zones, in order, are the 2 specialization slots;
 *  - another district is the resource district whose name is the same on this body, or else the one of its zone slot
 *    (energy → generator, minerals → mining, food → agriculture); its levels add up and its zone is the specialization;
 *  - buildings: the capital building gives the capital tier; the other buildings of the government zone go to the base
 *    slots by their position; the buildings of a specialization zone go to that specialization's 3 slots;
 *  - population: the civilians, and the staffed pops of every job Architect has (×100, 100 = 1 pop) as staffing; a job
 *    Architect gives more of keeps the staffing of the save;
 *  - deposits, blockers and planet modifiers are not imported (the Celestial body tab has them).
 * notes: [{ field: "celestialBody" | "designation" | "districts" | "zones" | "buildings" | "jobs", keys: [game ids] }].
 */

import { JOBS, RESOURCE_DISTRICT_ORDER, CAPITAL_SETS } from "./planet-data.js";
import { getDesignation } from "./designation-data.js";
import { anyBuilding } from "./planet-sim-state.js";
import { primaryDistrictDef, secondaryDistrictDef, primaryOption, secondaryOption } from "./planet-sim-rules.js";

const GOVERNMENT_SLOT = "slot_city_government";
const BASE_SLOTS = 5;
const SLOTS_PER_SPECIALIZATION = 3;
const SLOT_CATEGORY = [[/^slot_(habitat_)?energy/, "generator"], [/^slot_(habitat_)?minerals/, "mining"], [/^slot_food/, "agriculture"]];
const CAPITAL_TIERS = new Map(Object.values(CAPITAL_SETS).flat().map((building) => [building.id, building.tier]));

function districtCategory(district) {
  if (district.zones.some((zone) => zone.slot === GOVERNMENT_SLOT) || (district.i18nKey && district.i18nKey === primaryDistrictDef().i18nKey)) return "urban";
  const named = RESOURCE_DISTRICT_ORDER.find((cat) => district.i18nKey && secondaryDistrictDef(cat).i18nKey === district.i18nKey);
  if (named) return named;
  const slot = district.zones[0]?.slot || "";
  return SLOT_CATEGORY.find(([pattern]) => pattern.test(slot))?.[1] || null;
}

/** { config, notes } of a planet of readPlanet() for the selected body. */
export function planetConfigFromSave(planet) {
  const unknown = { celestialBody: [], designation: [], districts: [], zones: [], buildings: [], jobs: [] };
  const add = (field, key) => { if (key && !unknown[field].includes(key)) unknown[field].push(key); };
  if (!planet.celestialTypeId) add("celestialBody", planet.planetClass);

  const districts = { urban: { count: 0, slots: [null, null] } };
  RESOURCE_DISTRICT_ORDER.forEach((cat) => { districts[cat] = { count: 0, optionId: null }; });
  const built = {};
  let capitalTier = 1;
  const freeBase = () => { for (let i = 1; i <= BASE_SLOTS; i += 1) if (!built[`base-${i}`]) return `base-${i}`; return null; };
  const place = (key, building) => {
    if (!building.id || !anyBuilding(building.id)) { add("buildings", building.game); return; }
    if (CAPITAL_TIERS.has(building.id)) { capitalTier = Math.max(capitalTier, CAPITAL_TIERS.get(building.id)); return; }
    const slot = key && !built[key] ? key : null;
    if (slot) built[slot] = building.id;
    else add("buildings", building.game);
  };
  const zoneKnown = (zone, option) => {
    if (option) return true;
    if (zone.game && zone.game !== "zone_default") add("zones", zone.game);
    return false;
  };

  let urbanSlot = 0;
  planet.districts.forEach((district) => {
    const cat = districtCategory(district);
    if (!cat) {
      add("districts", district.game);
      district.zones.forEach((zone) => zone.buildings.forEach((building) => add("buildings", building.game)));
      return;
    }
    districts[cat].count += district.level;
    district.zones.forEach((zone) => {
      if (cat === "urban" && zone.slot === GOVERNMENT_SLOT) {
        // Government zone: the capital, then the base slots by position (position 0 is the capital's).
        zone.buildings.forEach((building) => {
          const position = building.position >= 1 && building.position <= BASE_SLOTS ? `base-${building.position}` : null;
          place(position && !built[position] ? position : freeBase(), building);
        });
        return;
      }
      if (cat === "urban") {
        const index = urbanSlot;
        urbanSlot += 1;
        const option = index < 2 && zone.id ? primaryOption(zone.id) : null;
        if (!zoneKnown(zone, option)) { zone.buildings.forEach((building) => add("buildings", building.game)); return; }
        districts.urban.slots[index] = option.id;
        zone.buildings.forEach((building) => place(building.position < SLOTS_PER_SPECIALIZATION ? `urban-spec-${index}-${building.position + 1}` : null, building));
        return;
      }
      const option = zone.id ? secondaryOption(cat, zone.id) : null;
      if (!zoneKnown(zone, option) || districts[cat].optionId) { zone.buildings.forEach((building) => add("buildings", building.game)); return; }
      districts[cat].optionId = option.id;
      zone.buildings.forEach((building) => place(building.position < SLOTS_PER_SPECIALIZATION ? `${cat}-spec-${building.position + 1}` : null, building));
    });
  });

  const designationId = planet.designation.id && getDesignation(planet.designation.id) ? planet.designation.id : null;
  if (!designationId) add("designation", planet.designation.game);

  let civilians = 0;
  const staffingOverrides = {};
  planet.jobs.forEach((job) => {
    if (job.game === "civilian") { civilians += job.amount; return; }
    if (JOBS[job.id]) staffingOverrides[job.id] = (staffingOverrides[job.id] || 0) + job.amount;
    else if (job.amount > 0) add("jobs", job.game);
  });

  return {
    config: {
      celestialTypeId: planet.celestialTypeId,
      designationId,
      planetSize: planet.size,
      capitalTier,
      districts,
      built,
      staffingOverrides,
      civilians,
      empireCapital: planet.capital === true
    },
    notes: Object.entries(unknown).filter(([, keys]) => keys.length).map(([field, keys]) => ({ field, keys }))
  };
}
