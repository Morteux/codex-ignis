/**
 * Registro de versiones de datos (P4) y procedencia de los datos del
 * simulador de planetas.
 *
 * ── Versión ─────────────────────────────────────────────────────────────
 * T6202: the current data set is Stellaris PC 4.6.2 "Corona Borealis" (T2530:
 * each collection says its own version; the ones not compared yet keep 4.5.2
 * "Cygnus"; 4.6.0 and 4.5.2 are kept as legacy versions for imports). El
 * selector de versión de la barra de resumen se alimenta de este registro,
 * así que añadir otra versión en el futuro es añadir una entrada aquí.
 *
 * ── Procedencia ─────────────────────────────────────────────────────────
 * Cada dato (edificio, empleo, ética, principio...) pertenece a una
 * "colección". En vez de repetir `rulesetId` + `source` + `verification` en
 * cientos de entradas de planet-data.js, empire-data.js, etc., la
 * procedencia se declara UNA vez por colección (DATA_COLLECTIONS) y
 * getProvenance(coleccion, idEntrada) la resuelve para cualquier entrada,
 * aplicando PROVENANCE_OVERRIDES si una entrada concreta se verifica (o se
 * marca como aproximada/no soportada) por separado. Así los archivos de
 * datos no se tocan y el estado de verificación vive en un único sitio.
 *
 * Estados de verificación (VERIFICATION):
 *  - unverified: transcrito de la wiki (páginas de 4.3/4.4) o no comprobable
 *    con los archivos del juego (reglas de apilado). Estado inicial de TODO.
 *  - wiki-verified: revisado contra la wiki de 4.5.2.
 *  - game-data-verified: revisado contra los archivos del juego (T1403: los
 *    de la 4.6.0, con reports/stellaris-pc-4.6.0/ y tests/smoke/data_switch.py).
 *  - approximated: valor aproximado/estimado, no exacto.
 *  - unsupported: mecánica reconocida pero no modelada.
 *
 * ── Guardado ────────────────────────────────────────────────────────────
 * stampRuleset() añade schemaVersion + rulesetId a cualquier objeto que se
 * vaya a guardar/exportar (planetas, imperios), y checkRuleset() valida lo
 * que se importa: una versión no soportada da un aviso, nunca se
 * reinterpreta en silencio. Aún no hay guardado de planetas (fase P6); estas
 * funciones son la base que usará.
 */

export const SCHEMA_VERSION = 1;

const VERIFICATION = {
  UNVERIFIED: "unverified",
  WIKI_VERIFIED: "wiki-verified",
  GAME_DATA_VERIFIED: "game-data-verified",
  APPROXIMATED: "approximated",
  UNSUPPORTED: "unsupported"
};

/** Claves i18n del nombre de cada estado de verificación. */
export const VERIFICATION_I18N_KEYS = {
  [VERIFICATION.UNVERIFIED]: "verificationUnverified",
  [VERIFICATION.WIKI_VERIFIED]: "verificationWikiVerified",
  [VERIFICATION.GAME_DATA_VERIFIED]: "verificationGameDataVerified",
  [VERIFICATION.APPROXIMATED]: "verificationApproximated",
  [VERIFICATION.UNSUPPORTED]: "verificationUnsupported"
};

/** Registro de versiones: id -> { id, label, game, version, codename, isCurrent }. `label` es un nombre propio y no se traduce. */
// T2530: the simulator data follows the 4.6.0 game files, so saved planets and empires are stamped with 4.6.0. The
// 4.5.2 entry stays so that the files saved before still import as a supported version (they load with the current
// data); `legacy` versions are not offered in the version selector.
// T6202: the current data set is 4.6.2 (owner, 2026-12-24: always the newest game version); 4.6.0 stays as a legacy
// version so that the planets and empires saved with it still import.
export const DATA_VERSIONS = [
  {
    id: "stellaris-pc-4.6.2",
    label: "Stellaris PC 4.6.2 — Corona Borealis (Current Dataset)",
    game: "Stellaris",
    platform: "PC",
    version: "4.6.2",
    codename: "Corona Borealis",
    isCurrent: true
  },
  {
    id: "stellaris-pc-4.6.0",
    label: "Stellaris PC 4.6.0 — Corona Borealis (previous dataset)",
    game: "Stellaris",
    platform: "PC",
    version: "4.6.0",
    codename: "Corona Borealis",
    isCurrent: false,
    legacy: true
  },
  {
    id: "stellaris-pc-4.5.2",
    label: "Stellaris PC 4.5.2 — Cygnus (previous dataset)",
    game: "Stellaris",
    platform: "PC",
    version: "4.5.2",
    codename: "Cygnus",
    isCurrent: false,
    legacy: true
  }
];

export const CURRENT_RULESET_ID = DATA_VERSIONS.find((version) => version.isCurrent).id;

export function getDataVersion(id) {
  return DATA_VERSIONS.find((version) => version.id === id) || null;
}

function isSupportedRuleset(id) {
  return getDataVersion(id) !== null;
}

const WIKI = "https://stellaris.paradoxwikis.com/";
/** T2523: sources of the collections switched to the 4.6.0 game files (folders of the game read by the extractor). */
// T6202: compared again with the 4.6.2 game files (reports/stellaris-pc-4.6.2/: the same differences as in 4.6.0).
const gameFiles460 = (folders) => folders.map((folder) => "game files 4.6.2: " + folder);

/**
 * Colecciones de datos y su procedencia. `file`: dónde viven los datos.
 * `sources`: de dónde se transcribieron (páginas de la wiki; todas
 * `unverified` hasta la fase P14). Opcionales: `tool` (herramienta que la
 * usa; sin él, el simulador) y `rulesetId` (versión propia de la colección;
 * sin él, CURRENT_RULESET_ID).
 */
export const DATA_COLLECTIONS = {
  buildings: {
    file: "js/planet-data.js",
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/buildings"]), ...["Buildings", "Resource_buildings", "Industry_buildings", "Research_buildings", "Unity_buildings"].map((page) => WIKI + page)],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  capitalBuildings: {
    file: "js/planet-data.js",
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/buildings"]), WIKI + "Capital_building"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  districts: {
    file: "js/planet-data.js",
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/districts", "common/zones"]), WIKI + "Districts", WIKI + "District_specialization"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  jobs: {
    file: "js/planet-data.js",
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/pop_jobs"]), WIKI + "Jobs"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  resources: {
    file: "js/planet-data.js",
    // T2530: names and icons of the 4.5.2 wiki. T1403: every simulator resource is a 4.6.0 resource
    // (common/strategic_resources, Zro = sr_zro; amenities are a planet value), checked in T1402; the names are the
    // simulator's short forms (Energy, Physics...).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/strategic_resources"]), WIKI + "Resources"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  designations: {
    file: "js/designation-data.js",
    // T2530: effects compared with the 4.6.0 game files (report_differences.py, modifiers) and switched where they
    // differed (DECISIONS_TO_REVIEW.md); the wiki pages stay as the source of texts and modelling notes.
    // T1403: reviewed in T1402 (no difference left but the documented ones).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/colony_types", "common/static_modifiers"]), WIKI + "Designation"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  ethics: {
    file: "js/empire-data.js",
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md). T2537: plus the eight Absolute
    // ethics of 4.6.0, taken from the game files.
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/ethics"]), WIKI + "Ethics"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  authorities: {
    file: "js/empire-data.js",
    // T2530: effects compared with the 4.6.0 game files (report_differences.py, modifiers) and switched where they
    // differed (DECISIONS_TO_REVIEW.md); the wiki pages stay as the source of texts and modelling notes.
    // T1403: reviewed in T1402 (no difference left but the documented ones).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/governments/authorities"]), WIKI + "Government"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  civicRules: {
    file: "js/civic-rules.js",
    // T2535: requirements generated from the potential / possible of the 4.6.0 civics (tools/extract/build_civic_rules.py,
    // changes in reports/stellaris-pc-4.6.0/civic_rules.md); the wiki pages stay the source of the CIVIC_AUTHORITIES
    // fallback of the civics without game conditions.
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/governments/civics"]), ...["Civics", "Hive_mind_civics", "Machine_intelligence_civics", "Corporate_civics"].map((page) => WIKI + page)],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  civicEffects: {
    file: "js/civic-effects-data.js",
    // Generated from the modifiers of the 4.6.0 civics (tools/extract/build_civic_effects.py).
    rulesetId: "stellaris-pc-4.6.2",
    sources: gameFiles460(["common/governments/civics"]),
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  policies: {
    file: "js/policy-data.js",
    // T2530: effects compared with the 4.6.0 game files (report_differences.py, modifiers) and switched where they
    // differed (DECISIONS_TO_REVIEW.md); the wiki pages stay as the source of texts and modelling notes.
    // T1403: reviewed in T1402 (no difference left but the documented ones).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/policies"]), WIKI + "Economic_policies", WIKI + "Diplomatic_policies"],
    // P16.10: tasas de cambio y efectos revisados contra las páginas 4.5.2; los requisitos de tradición/federación/origen siguen sin modelarse (ver policy-data.js).
    // T1403: game-data-verified: their modifiers equal the 4.6.0 policies (T2530, T1402); the trade conversions are
    // scripted values the report does not compare (kept from the 4.5.2 wiki review).
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  edicts: {
    file: "js/edict-data.js",
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/edicts"]), WIKI + "Edicts"],
    // P18: valores transcritos de la página 4.5.2; las decisiones de modelado (tradiciones cumplidas, % de felicidad como puntos) se revisan en P14.
    // T1403: cost and upkeep equal the 4.6.0 edicts (T1402). T1407: their effects compared with the 4.6.0 edict
    // modifiers (report_differences.py) and switched where they differed: game-data-verified.
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  branchOffices: {
    file: "js/branch-office-data.js",
    // P19.1: branch office buildings placed by another (corporate) empire, slots per capital tier.
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/buildings"]), WIKI + "Holdings", WIKI + "Capital_building"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  jobSwaps: {
    file: "js/game-job-data.js",
    // T5102: every job and job swap of the game files, generated by tools/extract/build_sim_jobs.py.
    rulesetId: "stellaris-pc-4.6.2",
    sources: gameFiles460(["common/pop_jobs", "common/scripted_triggers"]),
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  stackingRules: {
    file: "js/stacking-rules.js",
    // T2530: the game files do not give how the engine stacks modifiers (GDD §9.1); the same rules serve 4.6.0.
    // T1403: stays unverified: the stacking happens in the game engine, not in the files the extractor reads.
    rulesetId: "stellaris-pc-4.5.2",
    // La wiki no da la fórmula de apilado: las reglas son las del propio simulador (todo aditivo) y están pendientes de la verificación con los archivos del juego.
    sources: [WIKI + "Jobs", WIKI + "Empire_modifiers"],
    verification: VERIFICATION.UNVERIFIED
  },
  bodyTypeRules: {
    file: "js/body-type-data.js",
    // P10.1: base modifiers, district sets, special capitals and jobs per body type (special planets).
    // T2523: values switched to the 4.6.0 game files (reports/stellaris-pc-4.6.0/); the wiki pages stay as the
    // source of what the game files do not give (texts, modelling notes). T1403: reviewed against them in T1402
    // (the report differences left are modelling choices, DECISIONS_TO_REVIEW.md).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/districts", "common/planet_classes"]), ...["Celestial_object", "Districts", "District_specialization", "Capital_building", "Designation", "Jobs"].map((page) => WIKI + page)],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  celestialTypes: {
    file: "js/celestial-data.js",
    // T1403: matched with the 4.6.0 planet classes (reports/stellaris-pc-4.6.0/planet_classes.md, names and icons; the
    // Ring World, Shattered Ring World and Nanite World are megastructures / deposits, not planet classes).
    rulesetId: "stellaris-pc-4.6.2",
    // No hay una página de la wiki dedicada a tipos de planeta entre las aportadas: la lista sale de los iconos de la carpeta planets/ de la API de assets.
    sources: [...gameFiles460(["common/planet_classes"]), "https://morteux.github.io/StellarisAssets/planets/"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  planetModifiers: {
    file: "js/planet-modifier-data.js",
    // T2530: effects compared with the 4.6.0 game files (report_differences.py, modifiers) and switched where they
    // differed (DECISIONS_TO_REVIEW.md); the wiki pages stay as the source of texts and modelling notes.
    // T1403: reviewed in T1402 (no difference left but the documented ones).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/planet_modifiers", "common/static_modifiers"]), WIKI + "Planet_modifiers"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  planetaryFeatures: {
    file: "js/planetary-features-data.js",
    // T2530: effects compared with the 4.6.0 game files (report_differences.py, modifiers) and switched where they
    // differed (DECISIONS_TO_REVIEW.md); the wiki pages stay as the source of texts and modelling notes.
    // T1403: reviewed in T1402 (no difference left but the documented ones).
    rulesetId: "stellaris-pc-4.6.2",
    sources: [...gameFiles460(["common/deposits"]), WIKI + "Planetary_features"],
    verification: VERIFICATION.GAME_DATA_VERIFIED
  },
  technologies: {
    // T3006: tech tree data (tech-tree.html), generated from the game files by
    // tools/extract/build_tech_data.py. Its own game version and tool: it does not count in the
    // simulator's verification summary. T2526: the current version is 4.6.0 (683 technologies);
    // the 4.5.4 file (game-data-verified in T1406) stays selectable in js/tech-versions.js.
    // T1403: 4.6.0 game-data-verified too: the file is a fresh build of the 4.6.0 extractor output.
    tool: "tech-tree",
    rulesetId: "stellaris-pc-4.6.2",
    file: "js/tech-data/stellaris-pc-4.6.2.js",
    sources: ["common/technology", "common/technology/category", "common/technology/tier", "localisation/english"].map((folder) => "game files 4.6.2: " + folder),
    verification: VERIFICATION.GAME_DATA_VERIFIED
  }
};

/** Correcciones por entrada: clave "coleccion:idEntrada" -> { verification?, sources? }. Vacío hasta que se verifique algo por separado. */
const PROVENANCE_OVERRIDES = {};

/** Procedencia de una entrada concreta: { rulesetId, collection, file, sources, verification }. null si la colección no existe. */
function getProvenance(collectionId, entryId) {
  const collection = DATA_COLLECTIONS[collectionId];
  if (!collection) return null;
  const override = (entryId != null && PROVENANCE_OVERRIDES[`${collectionId}:${entryId}`]) || {};
  return {
    rulesetId: collection.rulesetId || CURRENT_RULESET_ID,
    collection: collectionId,
    file: collection.file,
    sources: override.sources || collection.sources,
    verification: override.verification || collection.verification
  };
}

/**
 * Recuento de colecciones por estado de verificación (solo a nivel de colección; los overrides por
 * entrada no se cuentan). `tool`: solo las colecciones de esa herramienta (sin `tool` = simulador).
 */
export function verificationSummary(tool = "planet-sim") {
  const counts = {};
  Object.values(DATA_COLLECTIONS).filter((collection) => (collection.tool || "planet-sim") === tool).forEach((collection) => {
    counts[collection.verification] = (counts[collection.verification] || 0) + 1;
  });
  return counts;
}

/** Añade schemaVersion y rulesetId a un objeto que se va a guardar o exportar (sin modificar el original). */
export function stampRuleset(data, rulesetId = CURRENT_RULESET_ID) {
  return { schemaVersion: SCHEMA_VERSION, rulesetId, ...data };
}

/**
 * Valida el rulesetId de un objeto importado.
 * status: "ok" (versión soportada) | "missing" (no trae versión) |
 * "unsupported" (versión desconocida). Quien importe debe avisar al usuario
 * en los dos últimos casos y nunca reinterpretar los datos en silencio.
 */
export function checkRuleset(data) {
  const rulesetId = data && typeof data === "object" ? data.rulesetId : undefined;
  if (!rulesetId) return { status: "missing", rulesetId: null };
  return { status: isSupportedRuleset(rulesetId) ? "ok" : "unsupported", rulesetId };
}
