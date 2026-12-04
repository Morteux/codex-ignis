/**
 * Planet simulator, Planet tab: job rows (staffing sliders, swap notes, unapplied swaps),
 * jobs counter and the non-resource effects of jobs.
 */

import { t } from "./i18n.js";
import { getLang } from "./page-shell.js";
import { JOB_STRATA, STRATUM_I18N_KEYS, STAT_EFFECTS, divideEffect } from "./planet-data.js";
import { GAME_JOBS } from "./game-job-data.js";
import { swapOfBase, swapRuleMet, unappliedSwaps, unmodelledSwapRules } from "./job-swaps.js";
import { STELLARIS_ASSETS_BASE as IMAGE_BASE } from "./asset-config.js";
import { updatePlanetState } from "./planet-state.js";
import { createInfoPanel, syncInfoButtons } from "./info-panels.js";
import { refreshEconomyOnly } from "./planet-sim-production-ui.js";
import { refresh } from "./planet-sim.js";
import { sanitizeCivilians } from "./planet-sim-rules.js";
import { jobAssignments, jobStats, jobInfo, manualJobs } from "./planet-sim-state.js";
import { describeSwapRule, notComputedText, jobName, formatAmount, displayAmount, resourceName, jobIcon, resourceIcon } from "./planet-sim-text.js";

const summaryPopulationEl = document.querySelector("#planet-jobs-counter");

const nonResourceEl = document.querySelector("#planet-nonresource");

/** P21.4: "Replaces <base> · weight · conditions" of a swapped job row. */
function renderSwapNote(jobId, swapInfo) {
  const base = swapInfo && Object.keys(swapInfo.applied).find((key) => swapInfo.applied[key] === jobId && swapInfo.baseJobIds.includes(key));
  const swap = base && swapOfBase(jobId, base);
  if (!swap) return null;
  const note = document.createElement("div");
  note.className = "planet-job-swap-note";
  const line = document.createElement("span");
  // Of an "one of" condition only the met alternatives are shown.
  const built = (rule) => (rule.type === "building" ? { ...rule, ids: rule.ids.filter((id) => swapInfo.context.buildingIds.includes(id)) } : rule);
  const reasons = swap.requires.map((rule) => (rule.type === "anyOf"
    ? rule.rules.filter((inner) => swapRuleMet(inner, swapInfo.context)).map((inner) => describeSwapRule(built(inner))).join(" / ")
    : describeSwapRule(built(rule)))).filter(Boolean);
  line.textContent = [t(getLang(), "jobSwapReplaces").replace("{job}", jobName(base)), t(getLang(), "jobSwapWeight").replace("{n}", String(swap.weight)), ...reasons].join(" · ");
  note.append(line);
  return note;
}

/** P21.4: swaps of the planet's base jobs that the simulator cannot apply because a condition is not modelled. */
export function renderUnappliedSwaps(swapInfo) {
  if (!swapInfo) return null;
  const entries = unappliedSwaps(swapInfo.baseJobIds, swapInfo.context);
  if (!entries.length) return null;
  const box = document.createElement("details");
  box.className = "planet-job-swaps-unapplied";
  const summary = document.createElement("summary");
  summary.textContent = `${t(getLang(), "jobSwapsNotAppliedTitle")} (${entries.length})`;
  box.append(summary);
  const list = document.createElement("ul");
  entries.forEach((swap) => {
    const item = document.createElement("li");
    const missing = [...new Set(unmodelledSwapRules(swap.requires, swapInfo.context).map((rule) => t(getLang(), rule.i18nKey || "reqOtherCondition")))];
    item.textContent = `${jobName(swap.base)} → ${jobName(swap.id)}: ${t(getLang(), "requirementUnmodelled")}${missing.join(" / ")}`;
    list.append(item);
  });
  box.append(list);
  return box;
}

let manualJobsOpen = false;

/** T5103: jobs entered by hand: the ones added, with their number (×100), and a list of every job of the game to add more. */
export function renderManualJobs() {
  const box = document.createElement("details");
  box.className = "planet-job-swaps-unapplied planet-manual-jobs";
  box.open = manualJobsOpen;
  box.addEventListener("toggle", () => { manualJobsOpen = box.open; });
  const summary = document.createElement("summary");
  summary.textContent = t(getLang(), "manualJobsTitle");
  const note = document.createElement("p");
  note.textContent = t(getLang(), "manualJobsNote");
  box.append(summary, note);
  Object.entries(manualJobs).forEach(([jobId, raw]) => {
    const label = document.createElement("label");
    label.className = "planet-manual-job";
    label.append(jobIcon(jobId), `${jobName(jobId)} `);
    const input = Object.assign(document.createElement("input"), { type: "number", min: "0", step: "100", value: String(raw) });
    input.dataset.manualJob = jobId;
    input.setAttribute("aria-label", t(getLang(), "manualJobsCount").replace("{job}", jobName(jobId)));
    input.addEventListener("change", () => {
      const value = sanitizeCivilians(input.value);
      if (value) manualJobs[jobId] = value;
      else delete manualJobs[jobId];
      refresh();
    });
    label.append(input);
    box.append(label);
  });
  const select = document.createElement("select");
  select.className = "planet-manual-jobs-select";
  select.setAttribute("aria-label", t(getLang(), "manualJobsSelect"));
  select.append(new Option(t(getLang(), "manualJobsSelect"), ""));
  Object.keys(GAME_JOBS).filter((jobId) => !GAME_JOBS[jobId].swapOf && !manualJobs[jobId])
    .map((jobId) => [jobName(jobId), jobId]).sort((a, b) => a[0].localeCompare(b[0], getLang() === "jp" ? "ja" : getLang()))
    .forEach(([name, jobId]) => select.append(new Option(name, jobId)));
  select.addEventListener("change", () => {
    if (!select.value) return;
    manualJobs[select.value] = 100;
    refresh();
  });
  box.append(select);
  return box;
}

/**
 * Fila de un empleo en el resumen: icono+nombre+empleos creados a la
 * izquierda, slider de dotación en el medio, empleos cubiertos y recursos
 * que aporta a la derecha. Plantilla completa asumida (decisión del GDD):
 * por defecto TODOS los empleos creados están cubiertos (100 %); el slider
 * es solo un ajuste opcional (override) para reducir la dotación.
 * `capacity` y `jobAssignments[jobId]` están en la escala ×100 de los
 * datos de origen (no en pops reales): así el slider de paso 10 tiene
 * recorrido real. Los recursos de la derecha SÍ se muestran ya convertidos
 * a unidades reales (única división, con divideEffect, al calcularlos).
 */
export function renderJobSliderRow(jobId, capacity, unitOutputs, swapInfo) {
  const assigned = jobAssignments[jobId] || 0;

  const row = document.createElement("div");
  row.className = "planet-job-row";

  const info = document.createElement("div");
  info.className = "planet-job-row-info";
  info.append(jobIcon(jobId));
  const label = document.createElement("span");
  label.textContent = `${jobName(jobId)} · ${t(getLang(), "planetSimJobCreatedLabel")(formatAmount(capacity))}`;
  info.append(label);
  info.title = notComputedText(jobInfo[jobId]);
  row.append(info);
  const swapNote = renderSwapNote(jobId, swapInfo);
  if (swapNote) row.append(swapNote);

  const decreaseBtn = document.createElement("button");
  decreaseBtn.type = "button";
  decreaseBtn.className = "planet-job-step-btn";
  decreaseBtn.textContent = "−";
  decreaseBtn.title = t(getLang(), "planetSimJobStepTooltip");
  decreaseBtn.setAttribute("aria-label", t(getLang(), "a11yJobStepDown")(jobName(jobId)));

  const slider = document.createElement("input");
  slider.type = "range";
  slider.className = "planet-job-slider";
  slider.min = "0";
  slider.max = String(capacity);
  slider.step = "10";
  slider.value = String(assigned);
  slider.setAttribute("aria-label", `${jobName(jobId)} — ${t(getLang(), "planetSimJobStaffedLabel")}`);
  slider.title = t(getLang(), "planetSimJobOverrideHint");

  const increaseBtn = document.createElement("button");
  increaseBtn.type = "button";
  increaseBtn.className = "planet-job-step-btn";
  increaseBtn.textContent = "+";
  increaseBtn.title = t(getLang(), "planetSimJobStepTooltip");
  increaseBtn.setAttribute("aria-label", t(getLang(), "a11yJobStepUp")(jobName(jobId)));

  const valueLabel = document.createElement("span");
  valueLabel.className = "planet-job-row-value";
  valueLabel.title = t(getLang(), "planetSimJobStaffedLabel");

  const output = document.createElement("div");
  output.className = "planet-job-row-output";

  /** Repinta solo el valor y los recursos de ESTA fila (sin tocar el slider ni recrearlo), a partir de la dotación recién asignada. */
  function updateRowDisplay(newAssigned) {
    // Los empleos y la población que los ocupa se muestran en escala ×100, como en la wiki.
    valueLabel.textContent = formatAmount(newAssigned);
    row.classList.toggle("is-override", newAssigned < capacity);
    output.replaceChildren();
    // unitOutputs ya incluye los bonos de edificios y la eficacia de la designación.
    Object.entries(unitOutputs || {}).forEach(([resourceId, perJob]) => {
      const amount = perJob * divideEffect(newAssigned);
      if (Math.abs(amount) < 0.001) return;
      const pill = document.createElement("span");
      pill.className = `planet-job-output-pill ${amount < 0 ? "is-negative" : "is-positive"}`;
      pill.append(resourceIcon(resourceId));
      const amountLabel = document.createElement("span");
      amountLabel.textContent = formatAmount(displayAmount(resourceId, amount), true);
      pill.append(amountLabel);
      output.append(pill);
    });
    effectPills(jobId, newAssigned, false).forEach((pill) => output.append(pill));
  }
  updateRowDisplay(assigned);

  /** Aplica un nuevo valor de dotación (empleos cubiertos): guarda el estado, repinta esta fila en el sitio y refresca el resto de la economía sin recrear ningún slider (para no interrumpir el arrastre). */
  function commitChange(newValue) {
    const clamped = Math.max(0, Math.min(capacity, newValue));
    jobAssignments[jobId] = clamped;
    slider.value = String(clamped);
    updateRowDisplay(clamped);
    refreshEconomyOnly();
  }

  // "input" (no "change"): se quiere ver el resultado en vivo mientras se
  // arrastra. Como commitChange() no recrea el propio slider (solo llama a
  // refreshEconomyOnly(), que no toca #planet-summary), el arrastre no se
  // interrumpe.
  slider.addEventListener("input", () => {
    commitChange(Number(slider.value));
  });

  // Clic: ±10 · Ctrl/Cmd+clic: ±100 · Mayús+clic: sube al 100 % (+) o baja al 0 % (−).
  function stepFor(event, direction) {
    const current = jobAssignments[jobId] || 0;
    if (event.shiftKey) return direction > 0 ? capacity : 0;
    return current + direction * ((event.ctrlKey || event.metaKey) ? 100 : 10);
  }
  decreaseBtn.addEventListener("click", (event) => commitChange(stepFor(event, -1)));
  increaseBtn.addEventListener("click", (event) => commitChange(stepFor(event, 1)));

  row.append(decreaseBtn, slider, increaseBtn, valueLabel, output);

  return row;
}

export function renderJobsMini(jobs) {
  const entries = Object.entries(jobs).filter(([, raw]) => raw > 0);
  const wrapper = document.createElement("span");
  wrapper.className = "planet-catalog-jobs";
  entries.forEach(([jobId, raw]) => {
    const pill = document.createElement("span");
    pill.className = "planet-catalog-job-pill";
    pill.title = `+${formatAmount(raw)} ${jobName(jobId)}`;
    pill.append(jobIcon(jobId));
    const label = document.createElement("span");
    label.textContent = formatAmount(raw);
    pill.append(label);
    wrapper.append(pill);
  });
  return wrapper;
}

/* ── Paneles de resumen y producción ─────────────────────────────────── */

/** Contador "empleos creados / empleos asumidos cubiertos" (escala ×100, como los datos de la wiki). */
export function updateJobsCounter(jobIds, jobCapacities) {
  const created = jobIds.reduce((sum, jobId) => sum + (jobCapacities[jobId] || 0), 0);
  const staffed = jobIds.reduce((sum, jobId) => sum + (jobAssignments[jobId] || 0), 0);
  const createdText = formatAmount(created);
  const staffedText = formatAmount(staffed);
  if (summaryPopulationEl) {
    summaryPopulationEl.textContent = t(getLang(), "planetSimJobsCounter")(createdText, staffedText);
  }
  updatePlanetState({ populationText: staffedText });
}

/** Píldoras con los efectos (jobStats) de un empleo (estabilidad, delincuencia...), multiplicados por los empleos cubiertos (escala ×100). withLabel: añade el nombre de la estadística. */
/** Píldora de una estadística sin recurso (estabilidad, delincuencia, ejércitos de defensa...) con su signo y color. */
function statPill(statId, amount, withLabel) {
  const stat = STAT_EFFECTS[statId];
  const pill = document.createElement("span");
  // Para delincuencia, menos es mejor: se pinta en verde cuando baja.
  const good = statId === "crime" ? amount < 0 : amount > 0;
  pill.className = `planet-job-output-pill ${good ? "is-positive" : "is-negative"}`;
  pill.title = t(getLang(), stat.i18nKey);
  const icon = document.createElement("img");
  icon.src = `${IMAGE_BASE}${stat.img}`;
  icon.alt = "";
  icon.loading = "lazy";
  pill.append(icon);
  const text = document.createElement("span");
  text.textContent = `${withLabel ? `${t(getLang(), stat.i18nKey)} ` : ""}${formatAmount(amount, true)}`;
  pill.append(text);
  return pill;
}

/** Píldoras con los efectos (jobStats) de un empleo, multiplicados por los empleos cubiertos (escala ×100). withLabel: añade el nombre de la estadística. */
function effectPills(jobId, assignedRaw, withLabel) {
  return Object.entries(jobStats[jobId] || {}).map(([statId, perJob]) => statPill(statId, perJob * divideEffect(assignedRaw), withLabel));
}

export function renderNonResourceEffects(jobIds, conditions) {
  const nonResourceEntries = Object.keys(jobStats).filter((jobId) => Object.keys(jobStats[jobId]).length && (jobAssignments[jobId] || 0) > 0);
  const lowHappinessCrime = conditions && conditions.crime ? conditions.crime.fromHappiness : 0;
  const buildingStats = conditions?.buildingStats || [];
  if ((nonResourceEntries.length || buildingStats.length || lowHappinessCrime > 0) && nonResourceEl) {
    nonResourceEl.replaceChildren();
    const heading = document.createElement("p");
    heading.className = "planet-nonresource-heading";
    heading.textContent = t(getLang(), "planetSimNonResourceHeading");
    nonResourceEl.append(heading);
    // Defence armies and naval capacity of the capital and the buildings: they do not depend on the staffing.
    buildingStats.forEach((building) => {
      const line = document.createElement("div");
      line.className = "planet-nonresource-line";
      const img = document.createElement("img");
      img.className = "planet-nonresource-icon";
      img.src = `${IMAGE_BASE}${building.img}`;
      img.alt = "";
      line.append(img);
      const text = document.createElement("span");
      text.textContent = `${t(getLang(), building.i18nKey)} —`;
      line.append(text, ...["defenseArmies", "navalCapacity"].filter((stat) => building[stat]).map((stat) => statPill(stat, building[stat], true)));
      nonResourceEl.append(line);
    });
    nonResourceEntries.forEach((jobId) => {
      const line = document.createElement("div");
      line.className = "planet-nonresource-line";
      line.append(jobIcon(jobId));
      const text = document.createElement("span");
      text.textContent = `${formatAmount(jobAssignments[jobId])} ${jobName(jobId)} —`;
      line.append(text);
      effectPills(jobId, jobAssignments[jobId], true).forEach((pill) => line.append(pill));
      nonResourceEl.append(line);
    });
    if (lowHappinessCrime > 0) {
      // P9.5: delincuencia que producen los pops por baja felicidad (solo informativa), junto a la de los empleos.
      const line = document.createElement("div");
      line.className = "planet-nonresource-line";
      line.dataset.effect = "crimeFromHappiness";
      const text = document.createElement("span");
      text.textContent = `${t(getLang(), "conditionsCrimeHappiness")} —`;
      line.append(text, statPill("crime", lowHappinessCrime, true));
      nonResourceEl.append(line);
    }
  } else if (nonResourceEl) {
    nonResourceEl.replaceChildren();
  }
}

/** P17.3: panel "i" del resumen de empleos (dotación, escala ×100, controles, estratos con su eficacia actual, efectos no recurso). */
export function renderJobsInfo(totals, jobIds) {
  const slot = document.querySelector("#planet-jobs-info-slot");
  if (!slot) return;
  syncInfoButtons(getLang());
  const info = createInfoPanel("planet-jobs");
  const addLine = (text) => {
    const line = document.createElement("p");
    line.className = "planet-modifier-stacking";
    line.textContent = text;
    info.append(line);
  };
  const created = jobIds.reduce((sum, jobId) => sum + (totals.jobCapacities[jobId] || 0), 0);
  const staffed = jobIds.reduce((sum, jobId) => sum + (jobAssignments[jobId] || 0), 0);
  addLine(t(getLang(), "jobsInfoStaffing")(formatAmount(created), formatAmount(staffed)));
  addLine(t(getLang(), "jobsInfoScale"));
  addLine(t(getLang(), "jobsInfoControls"));
  // Eficacia por estrato: modificadores stratumEfficiency (T2528: the stratum output % is step 4, not efficiency).
  const byStratum = {};
  (totals.modifiers || []).forEach((modifier) => {
    if (modifier.category === "stratumEfficiency" && modifier.stratum) {
      byStratum[modifier.stratum] = (byStratum[modifier.stratum] || 0) + modifier.value;
    }
  });
  const list = JOB_STRATA.filter((stratum) => Math.abs(byStratum[stratum] || 0) > 1e-9)
    .map((stratum) => `${t(getLang(), STRATUM_I18N_KEYS[stratum])} ${formatAmount(byStratum[stratum] * 100, true)}%`).join(" · ");
  addLine(t(getLang(), "jobsInfoStrata")(list || t(getLang(), "jobsInfoStrataNone")));
  addLine(t(getLang(), "jobsInfoNonResource"));
  slot.replaceChildren(info);
}
