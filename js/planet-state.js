/**
 * Estado compartido del planeta actual, para el panel fijo de resumen
 * (js/planet-summary.js). Cada módulo dueño de un dato lo escribe aquí
 * cuando cambia (planet-sim.js para tamaño/población, celestial.js para el
 * tipo de cuerpo celeste); al ser un módulo ES, cualquier archivo que lo
 * importe recibe la MISMA instancia de `state`, así que no hace falta
 * pasarse referencias entre scripts.
 */

import { CURRENT_RULESET_ID } from "./data-version.js";

const state = {
  rulesetId: CURRENT_RULESET_ID,
  celestialTypeId: null,
  designationId: null,
  ethicIds: [],
  authorityId: null,
  originId: null, // P10.6: origin of the empire (js/empire-data.js ORIGINS; null = no modelled origin)
  nomadic: false, // T5609: nomadic empire (a nomadic origin needs it, a settled one forbids it)
  civicIds: [],
  policyIds: {}, // políticas del imperio { grupo: idOpcion } (js/policy-data.js, P16); solo los grupos que aplican al tipo de imperio
  traditionIds: [], // T5614: completed tradition trees of the empire (js/tradition-rules.js)
  edictIds: [], // edictos activos del imperio (js/edict-data.js, P18)
  livingStandardId: "decentConditions", // P20: living standard of the empire (js/living-standard-data.js)
  speciesType: "organic",
  empireId: null,
  empireModified: false,
  planetId: null, // id del planeta guardado que se está editando (null = borrador sin guardar), ver js/planet-library.js
  planetName: "",
  planetSize: null,
  populationText: null
};

const listeners = new Set();

/** Lectura directa del estado actual (no reactiva: para pintar una vez). */
export function getPlanetState() {
  return state;
}

/** Aplica cambios parciales al estado y avisa a quien esté suscrito. */
export function updatePlanetState(patch) {
  Object.assign(state, patch);
  listeners.forEach((fn) => fn(state));
}

/** Se llama a `fn` cada vez que el estado cambia (no en el momento de suscribirse). */
export function onPlanetStateChange(fn) {
  listeners.add(fn);
}

/**
 * Aviso de "se acaba de cambiar de imperio" (P5.4): lo emite js/empire.js
 * cuando el usuario elige otro imperio guardado, DESPUÉS de haber publicado
 * su configuración en el estado. js/planet-sim.js lo escucha para avisar de
 * cuántos edificios han quedado inactivos por requisitos (no se borra
 * ninguno). Editar la pestaña Imperio a mano NO lo emite.
 */
const empireSwitchListeners = new Set();

export function onEmpireSwitched(fn) {
  empireSwitchListeners.add(fn);
}

export function emitEmpireSwitched(detail) {
  empireSwitchListeners.forEach((fn) => fn(detail));
}

/**
 * Aviso de "las políticas del imperio se han cambiado solas" (P16.3): lo emite
 * js/empire.js cuando el cambio de éticas/autoridad/principios hace que una
 * política deje de ser válida (detail.changes: [{ group, from, to }]) o cuando el
 * imperio pasa de normal a gestalt o al revés (detail.typeChange: true y
 * detail.changes con lo que se ha restablecido). js/planet-sim.js lo muestra.
 */
const policyResetListeners = new Set();

export function onPoliciesReset(fn) {
  policyResetListeners.add(fn);
}

export function emitPoliciesReset(detail) {
  policyResetListeners.forEach((fn) => fn(detail));
}

/**
 * Aviso de "se han desactivado edictos" (P18.3): lo emite js/empire.js cuando un cambio de éticas, autoridad o
 * principios deja edictos activos sin sus requisitos (detail.removed: [ids]). js/planet-sim.js lo muestra.
 */
const edictRemovedListeners = new Set();

export function onEdictsRemoved(fn) {
  edictRemovedListeners.add(fn);
}

export function emitEdictsRemoved(detail) {
  edictRemovedListeners.forEach((fn) => fn(detail));
}

/** T5614: tradition trees unmarked because the empire can no longer have them (detail.removed: [tree ids]); js/planet-sim-events.js shows it. */
const traditionRemovedListeners = new Set();

export function onTraditionsRemoved(fn) {
  traditionRemovedListeners.add(fn);
}

export function emitTraditionsRemoved(detail) {
  traditionRemovedListeners.forEach((fn) => fn(detail));
}
