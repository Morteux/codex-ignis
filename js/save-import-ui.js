/**
 * T5615: «Importar partida guardada» panel of the Empire tab. The user picks a .sav; js/save-import.js opens it with the
 * reader of the current data version, the player's empire fills the Empire tab as an unsaved draft (js/empire.js
 * importEmpireConfig) and the panel lists what could not be read and what Architect removed. The reader modules load only
 * when a file is picked. The save stays in memory for the planet import (T5616) until another file is picked.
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

const noteEl = document.querySelector("#save-import-note");
const buttonEl = document.querySelector("#save-import");
const fileEl = document.querySelector("#save-import-file");
const messageEl = document.querySelector("#save-import-message");
const reportEl = document.querySelector("#save-import-report");

let currentLang = getLang();
const CURRENT_VERSION = getDataVersion(CURRENT_RULESET_ID)?.version || CURRENT_RULESET_ID;
/** Last import: { message: [key, ...args], dropped, notes } (re-rendered when the language changes). */
let last = null;

const FIELD_KEYS = {
  ethics: "saveImportFieldEthics", authority: "saveImportFieldAuthority", origin: "saveImportFieldOrigin",
  civics: "saveImportFieldCivics", species: "saveImportFieldSpecies", speciesTraits: "saveImportFieldSpeciesTraits",
  policies: "saveImportFieldPolicies", edicts: "saveImportFieldEdicts", livingStandard: "saveImportFieldLivingStandard",
  traditions: "saveImportFieldTraditions", ascensionPerks: "saveImportFieldAscensionPerks"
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

/** Imports the empire of a .sav (ArrayBuffer). Returns the result shown in the panel (also used by the smoke test). */
export async function importSaveFile(buffer) {
  last = { message: ["saveImportReading"] };
  render();
  const { openSave } = await import("./save-import.js");
  const opened = await openSave(buffer);
  if (!opened.ok) {
    last = { message: opened.version ? ["saveImportErrorVersion", opened.version, CURRENT_VERSION] : [ERROR_KEYS[opened.error] || "saveImportErrorFile"] };
    render();
    return { ok: false, error: opened.error };
  }
  const empire = opened.reader.readEmpire(opened.save);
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
  const date = /(?:^|\n)date="([^"]*)"/.exec(opened.save.meta)?.[1] || "";
  last = { message: ["saveImportDone", empire.name, opened.version, date], dropped, notes: empire.notes };
  render();
  return { ok: true, empire, dropped };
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
});

render();
