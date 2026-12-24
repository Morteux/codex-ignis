/**
 * Datos del Simulador de Planetas (architect.html).
 *
 * Fuentes: wiki oficial de Stellaris (Buildings, Resource/Industry/Research/
 * Unity buildings, Jobs, Districts; versión 4.4). No hay números inventados;
 * donde la wiki no da un valor exacto y se usa el valor base estable y bien
 * documentado de la comunidad, se anota junto al dato.
 *
 * ── Sobre la escala ×100 ───────────────────────────────────────────────
 * Los efectos de los edificios (empleos que otorgan, vivienda, comodidades)
 * están guardados aquí TAL CUAL aparecen en la wiki: como enteros ×100
 * (p. ej. "+200 Metalúrgicos" se guarda como 200, no como 2). Esto es a
 * propósito, para poder copiar y pegar los números directamente de la wiki
 * al añadir edificios nuevos sin tener que hacer la división mentalmente.
 * La división por 100 se hace en un único sitio (EFFECT_SCALE / divideEffect)
 * y se aplica siempre en el momento de calcular o mostrar, nunca al guardar
 * los datos.
 * El mantenimiento (upkeep) y el coste de construcción NO usan esta escala:
 * en la wiki ya aparecen como números normales (p. ej. "-2 energía" es -2,
 * no -200), así que se guardan tal cual.
 *
 * ── Origen de las imágenes ─────────────────────────────────────────────
 * Igual que en el bingo (ver js/bingo-data.js), las imágenes se sirven desde
 * la API de assets de Stellaris (https://morteux.github.io/StellarisAssets/).
 * Las rutas de aquí se han verificado contra el árbol de esa API: las
 * carpetas "buildings/" y "jobs/" usan nombres en minúsculas
 * (p. ej. "building_precinct_house.png", "job_technician.png"), mientras que
 * "resources/" usa mayúscula inicial (p. ej. "Energy.png", "Alloys.png").
 */
import { GAME_BUILDINGS, ZONE_SETS } from "./game-building-data.js";

/** Los efectos de edificio (empleos, vivienda, comodidades) se guardan ×100; se dividen aquí, en un único sitio. */
export const EFFECT_SCALE = 100;
export function divideEffect(rawAmount) {
  return rawAmount / EFFECT_SCALE;
}

/**
 * Reglas reales de ranuras de edificios de una colonia:
 * - 6 ranuras base en el distrito principal (una de ellas la ocupa siempre
 *   el edificio capital, ver CAPITAL_SETS).
 * - El distrito urbano tiene 2 especializaciones independientes (ver
 *   DISTRICTS.urban.specializationOptions); cada una que se elija añade 3
 *   ranuras más. Construir copias del distrito urbano NO añade ranuras: solo
 *   escala los empleos de las especializaciones ya elegidas (ver
 *   computeTotals en planet-sim.js).
 * - Cada categoría de distrito de recursos básicos (generador/minería/
 *   agricultura) que tenga una especialización con ranuras elegida añade
 *   3 ranuras más (una vez por categoría, no por copia de distrito).
 * - Tope real de 21 ranuras de edificios por colonia, venga de donde venga
 *   el resto de ranuras.
 */
const BUILDING_SLOT_RULES = {
  base: 6,
  perExtraGroup: 3,
  max: 21
};

/** specializedUrbanSlots: nº de las 2 especializaciones del distrito urbano ya elegidas (0-2). specializedResourceCategories: nº de categorías (generador/minería/agricultura) con especialización elegida. */
export function calculateBuildingSlots(specializedUrbanSlots, specializedResourceCategories) {
  const urban = Math.max(0, Math.min(2, specializedUrbanSlots | 0));
  const specialized = Math.max(0, Math.min(3, specializedResourceCategories | 0));
  const raw = BUILDING_SLOT_RULES.base + (urban + specialized) * BUILDING_SLOT_RULES.perExtraGroup;
  return Math.min(BUILDING_SLOT_RULES.max, raw);
}

/** A building of the game files (js/game-building-data.js) with its id and the i18n key of its name. */
const gameBuilding = (id) => ({ id, i18nKey: `gn:buildings/${GAME_BUILDINGS[id].game}`, ...GAME_BUILDINGS[id] });

/**
 * Capital buildings per empire or body, by tier. There is always one, in the first slot of the primary district: it can only be
 * upgraded or downgraded. `tier` (I–V) is what the capital requirements of other buildings read. Capitals no player has (fallen
 * empires, pre-FTL, events) are in the catalogue instead. A hive colony starts with the Hive Core (its Colony Shelter turns into it).
 */
const CAPITAL_LINES = {
  standard: ["colony_shelter", "planetary_administration", "planetary_capital", "system_capital_complex", "imperial_palace"],
  hive: ["hive_core", "hive_nexus", "hive_imperial_complex"],
  machine: ["deployment_post", "administrative_array", "planetary_processor", "primary_nexus", "machine_imperial_center"],
  wilderness: ["colony_shelter_wilderness", "capital_wilderness", "major_capital_wilderness", "system_capital_wilderness", "imperial_capital_wilderness"],
  habitat: ["habitat_administration", "habitat_central_control", "habitat_system_control"],
  synapticLathe: ["processing_unit", "processing_unit_parallelized", "processing_unit_vectorial"],
  resort: ["building_resort_capital", "building_resort_major_capital"],
  thrall: ["building_slave_capital", "building_slave_major_capital"]
};
const capitalBuilding = (id) => {
  const building = gameBuilding(id);
  // The set already decides who has it: only what the simulator does not model is listed.
  const requires = building.requires.filter((rule) => rule.type === "unmodelled" && rule.i18nKey !== "obtainedOther");
  // The Imperial Palace and its variants only stand on the capital of the empire.
  return { ...building, requires, tier: building.capital, empireCapital: building.requires.some((rule) => rule.type === "empireCapital") };
};
export const CAPITAL_SETS = Object.fromEntries(Object.entries(CAPITAL_LINES).map(([set, ids]) => [set, ids.map(capitalBuilding)]));

/** Conjunto de capitales que corresponde a la autoridad elegida (Mente Colmena, Inteligencia de Máquina o el estándar para el resto). */
export function capitalSetForAuthority(authorityId, originId = null) {
  if (authorityId === "hiveMind" && originId === "wilderness") return CAPITAL_SETS.wilderness;
  if (authorityId === "hiveMind") return CAPITAL_SETS.hive;
  if (authorityId === "machineIntelligence") return CAPITAL_SETS.machine;
  return CAPITAL_SETS.standard;
}

/**
 * Distritos. Cada categoría de recurso básico (generador/minería/
 * agricultura) da un empleo base por copia del distrito (real, confirmado
 * en la wiki: página Districts), y puede especializarse UNA vez por
 * categoría (no por copia) en la opción más sencilla y mejor documentada de
 * la wiki (página "District specialization"): añade 3 ranuras de edificio y
 * un empleo extra por copia de distrito. El distrito urbano siempre da 3
 * ranuras por copia y no se modela con empleos propios en esta versión
 * (simplificación: se ignoran sus propias especializaciones, como Mixed
 * Industry, que darían empleos de fábrica/fundición en vez de ranuras).
 */
/**
 * P10.10: Anglers-family civics (Anglers, Marine Machines, Trawling Operations, Maritime Robotics; own keys since
 * T5909) on a wet-climate world (Ocean, Continental, Tropical). Wiki 4.5.2 "District
 * specialization", Agriculture specializations: Agricultural Focus and Agrarian Villages are NOT available there
 * (Aquaculture and Coastal Hamlets replace them); Coastal Hamlets and Aquaculture need it. Anglers civic page: there
 * every Farmer becomes an Angler and every Artisan a Pearl Diver (Jobs page job swaps, js/job-swap-data.js).
 */
export const ANGLERS_WET_CLIMATE = [{ type: "civic", keys: ["civicAnglers", "civicCorporateAnglers", "civicMachineAnglers", "civicCorporateMachineAnglers"] }, { type: "celestial", ids: ["ocean", "continental", "tropical"] }];
const ANGLERS_WET_CLIMATE_BLOCK = { type: "notAll", rules: ANGLERS_WET_CLIMATE };
/** P10.6: origin rules (js/building-requirements.js); the game writes them as is_wilderness_empire = yes / no. */
export const WILDERNESS_ORIGIN = { type: "origin", ids: ["wilderness"], i18nKey: "reqWildernessOrigin" };
export const NOT_WILDERNESS_ORIGIN = { type: "notOrigin", ids: ["wilderness"], i18nKey: "reqNotWildernessOrigin" };

export const DISTRICTS = {
  /**
   * Distrito urbano: construir copias NO da ranuras de edificio ni empleos
   * por sí solo. Tiene 2 especializaciones independientes
   * (specializationSlots); cada una que se elija desbloquea 3 ranuras de
   * edificio (slotsPerSpecialization) y aporta sus empleos multiplicados
   * por el número de copias de distrito urbano construidas.
   * specializationOptions: las 5 especializaciones de distrito urbano
   * confirmadas en la wiki (página "District specialization") que no
   * requieren un origen o mundo especial (Mixed/Heavy/Civilian Industry,
   * Military Defenses, Commercial Nexus); se ha omitido la penalización de
   * -200 vivienda por copia que indica la wiki, igual que ya se simplifica
   * en las especializaciones de recursos de abajo. permittedSets: los
   * "building sets" (página "Buildings" de la wiki, sección "Building
   * sets", y confirmados building a building en las páginas "Industry
   * buildings" y "Buildings") que esa especialización permite construir en
   * sus 3 ranuras — ver BUILDINGS más abajo, campo "sets" de cada edificio.
   */
  urban: {
    i18nKey: "districtUrban",
    img: "districs/district_city.png",
    jobs: {},
    // Vivienda (×100) y mantenimiento por copia del distrito primario (P7.1, página
    // "Districts" 4.5). Ciudad (individualista) +1000, Núcleo central (máquina) +1000 y
    // Clúster de la colmena +1200 (+600 más en un mundo colmena). Mantenimiento −2 energía.
    // Cada especialización elegida resta 200 de vivienda por copia (campo `housing` de
    // cada opción). Con Idilio Agrario, −200 por copia.
    // P7.10: bonos de vivienda por tecnología (todas investigadas, GDD §2), valores por copia de la
    // página "Districts" 4.5.2: Weather Control Systems +100 (ciudad, núcleo y clúster);
    // Anti-Gravity Engineering +200 ciudad, +100 núcleo central y clúster de la colmena; no con
    // Idilio Agrario (el principio impide investigarla). Public Works Division es una tradición y
    // no se aplica; Optimized Nexus y Extended Hives no figuran en las páginas de tecnología
    // (parecen sus variantes gestalt): tampoco se aplican hasta P14.
    housing: 1000,
    housingByAuthority: { hiveMind: 1200, machineIntelligence: 1100 },
    hiveWorldHousing: 600,
    agrarianIdyllHousing: -200,
    technologyHousing: [
      { id: "weatherControlSystems", i18nKey: "techWeatherControlSystems", housing: 100 },
      { id: "antiGravityEngineering", i18nKey: "techAntiGravityEngineering", housing: 200, housingByAuthority: { hiveMind: 100, machineIntelligence: 100 }, excludedCivics: ["civicAgrarianIdyll"] }
    ],
    upkeep: { energy: -2 },
    specializationSlots: 2,
    slotsPerSpecialization: 3,
    specializationOptions: [
      {
        id: "mixedIndustry",
        i18nKey: "specializationMixedIndustry",
        img: "districts_specialization/District_specialization_industrial.png",
        housing: -200,
        jobs: { metallurgist: 50, artisan: 50 }
      },
      {
        id: "heavyIndustry",
        i18nKey: "specializationHeavyIndustry",
        img: "districts_specialization/District_specialization_foundry.png",
        housing: -200,
        jobs: { metallurgist: 100 }
      },
      {
        id: "civilianIndustry",
        i18nKey: "specializationCivilianIndustry",
        img: "districts_specialization/District_specialization_factory.png",
        housing: -200,
        jobs: { artisan: 100 }
      },
      {
        id: "militaryDefenses",
        i18nKey: "specializationMilitaryDefenses",
        img: "districts_specialization/District_specialization_fortress.png",
        housing: -200,
        jobs: { soldier: 100 }
      },
      {
        id: "commercialNexus",
        i18nKey: "specializationCommercialNexus",
        img: "districts_specialization/District_specialization_trade.png",
        housing: -200,
        jobs: { trader: 100 },
        // T2528: the game's zone_trade also includes the "urban" set (Waste Reprocessing Center); its "origin" set is not added yet.
      },
      // P10.2: research specializations (wiki 4.5.2 "District specialization"). The HTML marks the requirement with a
      // red cross: NOT available in a Habitat primary district (the markdown copy loses the cross). Research labs are
      // tagged "origin" in BUILDINGS, so these slots permit "research" and "origin" (wiki: Research; Origin).
      {
        id: "researchEnclave",
        i18nKey: "specializationResearchEnclave",
        img: "districts_specialization/District_specialization_research.png",
        housing: -200,
        requires: [{ type: "notCelestial", ids: ["habitat"] }],
        jobs: { physicist: 30, biologist: 30, engineer: 30 }
      },
      {
        id: "engineeringResearch",
        i18nKey: "specializationEngineeringResearch",
        img: "districts_specialization/District_specialization_engineering.png",
        housing: -200,
        requires: [{ type: "notCelestial", ids: ["habitat"] }],
        jobs: { engineer: 100 }
      },
      {
        id: "physicsResearch",
        i18nKey: "specializationPhysicsResearch",
        img: "districts_specialization/District_specialization_physics.png",
        housing: -200,
        requires: [{ type: "notCelestial", ids: ["habitat"] }],
        jobs: { physicist: 100 }
      },
      {
        id: "societyResearch",
        i18nKey: "specializationSocietyResearch",
        img: "districts_specialization/District_specialization_society.png",
        housing: -200,
        requires: [{ type: "notCelestial", ids: ["habitat"] }],
        jobs: { biologist: 100 }
      },
      // P10.9: Administrative Hub, Spiritual Enclave (urban, primary and secondary urban districts) and the primary-only
      // Archives and Urban Expansion (wiki 4.5.2 "District specialization"). administratorJobs: Bureaucrats, or the
      // Administrator job of the authority (Hive Mind Synapse Drones, Machine Intelligence Coordinators; Jobs page).
      // primaryOnly: not offered in secondary urban districts. excludedSets: building sets the slots do NOT permit (Urban
      // Expansion permits every set but Generator / Mining / Farming; Knights, Betharian and Automation are not modelled).
      {
        id: "administrativeHub",
        i18nKey: "specializationAdministrativeHub",
        img: "districts_specialization/District_specialization_unity.png",
        housing: -200,
        requires: [{ type: "notEthic", ids: ["spiritualist"] }, { type: "notCivic", keys: ["civicMachineServitor"] }],
        administratorJobs: 100
      },
      {
        id: "spiritualEnclave",
        i18nKey: "specializationSpiritualEnclave",
        img: "districts_specialization/District_specialization_priest.png",
        housing: -200,
        requires: [{ type: "ethic", ids: ["spiritualist"] }],
        jobs: { priest: 100 }
      },
      {
        id: "urbanExpansion",
        i18nKey: "specializationUrbanExpansion",
        img: "districts_specialization/District_specialization_urban.png",
        housing: 200,
        primaryOnly: true
      },
      {
        // "+200 Bio-Trophies (if Rogue Servitor)" replaces the Bureaucrats: Bio-Trophies are not modelled (GDD §10), shown as a note.
        id: "archives",
        i18nKey: "specializationArchives",
        img: "districts_specialization/District_specialization_bureaucrat.png",
        housing: -200,
        primaryOnly: true,
        jobs: { biologist: 20, engineer: 20, physicist: 20 },
        administratorJobs: 40,
        administratorExcludedCivics: ["civicMachineServitor"],
        civicJobs: { civicMachineServitor: { bio_trophy: 200 } }
      },
      // T5117: Rogue Servitor (game zone_unity_bio_trophy): Bio-Trophies instead of Administrators.
      {
        id: "sanctuaryEnclave",
        i18nKey: "gn:zones/zone_unity_bio_trophy",
        img: "districts_specialization/District_specialization_unity.png",
        housing: -500,
        requires: [{ type: "civic", keys: ["civicMachineServitor"] }],
        jobs: { bio_trophy: 500 }
      },
      // P10.6: Central Spire (wiki 4.5.2 "District specialization"): Relic World only, first specialization slot only (it is
      // set there when the Collapsed Spire blocker is cleared; the blocker itself is P10.8, shown as an unmodelled
      // requirement until then). "+15% Physics / Society / Engineering research from jobs" is a planet effect, applied once
      // whatever the number of district copies (jobResourcePct, like the body type's). "Cannot be rebuilt if removed" is not enforced.
      {
        id: "centralSpire",
        i18nKey: "specializationCentralSpire",
        img: "districts_specialization/District_specialization_research.png",
        housing: -200,
        firstSlotOnly: true,
        primaryOnly: true,
        requires: [{ type: "celestial", ids: ["relic"] }, { type: "notBlocker", ids: ["collapsedSpire"] }, { type: "unmodelled", i18nKey: "reqCollapsedSpireCleared" }],
        jobs: { physicist: 60, biologist: 60, engineer: 60 },
        jobResourcePct: { physics: 15, society: 15, engineering: 15 }
      }
    ]
  },
  /**
   * Distritos de recursos básicos: a diferencia del distrito urbano, cada
   * uno tiene UNA sola ranura de especialización (no dos), pero ahora con
   * varias especializaciones distintas para elegir (specializationOptions),
   * igual que el urbano. slotsPerSpecialization: cuántas ranuras de
   * edificio desbloquea, sea cual sea la opción elegida. lockedTooltipKey:
   * texto del hueco bloqueado mientras no se ha elegido ninguna.
   *
   * P7.4: `requires` (mismas reglas que los edificios, ver js/building-requirements.js)
   * en las opciones cuyo requisito se puede modelar: Bahías de Cultivo Solar (solo
   * hábitat), Aldeas Agrarias (Idilio Agrario, sin Pescadores en clima húmedo) y Caseríos Costeros
   * (Idilio Agrario + Pescadores en clima húmedo; sustituyen a las Aldeas). NO se modelan los de
   * origen (Urbanización Subterránea: Subterráneo; Generación de Energía y Extracción de
   * Minerales: no Naturaleza salvaje) ni de característica planetaria (Minas Gravitónicas:
   * Montañas en el cielo, ver P10.8): siguen disponibles, con el requisito indicado
   * (`{ type: "unmodelled" }`, ver js/building-requirements.js).
   *
   * Especializaciones confirmadas en la wiki (página "District
   * specialization", tablas "Generator/Mining/Agriculture
   * specializations"). Se han omitido las que necesitan un empleo o
   * recurso que este simulador no modela todavía (Mote Harvester, Crystal
   * Miner, Gas Extractor, Grubsymbiont, Angler, Pearl Diver, Photosymbiont,
   * Pollinosymbiont) o que "convierten" el empleo base del distrito en otro
   * (mecánica de swap, p. ej. Volatile Motes Harvesting o Rare Crystal
   * Extraction), ya que no encajan en el modelo actual de empleos
   * puramente aditivos. También se omite el efecto extra de conversión de
   * recursos de Gravitonic Mines (-1 Mineral／+0.5 Física por cada 100
   * Mineros), igual que ya se simplifica la penalización de -200 vivienda
   * en otras especializaciones: solo se modela el reparto de empleos.
   */
  generator: {
    i18nKey: "districtGenerator",
    img: "districs/district_generator.png",
    jobs: { technician: 200 },
    // Vivienda (×100) y mantenimiento por copia (P7.1, página "Districts" 4.5); +100 con consciencia gestalt, +300 con Idilio Agrario.
    housing: 200,
    gestaltHousing: 100,
    agrarianIdyllHousing: 300,
    upkeep: { energy: -1 },
    lockedTooltipKey: "specializationRequiresEnergy",
    slotsPerSpecialization: 3,
    specializationOptions: [
      {
        id: "energyGeneration",
        i18nKey: "specializationEnergyGeneration",
        img: "districts_specialization/District_specialization_energy.png",
        requires: [NOT_WILDERNESS_ORIGIN],
        jobs: { technician: 100 }
      },
      // P10.8: strategic specializations (wiki 4.5.2 "District specialization"). They need a strategic deposit
      // (js/planetary-features-data.js STRATEGIC_DEPOSITS, rule "deposit": only bodies with deposit features) and swap
      // every job of the base job on the planet ("Swaps Technicians into Mote Harvesters", Jobs page "zone on planet").
      {
        id: "volatileMotesHarvesting",
        i18nKey: "specializationVolatileMotesHarvesting",
        img: "districts_specialization/District_specialization_volatile_motes.png",
        requires: [{ type: "deposit", specialization: "volatileMotesHarvesting" }],
        jobs: { mote_harvester: 100 },
        jobCategoryFlat: { technicians: { energy: -3, volatile_motes: 0.75 } }
      },
      {
        id: "solarFarmingBays",
        i18nKey: "specializationSolarFarmingBays",
        img: "districts_specialization/District_specialization_food.png",
        requires: [{ type: "celestial", ids: ["habitat"] }],
        jobs: { farmer: 100 }
      }
    ]
  },
  mining: {
    i18nKey: "districtMining",
    img: "districs/district_mining.png",
    jobs: { miner: 200 },
    // Vivienda (×100) y mantenimiento por copia (P7.1, página "Districts" 4.5); +100 con consciencia gestalt, +300 con Idilio Agrario.
    housing: 200,
    gestaltHousing: 100,
    agrarianIdyllHousing: 300,
    upkeep: { energy: -1 },
    lockedTooltipKey: "specializationRequiresMinerals",
    slotsPerSpecialization: 3,
    specializationOptions: [
      {
        id: "mineralExtraction",
        i18nKey: "specializationMineralExtraction",
        img: "districts_specialization/District_specialization_minerals.png",
        requires: [NOT_WILDERNESS_ORIGIN],
        jobs: { miner: 100 }
      },
      {
        id: "subterraneanUrbanization",
        i18nKey: "specializationSubterraneanUrbanization",
        img: "districts_specialization/District_specialization_minerals.png",
        requires: [{ type: "unmodelled", i18nKey: "reqSubterraneanOrigin" }],
        jobs: { miner: 50, trader: 50 }
      },
      {
        id: "gravitonicMines",
        i18nKey: "specializationGravitonicMines",
        img: "districts_specialization/District_specialization_minerals.png",
        requires: [{ type: "unmodelled", i18nKey: "reqMountainsInTheSky" }],
        jobs: { miner: 50, physicist: 50 }
      },
      {
        id: "rareCrystalExtraction",
        i18nKey: "specializationRareCrystalExtraction",
        img: "districts_specialization/District_specialization_rare_crystals.png",
        requires: [{ type: "deposit", specialization: "rareCrystalExtraction" }],
        jobs: { crystal_miner: 100 },
        jobCategoryFlat: { miners: { minerals: -2, rare_crystals: 0.75 } }
      },
      {
        // "Per 100 Miners: −2 Minerals, +6 Energy" (Effects column): per staffed job of the Miners category, once for the planet.
        id: "betharianProcessing",
        i18nKey: "specializationBetharianProcessing",
        img: "districts_specialization/District_specialization_betharian.png",
        requires: [{ type: "deposit", specialization: "betharianProcessing" }],
        jobs: { miner: 100 },
        jobCategoryFlat: { miners: { minerals: -2, energy: 6 } }
      }
    ]
  },
  agriculture: {
    i18nKey: "districtAgriculture",
    img: "districs/district_farming.png",
    jobs: { farmer: 200 },
    // Vivienda (×100) y mantenimiento por copia (P7.1, página "Districts" 4.5); +100 con consciencia gestalt, +300 con Idilio Agrario.
    housing: 200,
    gestaltHousing: 100,
    agrarianIdyllHousing: 300,
    // P7.10: Agrarian Utopias (tecnología solo con Idilio Agrario) +200 por copia según "Districts" 4.5.2
    // (la página "Society research" dice +100: discrepancia a revisar en P14).
    technologyHousing: [
      { id: "agrarianUtopias", i18nKey: "techAgrarianUtopias", housing: 200, requiredCivics: ["civicAgrarianIdyll"] }
    ],
    upkeep: { energy: -1 },
    lockedTooltipKey: "specializationRequiresFood",
    slotsPerSpecialization: 3,
    specializationOptions: [
      {
        id: "agriculturalFocus",
        i18nKey: "specializationAgriculturalFocus",
        img: "districts_specialization/District_specialization_food.png",
        requires: [NOT_WILDERNESS_ORIGIN, ANGLERS_WET_CLIMATE_BLOCK],
        jobs: { farmer: 100 }
      },
      {
        // P10.10: replaces Agricultural Focus with Anglers on a wet-climate world.
        // T5612: a nomadic Anglers empire can take it on any body too (zone_anglers: is_wet = yes or owner is_nomadic = yes).
        id: "aquaculture",
        i18nKey: "specializationAquaculture",
        img: "districts_specialization/District_specialization_angler.png",
        requires: [ANGLERS_WET_CLIMATE[0], { type: "anyOf", rules: [ANGLERS_WET_CLIMATE[1], { type: "nomadic" }] }],
        jobs: { angler: 50, pearl_diver: 50 }
      },
      {
        id: "agrarianVillages",
        i18nKey: "specializationAgrarianVillages",
        img: "districts_specialization/District_specialization_food.png",
        requires: [{ type: "civic", keys: ["civicAgrarianIdyll"] }, ANGLERS_WET_CLIMATE_BLOCK],
        jobs: { farmer: 75, trader: 75 }
      },
      {
        id: "coastalHamlets",
        i18nKey: "specializationCoastalHamlets",
        img: "districts_specialization/District_specialization_food.png",
        requires: [{ type: "civic", keys: ["civicAgrarianIdyll"] }, ...ANGLERS_WET_CLIMATE],
        jobs: { farmer: 50, artisan: 50, trader: 50 }
      },
      {
        id: "exoticGasCapture",
        i18nKey: "specializationExoticGasCapture",
        img: "districts_specialization/District_specialization_exotic_gases.png",
        requires: [{ type: "deposit", specialization: "exoticGasCapture" }],
        jobs: { gas_extractor: 100 },
        jobCategoryFlat: { farmers: { food: -3, exotic_gases: 0.75 } }
      }
    ]
  }
};

export const RESOURCE_DISTRICT_ORDER = ["generator", "mining", "agriculture"];

/**
 * P10.6: Wilderness districts and specializations (game files 4.5.4: common/districts/05_wilderness_districts.txt,
 * common/zones/03_wilderness_zones.txt). They replace the regular districts on bodies that use the standard district
 * set (regular planets, Gaia, Tomb and Relic Worlds); other bodies keep their own districts. Housing and jobs ×100 per
 * copy; costs (minerals, biomass) are shown in the district tooltip. Specialization jobs are the gestalt ones (hive
 * ids of the simulator: Fabricator = Metallurgist, calculators = researchers, Coordinator = the Administrator job of
 * the authority, Logistics Drone = Trader, Warrior Drone = Soldier); no Wilderness specialization changes housing.
 * permittedSets follow the regular specialization with the same building set (game included / excluded sets).
 * The resource districts also offer the regular strategic specializations (deposit rule), whose zones do not exclude
 * Wilderness.
 */
const wildernessZone = (id, i18nKey, icon, extra) => ({ id, i18nKey, img: `districts_specialization/District_specialization_wilderness_${icon}.png`, housing: 0, ...extra });
const strategicOptions = (cat) => DISTRICTS[cat].specializationOptions.filter((option) => (option.requires || []).some((rule) => rule.type === "deposit"));
export const WILDERNESS_DISTRICTS = {
  urban: {
    i18nKey: "districtCommunalBiome",
    img: "districs/district_craglands.png",
    jobs: {},
    housing: 100,
    upkeep: { energy: -2 },
    cost: { minerals: 500, biomass: 50 },
    specializationSlots: 2,
    slotsPerSpecialization: 3,
    specializationOptions: [
      wildernessZone("heartgrove", "specializationHeartgrove", "urban", {}),
      wildernessZone("moltgut", "specializationMoltgut", "foundry", { jobs: { metallurgist: 100 } }),
      wildernessZone("thinkstem", "specializationThinkstem", "research", { jobs: { physicist: 30, biologist: 30, engineer: 30 } }),
      wildernessZone("singingCliffs", "specializationSingingCliffs", "unity", { administratorJobs: 100 }),
      wildernessZone("harmonicCore", "specializationHarmonicCore", "spawning", { jobs: { physicist: 20, biologist: 20, engineer: 20 }, administratorJobs: 40 }),
      wildernessZone("threadway", "specializationThreadway", "trade", { jobs: { trader: 100 } }),
      wildernessZone("commandBulb", "specializationCommandBulb", "fortress", { jobs: { soldier: 100 } })
    ]
  },
  generator: {
    i18nKey: "districtPhotosynthesisField",
    img: "districs/district_photosynthesis_fields.png",
    jobs: { technician: 200 },
    housing: 100,
    upkeep: { energy: -1 },
    cost: { minerals: 300, biomass: 50 },
    lockedTooltipKey: DISTRICTS.generator.lockedTooltipKey,
    slotsPerSpecialization: 3,
    specializationOptions: [wildernessZone("solarMycolungs", "specializationSolarMycolungs", "energy", { jobs: { technician: 100 } }), ...strategicOptions("generator")]
  },
  mining: {
    i18nKey: "districtHollowMountain",
    img: "districs/district_hollow_mountains.png",
    jobs: { miner: 200 },
    housing: 100,
    upkeep: { food: -1 },
    cost: { minerals: 300, biomass: 50 },
    lockedTooltipKey: DISTRICTS.mining.lockedTooltipKey,
    slotsPerSpecialization: 3,
    specializationOptions: [wildernessZone("orespine", "specializationOrespine", "minerals", { jobs: { miner: 100 } }), ...strategicOptions("mining")]
  },
  agriculture: {
    i18nKey: "districtOrchardForest",
    img: "districs/district_orchard_forests.png",
    jobs: { farmer: 200 },
    housing: 100,
    upkeep: { energy: -1 },
    cost: { minerals: 300, biomass: 50 },
    lockedTooltipKey: DISTRICTS.agriculture.lockedTooltipKey,
    slotsPerSpecialization: 3,
    specializationOptions: [wildernessZone("bloomloom", "specializationBloomloom", "food", { jobs: { farmer: 100 } }), ...strategicOptions("agriculture")]
  }
};

/** Diccionario de recursos: id -> { i18nKey, img (dentro de resources/) }. */
export const RESOURCES = {
  energy: { i18nKey: "resourceEnergy", img: "resources/Energy.png" },
  minerals: { i18nKey: "resourceMinerals", img: "resources/Minerals.png" },
  food: { i18nKey: "resourceFood", img: "resources/Food.png" },
  alloys: { i18nKey: "resourceAlloys", img: "resources/Alloys.png" },
  consumer_goods: { i18nKey: "resourceConsumerGoods", img: "resources/Consumer_goods.png" },
  unity: { i18nKey: "resourceUnity", img: "resources/Unity.png" },

  physics: { i18nKey: "resourcePhysics", img: "resources/Physics_research.png" },
  society: { i18nKey: "resourceSociety", img: "resources/Society_research.png" },
  engineering: { i18nKey: "resourceEngineering", img: "resources/Engineering_research.png" },
  amenities: { i18nKey: "resourceAmenities", img: "resources/Amenities.png" },
  trade: { i18nKey: "resourceTrade", img: "resources/Trade.png" },
  influence: { i18nKey: "resourceInfluence", img: "resources/Influence.png" },

  // Recursos estratégicos (solo aparecen como mantenimiento de algunos edificios).
  volatile_motes: { i18nKey: "resourceVolatileMotes", img: "resources/Volatile_motes.png" },
  rare_crystals: { i18nKey: "resourceRareCrystals", img: "resources/Rare_crystals.png" },
  exotic_gases: { i18nKey: "resourceExoticGases", img: "resources/Exotic_gases.png" },
  minor_artifacts: { i18nKey: "resourceMinorArtifacts", img: "resources/Minor_artifacts.png" },
  astral_threads: { i18nKey: "resourceAstralThreads", img: "resources/Astral_threads.png" },
  // P10.5: Neural Chips and Synaptic Lathe districts. Icon exported from the game (advanced_logic_large.dds, T2525).
  advanced_logic: { i18nKey: "resourceAdvancedLogic", img: "resources/Advanced_logic.png" },
  // P10.8: produced by selectable blockers (Nanite Harvest Basin, Shroudstone, Ruined Sanctum of the Dreamer).
  nanites: { i18nKey: "resourceNanites", img: "resources/Nanites.png" },
  zro: { i18nKey: "resourceZro", img: "resources/Zro.png" },
  dark_matter: { i18nKey: "resourceDarkMatter", img: "resources/Dark_matter.png" },
  living_metal: { i18nKey: "resourceLivingMetal", img: "resources/Living_metal.png" },
  // P10.6: Wilderness origin; only a cost (districts, capitals, buildings). T1011: no job or building produces it: the
  // game sets the empire stock to its Wilderness pops every month (on_biomass_monthly), shown in the conditions panel.
  biomass: { i18nKey: "resourceBiomass", img: "resources/Biomass.png" }
};

/**
 * Estratos de empleo, de mayor a menor rango (página "Jobs" de la wiki, v4.3):
 * gobernante (stratum "Elite" de la wiki: Político), especialista, obrero y
 * "especial", para los empleos que no pertenecen a ninguno de los tres
 * (civiles, subversivos como criminales, esclavos...). El panel de empleos
 * los agrupa en este orden.
 */
export const JOB_STRATA = ["ruler", "specialist", "worker", "special"];
export const STRATUM_I18N_KEYS = {
  ruler: "stratumRuler",
  specialist: "stratumSpecialist",
  worker: "stratumWorker",
  special: "stratumSpecial"
};

/**
 * Jobs: id -> { i18nKey, img, stratum, swapOf }. These have an interface name key of their own; every job of the game files
 * joins the table when the page loads, with its icon and stratum (registerSwapJobs(), js/job-swaps.js).
 */
export const JOBS = {
  technician: { i18nKey: "jobTechnician", img: "jobs/job_technician.png", stratum: "worker" },
  miner: { i18nKey: "jobMiner", img: "jobs/job_miner.png", stratum: "worker" },
  farmer: { i18nKey: "jobFarmer", img: "jobs/job_farmer.png", stratum: "worker" },
  metallurgist: { i18nKey: "jobMetallurgist", img: "jobs/job_foundry.png", stratum: "specialist" },
  artisan: { i18nKey: "jobArtisan", img: "jobs/job_artisan.png", stratum: "specialist" },
  enforcer: { i18nKey: "jobEnforcer", img: "jobs/job_enforcer.png", stratum: "specialist" },
  educator: { i18nKey: "jobEducator", img: "jobs/job_educator.png", stratum: "specialist" },
  soldier: { i18nKey: "jobSoldier", img: "jobs/job_soldier.png", stratum: "specialist" },
  trader: { i18nKey: "jobTrader", img: "jobs/job_trader.png", stratum: "specialist" },
  entertainer: { i18nKey: "jobEntertainer", img: "jobs/job_entertainer.png", stratum: "specialist" },
  physicist: { i18nKey: "jobPhysicist", img: "jobs/job_physicist.png", stratum: "specialist" },
  engineer: { i18nKey: "jobEngineer", img: "jobs/job_engineer.png", stratum: "specialist" },
  biologist: { i18nKey: "jobBiologist", img: "jobs/job_biologist.png", stratum: "specialist" },
  priest: { i18nKey: "jobPriest", img: "jobs/job_priest.png", stratum: "specialist" },
  bureaucrat: { i18nKey: "jobBureaucrat", img: "jobs/job_bureaucrat.png", stratum: "specialist" },
  politician: { i18nKey: "jobPolitician", img: "jobs/job_politician.png", stratum: "ruler" },
  // P10.2: Clerk (worker, individualist), created by Residential Arcologies and City Segments.
  clerk: { i18nKey: "jobClerk", img: "jobs/job_clerk.png", stratum: "worker" },
  // P10.6: Volcanic Worlds (wiki 4.5.2 "Jobs"). Thermoforger = Miner job swap (worker), Thermotechnic Mentor (specialist).
  thermoforger: { i18nKey: "jobThermoforger", img: "jobs/job_miner.png", stratum: "worker" },
  // P10.8: strategic job swaps (wiki 4.5.2 "Jobs"; robotic founder variants not modelled).
  crystal_miner: { i18nKey: "jobCrystalMiner", img: "jobs/job_crystal_miner.png", stratum: "worker" },
  mote_harvester: { i18nKey: "jobMoteHarvester", img: "jobs/job_mote_harvester.png", stratum: "worker" },
  gas_extractor: { i18nKey: "jobGasExtractor", img: "jobs/job_gas_extractor.png", stratum: "worker" },
  angler: { i18nKey: "jobAngler", img: "jobs/job_angler.png", stratum: "worker" },
  pearl_diver: { i18nKey: "jobPearlDiver", img: "jobs/job_pearl_diver.png", stratum: "specialist" },
  thermotechnic_mentor: { i18nKey: "jobThermotechnicMentor", img: "jobs/job_polytechnic_mentor.png", stratum: "specialist" },
  // Especialistas ligados a edificios de ética/principio
  death_priest: { i18nKey: "jobDeathPriest", img: "jobs/job_death_priest.png", stratum: "specialist" },
  mortal_initiate: { i18nKey: "jobMortalInitiate", img: "jobs/job_mortal_initiate.png", stratum: "specialist" },
  experiment_engineer: { i18nKey: "jobExperimentEngineer", img: "jobs/job_experiment_engineer.png", stratum: "specialist" },
  // Gestalt (drones). Los de "complex drone" equivalen al estrato de especialista.
  synapse_drone: { i18nKey: "jobSynapseDrone", img: "jobs/job_synapse_drone.png", stratum: "specialist" },
  coordinator: { i18nKey: "jobCoordinator", img: "jobs/job_coordinator.png", stratum: "specialist" },
  logistic_drone: { i18nKey: "jobLogisticDrone", img: "jobs/job_trader.png", stratum: "specialist" },
  hunter_seeker_drone: { i18nKey: "jobHunterSeekerDrone", img: "jobs/job_patrol_drone.png", stratum: "specialist" },
  replicator: { i18nKey: "jobReplicator", img: "jobs/job_replicator.png", stratum: "specialist" },
  // T1011: gestalt jobs created only by Wilderness buildings (game files 4.5.4, common/pop_jobs/04_gestalt_jobs.txt):
  // Cradle of Rebirth (Spawning Drone), Chemical Digester, Crystal Bed and Exotic Gas Filters. A Wilderness empire swaps
  // them for the Broodsymbiont, Motesymbiont, Crystalsymbiont and Gaseosymbiont (js/job-swap-data.js).
  spawning_drone: { i18nKey: "jobSpawningDrone", img: "jobs/job_spawning_drone.png", stratum: "specialist" },
  chemist_drone: { i18nKey: "jobChemDrone", img: "jobs/job_chemist_drone.png", stratum: "specialist" },
  translucer_drone: { i18nKey: "jobLensingDrone", img: "jobs/job_translucer_drone.png", stratum: "specialist" },
  gas_refiner_drone: { i18nKey: "jobRefineryDrone", img: "jobs/job_gas_refiner_drone.png", stratum: "specialist" },
  // Especiales
  colonist: { i18nKey: "jobColonist", img: "jobs/job_colonist.png", stratum: "special" },
  civilian: { i18nKey: "jobCivilian", img: "jobs/job_civilian.png", stratum: "special" },
  criminal: { i18nKey: "jobCriminal", img: "jobs/job_criminal.png", stratum: "special" },
  test_subject: { i18nKey: "jobTestSubject", img: "jobs/job_test_subject.png", stratum: "special" },
  servant: { i18nKey: "jobServant", img: "jobs/job_servant.png", stratum: "special" },
  // P19.3: jobs created by branch office buildings of another empire (wiki 4.5.2 "Jobs").
  prosperity_preacher: { i18nKey: "jobProsperityPreacher", img: "jobs/job_numistic_priest.png", stratum: "specialist" },
  medical_worker: { i18nKey: "jobMedicalWorker", img: "jobs/job_healthcare.png", stratum: "specialist" },
  augmentor: { i18nKey: "jobAugmentor", img: "jobs/job_augmentor.png", stratum: "specialist" },
  roboticist: { i18nKey: "jobRoboticist", img: "jobs/job_roboticist.png", stratum: "specialist" },
  empathic_marketer: { i18nKey: "jobEmpathicMarketer", img: "jobs/job_telepath.png", stratum: "specialist" },
  merchant: { i18nKey: "jobMerchant", img: "jobs/job_merchant.png", stratum: "ruler" },
  orderly: { i18nKey: "jobOrderly", img: "jobs/job_slave_orderly.png", stratum: "worker" }
};

/** P16.12: civilians (pops with no job, manual count): the game job that gives their output, per kind of empire. */
export const CIVILIAN_OUTPUTS = {
  individualist: { i18nKey: "jobCivilian", job: "civilian" },
  gestalt: { i18nKey: "jobMaintenanceDrone", job: "maintenance_drone" },
  // T1011: a Wilderness empire has Pliable Biomass instead of Maintenance Drones: no output.
  wilderness: { i18nKey: "jobPliableBiomass", job: "wilderness_maintenance_drone" }
};

/** T1011: key of CIVILIAN_OUTPUTS for the empire. */
export function civilianOutputKind(gestalt, originId) {
  if (originId === "wilderness") return "wilderness";
  return gestalt ? "gestalt" : "individualist";
}

/**
 * Tipos de especie (solo cambian el mantenimiento de algunos empleos y de los pops) y el recurso que consume cada
 * una: orgánica comida, litoide minerales, infernal aleaciones, máquina
 * energía. Una Inteligencia de Máquina solo puede ser especie máquina y una
 * Mente Colmena no puede serlo (ver allowedSpeciesTypes).
 */
export const SPECIES_TYPES = [
  { id: "organic", i18nKey: "speciesOrganic", upkeepResource: "food" },
  { id: "lithoid", i18nKey: "speciesLithoid", upkeepResource: "minerals" },
  { id: "infernal", i18nKey: "speciesInfernal", upkeepResource: "alloys" },
  { id: "machine", i18nKey: "speciesMachine", upkeepResource: "energy" }
];

/** Tipos de especie elegibles según la autoridad. */
export function allowedSpeciesTypes(authorityId) {
  if (authorityId === "machineIntelligence") return ["machine"];
  if (authorityId === "hiveMind") return ["organic", "lithoid", "infernal"];
  return SPECIES_TYPES.map((type) => type.id);
}

/** Estadística de jobStats -> { i18nKey, icono (carpeta "modifiers/" de la API de assets; nombres verificados contra StellarisAssetsTree.txt) }. */
export const STAT_EFFECTS = {
  stability: { i18nKey: "statStability", img: "modifiers/mod_planet_stability_add.png" },
  crime: { i18nKey: "statCrime", img: "modifiers/mod_planet_crime_add.png" },
  defenseArmies: { i18nKey: "statDefenseArmies", img: "modifiers/mod_planet_defense_armies_add.png" },
  navalCapacity: { i18nKey: "statNavalCapacity", img: "modifiers/mod_navy_size_add.png" },
  happiness: { i18nKey: "conditionsHappiness", img: "modifiers/mod_pop_happiness.png" },
  automation: { i18nKey: "gn:modifiers/bonus_automated_workforce_mult", img: "modifiers/mod_planet_district_automated_workforce.png" }
};

/** Every building of the game but the capitals above, in the order of the game files. */
const CAPITAL_IDS = new Set(Object.values(CAPITAL_LINES).flat());
export const BUILDINGS = Object.keys(GAME_BUILDINGS).filter((id) => !CAPITAL_IDS.has(id)).map(gameBuilding);

// Building sets that the slots of each district specialization permit.
[DISTRICTS, WILDERNESS_DISTRICTS].forEach((group) => Object.values(group).forEach((district) => (district.specializationOptions || []).forEach((option) => {
  Object.assign(option, ZONE_SETS[option.id]);
})));

/** Catalogue categories; the last five are buildings no player simply builds (how they are obtained is shown). */
export const CATEGORY_ORDER = ["resource", "industryOutput", "research", "trade", "unity", "amenity", "assembly", "civic", "military", "lathe", "event", "holding", "fallen", "preFtl"];

export const CATEGORY_I18N_KEYS = {
  resource: "planetSimCategoryResource",
  industryOutput: "planetSimCategoryIndustryOutput",
  research: "planetSimCategoryResearch",
  trade: "planetSimCategoryTrade",
  unity: "planetSimCategoryUnity",
  amenity: "planetSimCategoryAmenity",
  assembly: "planetSimCategoryAssembly",
  civic: "planetSimCategoryCivic",
  military: "planetSimCategoryMilitary",
  lathe: "planetSimCategoryLathe",
  event: "planetSimCategoryEvent",
  holding: "planetSimCategoryHolding",
  fallen: "planetSimCategoryFallen",
  preFtl: "planetSimCategoryPreFtl"
};
