/**
 * T5615: «Importar partida guardada» panel of the Empire tab. The user picks a .sav; js/save-import.js opens it with the
 * reader of the current data version, the player's empire fills the Empire tab as an unsaved draft (js/empire.js
 * importEmpireConfig) and the panel lists what could not be read and what Architect removed. The reader modules load only
 * when a file is picked. The save stays in memory for the planet import (T5616) until another file is picked: the user
 * picks one of the empire's colonies and it replaces the planet being edited (js/save-planet.js), as a draft.
 */

import { t } from "./i18n.js";
import { getLang, onLanguageChange } from "./page-shell.js";
import { CURRENT_RULESET_ID, getDataVersion } from "./data-version.js";
import { importEmpireConfig } from "./empire.js";
import { ETHIC_OPTIONS, AUTHORITIES, ORIGINS } from "./empire-data.js";
import { getTraditionTree } from "./tradition-rules.js";
import { getPolicyOption } from "./policy-data.js";
import { getEdict } from "./edict-data.js";
import { getLivingStandard } from "./living-standard-data.js";
import { PLANET_TYPES } from "./celestial-data.js";

const noteEl = document.querySelector("#save-import-note");
const buttonEl = document.querySelector("#save-import");
const fileEl = document.querySelector("#save-import-file");
const messageEl = document.querySelector("#save-import-message");
const reportEl = document.querySelector("#save-import-report");
// T5616: planet of the imported empire.
const planetBlockEl = document.querySelector("#save-import-planet-block");
const planetSelectEl = document.querySelector("#save-import-planet");
const planetLoadEl = document.querySelector("#save-import-planet-load");
const planetMessageEl = document.querySelector("#save-import-planet-message");
const planetReportEl = document.querySelector("#save-import-planet-report");
/** The save whose empire was imported: { save, reader, planets } (planets of listPlanets), or null. */
let opened = null;
/** Last planet import: { message: [key, ...args], notes }. */
let lastPlanet = null;

let currentLang = getLang();
const CURRENT_VERSION = getDataVersion(CURRENT_RULESET_ID)?.version || CURRENT_RULESET_ID;
/** Last import: { message: [key, ...args], dropped, notes } (re-rendered when the language changes). */
let last = null;

const FIELD_KEYS = {
  ethics: "saveImportFieldEthics", authority: "saveImportFieldAuthority", origin: "saveImportFieldOrigin",
  civics: "saveImportFieldCivics", species: "saveImportFieldSpecies", speciesTraits: "saveImportFieldSpeciesTraits",
  policies: "saveImportFieldPolicies", edicts: "saveImportFieldEdicts", livingStandard: "saveImportFieldLivingStandard",
  traditions: "saveImportFieldTraditions", ascensionPerks: "saveImportFieldAscensionPerks",
  celestialBody: "saveImportFieldCelestialBody", designation: "saveImportFieldDesignation", districts: "saveImportFieldDistricts",
  zones: "saveImportFieldZones", buildings: "saveImportFieldBuildings", jobs: "saveImportFieldJobs"
};
const REASON_KEYS = { unknown: "saveImportReasonUnknown", partialTree: "saveImportReasonPartialTree", notModelled: "saveImportReasonNotModelled", missing: "saveImportReasonMissing" };
const ERROR_KEYS = { notZip: "saveImportErrorFile", noGamestate: "saveImportErrorFile", format: "saveImportErrorFile", compression: "saveImportErrorCompression", noVersion: "saveImportErrorNoVersion", noPlayer: "saveImportErrorNoPlayer", noCountry: "saveImportErrorNoPlayer" };

/** Name of an Architect id that importEmpireConfig removed. */
function architectName(field, id) {
  const key = {
    ethics: () => ETHIC_OPTIONS[id]?.i18nKey,
    authority: () => AUTHORITIES.find((entry) => entry.id === id)?.i18nKey,
    origin: () => ORIGINS.find((entry) => entry.id === id)?.i18nKey,
    civics: () => id,
    traditions: () => getTraditionTree(id)?.i18nKey,
    policies: () => { const [group, option] = id.split(":"); return getPolicyOption(group, option)?.i18nKey; },
    edicts: () => getEdict(id)?.i18nKey,
    livingStandard: () => getLivingStandard(id)?.i18nKey
  }[field]?.();
  return (key && t(currentLang, key)) || id;
}

const text = (key, ...args) => { const value = t(currentLang, key); return typeof value === "function" ? value(...args) : value; };

function item(label, names) {
  const li = document.createElement("li");
  if (names.length > 6) {
    const details = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = `${label} (${names.length})`;
    const list = document.createElement("p");
    list.textContent = names.join(", ");
    details.append(summary, list);
    li.append(details);
  } else {
    li.textContent = names.length ? `${label}: ${names.join(", ")}` : label;
  }
  return li;
}

function section(headingKey, items) {
  if (!items.length) return null;
  const heading = document.createElement("h3");
  heading.textContent = text(headingKey);
  const list = document.createElement("ul");
  list.append(...items);
  const wrap = document.createElement("div");
  wrap.append(heading, list);
  return wrap;
}

function render() {
  if (noteEl) noteEl.textContent = text("saveImportNote", CURRENT_VERSION);
  if (!messageEl || !reportEl) return;
  messageEl.textContent = last ? text(...last.message) : "";
  reportEl.replaceChildren();
  if (!last || !last.notes) return;
  const dropped = last.dropped.map((entry) => item(text(FIELD_KEYS[entry.field]), entry.ids.map((id) => architectName(entry.field, id))));
  const notes = last.notes.map((entry) => {
    if (entry.field === "technologies") {
      const li = document.createElement("li");
      li.textContent = text("saveImportTechnologies", entry.keys.length);
      return li;
    }
    const names = entry.field === "traditions" && entry.reason === "partialTree"
      ? entry.keys.map((id) => t(currentLang, `gn:tradition_categories/${id}`))
      : entry.keys;
    return item(`${text(FIELD_KEYS[entry.field])} — ${text(REASON_KEYS[entry.reason])}`, names);
  });
  reportEl.append(...[section("saveImportDroppedHeading", dropped), section("saveImportNotesHeading", notes)].filter(Boolean));
}

function planetLabel(planet) {
  const name = planet.name || text("saveImportPlanetUnnamed", planet.planetId);
  const type = PLANET_TYPES.find((entry) => entry.id === planet.celestialTypeId);
  const body = type ? t(currentLang, type.i18nKey) : planet.planetClass;
  return `${name} — ${body}${planet.capital ? ` ${text("saveImportPlanetCapital")}` : ""}`;
}

function renderPlanets() {
  if (!planetBlockEl || !planetSelectEl) return;
  planetBlockEl.hidden = !opened;
  if (!opened) return;
  const selected = planetSelectEl.value;
  planetSelectEl.replaceChildren(...opened.planets.map((planet, index) => {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = planetLabel(planet);
    return option;
  }));
  if (selected && opened.planets[Number(selected)]) planetSelectEl.value = selected;
  if (planetLoadEl) planetLoadEl.disabled = opened.planets.length === 0;
  if (planetMessageEl) planetMessageEl.textContent = lastPlanet ? text(...lastPlanet.message) : (opened.planets.length ? "" : text("saveImportPlanetNone"));
  if (!planetReportEl) return;
  planetReportEl.replaceChildren();
  if (!lastPlanet || !lastPlanet.notes) return;
  const items = lastPlanet.notes.map((entry) => item(`${text(FIELD_KEYS[entry.field])} — ${text("saveImportReasonUnknown")}`, entry.keys));
  const fixed = document.createElement("li");
  fixed.textContent = text("saveImportPlanetNotImported");
  items.push(fixed);
  planetReportEl.append(section("saveImportPlanetNotesHeading", items));
}

/** Loads the planet `index` of the imported save into Architect (T5616). Returns the result shown in the panel. */
export async function importSavePlanet(index) {
  const entry = opened?.planets[index];
  if (!entry) return { ok: false, error: "noPlanet" };
  const planet = opened.reader.readPlanet(opened.save, entry);
  if (!planet) {
    lastPlanet = { message: ["saveImportErrorFile"] };
    renderPlanets();
    return { ok: false, error: "noPlanet" };
  }
  const [{ setCelestialType }, { applyPlanetConfig, showNotice }, { planetConfigFromSave }, { updatePlanetState }] = await Promise.all([
    import("./celestial.js"), import("./planet-sim.js"), import("./save-planet.js"), import("./planet-state.js")
  ]);
  // Body first: the districts and specializations depend on it (an unknown body keeps the current one).
  if (planet.celestialTypeId) setCelestialType(planet.celestialTypeId);
  const { config, notes } = planetConfigFromSave(planet);
  const inactive = applyPlanetConfig(config);
  const name = planet.name || text("saveImportPlanetUnnamed", planet.planetId);
  updatePlanetState({ planetName: name, planetId: null });
  lastPlanet = { message: ["libraryMsgPlanetLoaded", name, inactive], notes };
  renderPlanets();
  showNotice(text("libraryMsgPlanetLoaded", name, inactive));
  return { ok: true, planet, config, notes, inactive };
}

/** Imports the empire of a .sav (ArrayBuffer). Returns the result shown in the panel (also used by the smoke test). */
export async function importSaveFile(buffer) {
  last = { message: ["saveImportReading"] };
  opened = null;
  lastPlanet = null;
  render();
  renderPlanets();
  const { openSave } = await import("./save-import.js");
  const result = await openSave(buffer);
  if (!result.ok) {
    last = { message: result.version ? ["saveImportErrorVersion", result.version, CURRENT_VERSION] : [ERROR_KEYS[result.error] || "saveImportErrorFile"] };
    render();
    return { ok: false, error: result.error };
  }
  const empire = result.reader.readEmpire(result.save);
  if (empire.error) {
    last = { message: [ERROR_KEYS[empire.error] || "saveImportErrorFile"] };
    render();
    return { ok: false, error: empire.error };
  }
  const dropped = await importEmpireConfig(empire.config, empire.name);
  if (!dropped) {
    last = { message: ["saveImportCancelled"] };
    render();
    return { ok: false, error: "cancelled" };
  }
  const date = /(?:^|\n)date="([^"]*)"/.exec(result.save.meta)?.[1] || "";
  last = { message: ["saveImportDone", empire.name, result.version, date], dropped, notes: empire.notes };
  opened = { save: result.save, reader: result.reader, planets: result.reader.listPlanets ? result.reader.listPlanets(result.save, empire.countryId) : [] };
  render();
  renderPlanets();
  return { ok: true, empire, dropped, planets: opened.planets };
}

if (planetLoadEl && planetSelectEl) {
  planetLoadEl.addEventListener("click", () => importSavePlanet(Number(planetSelectEl.value)));
}

if (buttonEl && fileEl) {
  buttonEl.addEventListener("click", () => fileEl.click());
  fileEl.addEventListener("change", async () => {
    const file = fileEl.files && fileEl.files[0];
    fileEl.value = ""; // the same file can be picked again
    if (!file) return;
    let buffer;
    try {
      buffer = await file.arrayBuffer();
    } catch (error) {
      last = { message: ["saveImportErrorFile"] };
      render();
      return;
    }
    await importSaveFile(buffer);
  });
}

onLanguageChange((lang) => {
  currentLang = lang;
  render();
  renderPlanets();
});

render();
