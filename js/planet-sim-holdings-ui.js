/**
 * Planet simulator, Overlord and branch offices tab, first part (T5601): the holdings the overlord builds on this
 * colony. The state lives in js/planet-sim-state.js (`overlordHoldings`, saved with the planet); the rules in
 * js/overlord-holding-data.js; what a holding gives is the catalogue data (js/game-building-data.js).
 *
 * Layout: "this colony has holdings of its overlord" toggle → overlord (saved empire or custom: authority,
 * Xenophobe, civics; origin) → agreement (Holdings limit term, specialist subject type) → holding slots.
 */

import { t } from "./i18n.js";
import { getLang } from "./page-shell.js";
import { STELLARIS_ASSETS_BASE as IMAGE_BASE } from "./asset-config.js";
import { AUTHORITIES, GESTALT_CONSCIOUSNESS, MAX_CIVICS, civicsConflict } from "./empire-data.js";
import { buildingGives } from "./building-effects.js";
import { BUILDINGS } from "./planet-data.js";
import {
  HOLDING_LIMIT_TERMS, HOLDING_MAX_SLOTS, HOLDING_SLOT_CIVICS, OVERLORD_CIVICS, OVERLORD_ORIGINS, SPECIALIST_SUBJECT_TYPES
} from "./overlord-holding-data.js";
import { HOLDING_CATEGORY, effectContext, holdingHostContext, holdingInactiveReason, holdingOwnerContext, holdingSlotsOpen, holdingUnmet } from "./planet-sim-rules.js";
import { overlordHoldings } from "./planet-sim-state.js";
import { buildingDisplayName, describeSwapRule, describeUnmetRule } from "./planet-sim-text.js";
import { buildingNotesText } from "./planet-sim-catalog-ui.js";
import { renderJobsMini } from "./planet-sim-jobs-ui.js";
import { renderStatPills } from "./planet-sim-stat-pills.js";

const HOLDINGS = BUILDINGS.filter((building) => building.category === HOLDING_CATEGORY);

/** Text of an unmet holding rule, with "Overlord: " before the overlord's ones. */
function describeHoldingRule(lang, { rule, scope }) {
  let text;
  if (rule.type === "specialistSubject") text = t(lang, "holdingReqSubjectType") + t(lang, SPECIALIST_SUBJECT_TYPES.find((type) => type.id === rule.value).i18nKey);
  else if (rule.type === "branchPresent") text = t(lang, "holdingReqBranchPresent");
  else if (rule.type === "origin") text = t(lang, "holdingReqOrigin") + t(lang, rule.i18nKey);
  else text = describeUnmetRule(rule) || describeSwapRule(rule);
  return scope === "owner" ? t(lang, "holdingReqOverlord") + text : text;
}

function select(id, options, value, onChange, disabled = false) {
  const element = document.createElement("select");
  element.id = id;
  options.forEach(([optionValue, text, optionDisabled]) => {
    const option = document.createElement("option");
    option.value = optionValue;
    option.textContent = text;
    option.disabled = Boolean(optionDisabled);
    element.append(option);
  });
  element.value = value;
  element.disabled = disabled;
  element.addEventListener("change", () => onChange(element.value));
  return element;
}

function labelled(text, control) {
  const label = document.createElement("label");
  label.className = "branch-legality";
  const span = document.createElement("span");
  span.textContent = text;
  label.append(span, control);
  return label;
}

function renderOwner(section, { lang, ownerEmpires, ownerStatus, originLocked, onChange, onOwnerEmpireChange }) {
  const h = overlordHoldings;
  const readOnly = Boolean(h.ownerEmpireId);
  const title = document.createElement("h3");
  title.textContent = t(lang, "holdingOwnerHeading");
  const note = document.createElement("p");
  note.className = "empire-note";
  note.textContent = t(lang, "holdingOwnerNote");
  section.append(title, note);

  const empires = [["", t(lang, "branchOwnerCustom")], ...ownerEmpires.map((profile) => [profile.id, profile.name])];
  if (ownerStatus === "missing") empires.push([h.ownerEmpireId, t(lang, "branchOwnerSavedCopy")(h.ownerEmpireName || "?")]);
  section.append(labelled(t(lang, "holdingOwnerEmpireLabel"), select("holding-owner-empire-select", empires, h.ownerEmpireId || "", (value) => onOwnerEmpireChange(value || null))));
  if (ownerStatus !== "custom") {
    const status = document.createElement("p");
    status.className = ownerStatus === "missing" ? "empire-authority-lock branch-owner-status" : "empire-note branch-owner-status";
    status.id = "holding-owner-status";
    status.dataset.status = ownerStatus;
    status.textContent = t(lang, ownerStatus === "missing" ? "holdingOwnerMissingNote" : "holdingOwnerLinkedNote")(h.ownerEmpireName || "?");
    section.append(status);
  }

  // Authority: a gestalt overlord has the Gestalt Consciousness ethic (and no Xenophobe).
  const authorities = [["", t(lang, "holdingOwnerAuthorityNone")], ...AUTHORITIES.map((authority) => [authority.id, t(lang, authority.i18nKey)])];
  section.append(labelled(t(lang, "holdingOwnerAuthorityLabel"), select("holding-owner-authority-select", authorities, h.ownerAuthorityId || "", (value) => {
    const gestalt = Boolean(AUTHORITIES.find((authority) => authority.id === value)?.gestalt);
    onChange({ ownerAuthorityId: value || null, ownerEthicIds: gestalt ? [GESTALT_CONSCIOUSNESS.id] : h.ownerEthicIds.filter((id) => id !== GESTALT_CONSCIOUSNESS.id) });
  }, readOnly)));

  const gestalt = h.ownerEthicIds.includes(GESTALT_CONSCIOUSNESS.id);
  const xenophobe = document.createElement("label");
  xenophobe.className = "branch-civic";
  const box = document.createElement("input");
  box.type = "checkbox";
  box.id = "holding-owner-xenophobe";
  box.checked = h.ownerEthicIds.some((id) => /xenophobe/i.test(id));
  box.disabled = readOnly || gestalt;
  box.addEventListener("change", () => onChange({ ownerEthicIds: box.checked ? [...h.ownerEthicIds, "xenophobe"] : h.ownerEthicIds.filter((id) => !/xenophobe/i.test(id)) }));
  const xenophobeText = document.createElement("span");
  xenophobeText.textContent = t(lang, "holdingOwnerXenophobe");
  xenophobe.append(box, xenophobeText);
  section.append(xenophobe);

  const count = document.createElement("p");
  count.className = "empire-points-label";
  count.textContent = t(lang, "branchOwnerCivicsCount")(h.ownerCivicIds.length, MAX_CIVICS);
  section.append(count);
  const grid = document.createElement("div");
  grid.className = "branch-civic-grid";
  const shown = [...new Set([...OVERLORD_CIVICS, ...h.ownerCivicIds])];
  shown.sort((a, b) => t(lang, a).localeCompare(t(lang, b))).forEach((key) => {
    const chosen = h.ownerCivicIds.includes(key);
    const label = document.createElement("label");
    label.className = "branch-civic holding-civic";
    label.classList.toggle("is-selected", chosen);
    label.classList.toggle("is-readonly", readOnly);
    label.dataset.civic = key;
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = chosen;
    input.disabled = readOnly || (!chosen && (h.ownerCivicIds.length >= MAX_CIVICS || h.ownerCivicIds.some((other) => civicsConflict(key, other))));
    input.addEventListener("change", () => onChange({ ownerCivicIds: input.checked ? [...h.ownerCivicIds, key] : h.ownerCivicIds.filter((other) => other !== key) }));
    const name = document.createElement("span");
    name.textContent = t(lang, key);
    label.append(input, name);
    grid.append(label);
  });
  section.append(grid);

  const origins = [["", t(lang, "holdingOwnerOriginNone")], ...OVERLORD_ORIGINS.map((origin) => [origin.id, t(lang, origin.i18nKey)])];
  section.append(labelled(t(lang, "holdingOwnerOriginLabel"), select("holding-owner-origin-select", origins, h.ownerOriginId || "", (value) => onChange({ ownerOriginId: value || null }), Boolean(originLocked))));
}

function renderAgreement(section, { lang, onChange }) {
  const h = overlordHoldings;
  const title = document.createElement("h3");
  title.textContent = t(lang, "holdingAgreementHeading");
  const note = document.createElement("p");
  note.className = "empire-note";
  note.textContent = t(lang, "holdingAgreementNote");
  section.append(title, note);
  const terms = HOLDING_LIMIT_TERMS.map((value) => [String(value), String(value)]);
  section.append(labelled(`${t(lang, "gn:agreement_terms/subject_holdings_limit")}:`, select("holding-limit-select", terms, String(h.limitTerm), (value) => onChange({ limitTerm: Number(value) }))));
  const types = [["", t(lang, "holdingSubjectTypeNone")], ...SPECIALIST_SUBJECT_TYPES.map((type) => [type.id, t(lang, type.i18nKey)])];
  section.append(labelled(t(lang, "holdingSubjectTypeLabel"), select("holding-specialist-select", types, h.specialistSubjectType || "", (value) => onChange({ specialistSubjectType: value || null }))));
}

function renderSlot(lang, index, open, onSlotChange) {
  const h = overlordHoldings;
  const card = document.createElement("div");
  card.className = "empire-authority-card branch-slot holding-slot";
  card.dataset.holdingSlot = String(index);
  const header = document.createElement("div");
  header.className = "empire-authority-header";
  const heading = document.createElement("strong");
  heading.textContent = t(lang, "branchSlotLabel")(index + 1);
  header.append(heading);
  card.append(header);
  const selectedId = h.slots[index] || "";
  const selected = HOLDINGS.find((building) => building.id === selectedId) || null;
  const unlocked = index < open;
  if (!unlocked && !selected) {
    card.classList.add("is-locked");
    const lock = document.createElement("em");
    lock.className = "empire-authority-lock";
    lock.textContent = t(lang, "holdingSlotLocked");
    card.append(lock);
    return card;
  }

  const ownerCtx = holdingOwnerContext();
  const hostCtx = holdingHostContext();
  const options = [["", t(lang, "branchSlotEmpty")]];
  [...HOLDINGS].sort((a, b) => buildingDisplayName(a).localeCompare(buildingDisplayName(b))).forEach((building) => {
    const reasons = holdingUnmet(building, ownerCtx, hostCtx).map((entry) => describeHoldingRule(lang, entry)).filter(Boolean);
    if (h.slots.some((id, slot) => slot !== index && id === building.id)) reasons.push(t(lang, "branchLimitReached")(1));
    const name = buildingDisplayName(building);
    options.push([building.id, reasons.length ? `${name} — ${reasons.join("; ")}` : name, reasons.length > 0 && building.id !== selectedId]);
  });
  const slotSelect = select(`holding-slot-select-${index + 1}`, options, selectedId, (value) => onSlotChange(index, value || null), !unlocked);
  slotSelect.className = "branch-slot-select";
  card.append(slotSelect);
  if (!selected) return card;

  const gives = buildingGives(selected, effectContext());
  const title = document.createElement("div");
  title.className = "branch-building-title";
  const img = document.createElement("img");
  img.src = `${IMAGE_BASE}${selected.img}`;
  img.alt = "";
  img.loading = "lazy";
  const name = document.createElement("span");
  name.textContent = buildingDisplayName(selected);
  title.append(img, name);
  title.title = buildingNotesText(gives).trim();
  card.append(title);

  const reason = h.present ? holdingInactiveReason(index, ownerCtx, hostCtx) : null;
  if (reason) {
    card.classList.add("is-inactive");
    const lock = document.createElement("em");
    lock.className = "empire-authority-lock";
    const why = reason === "locked" ? t(lang, "holdingSlotLockedShort")
      : reason === "duplicate" ? t(lang, "branchLimitReached")(1)
        : holdingUnmet(selected, ownerCtx, hostCtx).map((entry) => describeHoldingRule(lang, entry)).join("; ");
    lock.textContent = t(lang, "branchBuildingInactive")(why);
    card.append(lock);
  }
  if (Object.keys(gives.jobs || {}).length) card.append(renderJobsMini(gives.jobs));
  const stats = renderStatPills({ housing: gives.housing, amenities: gives.amenities, upkeep: gives.upkeep });
  if (stats) card.append(stats);
  const notes = buildingNotesText(gives).trim();
  if (notes) {
    const small = document.createElement("p");
    small.className = "empire-policy-federation-note";
    small.textContent = notes;
    card.append(small);
  }
  return card;
}

/**
 * Draws the holdings part into `container`.
 * options: { lang, ownerEmpires [{ id, name }], ownerStatus ("custom" | "linked" | "missing"), originLocked, onChange(patch),
 *            onOwnerEmpireChange(id|null), onSlotChange(index, holdingId) }
 */
export function renderOverlordHoldings(container, options) {
  if (!container) return;
  const { lang = getLang(), onChange } = options;
  const h = overlordHoldings;
  container.replaceChildren();
  const heading = document.createElement("h3");
  heading.className = "holding-heading";
  heading.textContent = t(lang, "holdingHeading");
  const note = document.createElement("p");
  note.className = "empire-note";
  note.textContent = t(lang, "holdingNote");
  container.append(heading, note);

  const toggle = document.createElement("label");
  toggle.className = "branch-present";
  const box = document.createElement("input");
  box.type = "checkbox";
  box.id = "holding-present-toggle";
  box.checked = h.present;
  box.addEventListener("change", () => onChange({ present: box.checked }));
  const text = document.createElement("span");
  text.textContent = t(lang, "holdingPresentLabel");
  toggle.append(box, text);
  container.append(toggle);
  if (!h.present) return;

  const owner = document.createElement("section");
  owner.className = "empire-policy-group";
  renderOwner(owner, { ...options, lang });
  const agreement = document.createElement("section");
  agreement.className = "empire-policy-group";
  renderAgreement(agreement, { ...options, lang });

  const slots = document.createElement("section");
  slots.className = "empire-policy-group";
  const title = document.createElement("h3");
  title.textContent = t(lang, "holdingSlotsHeading");
  const open = holdingSlotsOpen();
  const bonus = Object.entries(HOLDING_SLOT_CIVICS).filter(([key]) => h.ownerCivicIds.includes(key)).map(([key, amount]) => `+${amount} ${t(lang, key)}`);
  const label = document.createElement("p");
  label.className = "empire-points-label";
  label.id = "holding-slots-label";
  label.textContent = t(lang, "holdingSlotsLabel")(open, h.limitTerm, bonus.join(", "), HOLDING_MAX_SLOTS);
  const grid = document.createElement("div");
  grid.className = "empire-policy-grid";
  for (let index = 0; index < HOLDING_MAX_SLOTS; index += 1) grid.append(renderSlot(lang, index, open, options.onSlotChange));
  slots.append(title, label, grid);
  container.append(owner, agreement, slots);
}
