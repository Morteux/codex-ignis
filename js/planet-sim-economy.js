/**
 * Planet simulator: economy engine. computeTotals() turns the state into jobs, resources
 * produced/consumed/net with their breakdown, housing, amenities and conditions;
 * syncJobAssignments() keeps the staffing within the job capacities.
 */

import { JOBS, CIVILIAN_OUTPUTS, civilianOutputKind, divideEffect, SPECIES_TYPES, allowedSpeciesTypes, RESOURCE_DISTRICT_ORDER, DISTRICTS } from "./planet-data.js";
import { resolveJobSwaps, swapMap, baseJob, empireJob, jobChain, jobGives, jobTags } from "./job-swaps.js";
import { SPECIAL_DISTRICTS, SPECIAL_BODY_JOBS } from "./body-type-data.js";
import { getStackingRules, combineFraction, stackFactor } from "./stacking-rules.js";
import { getPlanetState } from "./planet-state.js";
import { getEdict } from "./edict-data.js";
import { civicEffects } from "./civic-effects-data.js";
import { getPolicyOption } from "./policy-data.js";
import { getLivingStandard, resolveLivingStandard, SPECIES_POP_UPKEEP } from "./living-standard-data.js";
import { ethicsSatisfy, GESTALT_CONSCIOUSNESS, ETHIC_EFFECTS, AUTHORITY_EFFECTS, authorityVariant, ORIGINS } from "./empire-data.js";
import { buildingGives } from "./building-effects.js";
import { ruleHolds } from "./building-requirements.js";
import { DISTRICT_CIVIC_JOBS, AUTOMATION_UPKEEP, NOMADIC_ZONE_JOBS } from "./game-building-data.js";
import { districtGameId } from "./planet-sim-build-time.js";
import { BRANCH_OFFICE_VALUE, ILLEGAL_BRANCH_RULES, branchBuildingVariant, branchBuildingJobs, branchJobTrade, isIllegalVariant } from "./branch-office-data.js";
import { getDesignation } from "./designation-data.js";
import { activeBuildingEntries, isEmpireCapital, currentCapital, primaryDistrictDef, specializationJobMultiplier, primaryOption, secondaryDistrictDef, secondaryOption, secondaryHousingPenaltyMultiplier, districtBaseJobs, specializationJobs, isLatheLayout, activeBranchBuildings, swapContext, activePlanetModifiers, featureJobBonuses, bodyRules, activeBlockers, branchHostBlock, habitatDistrictJobMultiplier, originMiningDistrictHousing } from "./planet-sim-rules.js";
import { districtState, branchOffice, jobAssignments, jobStats, jobInfo, manualJobs, manualConditions, jobCapacityMemo, sim } from "./planet-sim-state.js";

/**
 * Per-job amounts ({ job id or "@economic category": { resource: amount } }) kept by source. of(jobId) adds, for each source,
 * the amounts of the nearest job of its chain (js/job-swaps.js): a source that names both the Bureaucrat and the Coordinator
 * counts once; its category amounts always count.
 */
function jobCollector() {
  const bySource = new Map();
  return {
    add(source, jobId, resourceId, amount) {
      const key = `${source.kind}|${source.id}`;
      if (!bySource.has(key)) bySource.set(key, {});
      const jobs = bySource.get(key);
      jobs[jobId] = jobs[jobId] || {};
      jobs[jobId][resourceId] = (jobs[jobId][resourceId] || 0) + amount;
    },
    of(jobId) {
      const chain = jobChain(jobId);
      const total = {};
      bySource.forEach((jobs) => [chain.jobs.find((id) => jobs[id]), ...chain.categories].forEach((id) => {
        Object.entries(jobs[id] || {}).forEach(([resourceId, amount]) => { total[resourceId] = (total[resourceId] || 0) + amount; });
      }));
      return total;
    }
  };
}

/**
 * Recalcula, a partir del capital, los distritos y las ranuras activas,
 * todo lo que puede derivarse: empleos totales, producción/consumo de
 * recursos, vivienda, comodidades/servicios y efectos sin recurso.
 */
export function computeTotals() {
  const totals = computeWithCrime(0);
  // T5117: an efficiency that grows with the crime of the planet (Twisted Experimenters) needs the crime first.
  const scales = totals.conditions.crime.total > 0 && totals.conditions.crimeScaled;
  return scales ? computeWithCrime(totals.conditions.crime.total) : totals;
}

function computeWithCrime(knownCrime) {
  // jobCapacities y jobAssignments viven en la MISMA escala ×100 que los
  // datos de origen (planet-data.js): así el slider (que avanza de 10 en
  // 10) tiene margen real para moverse — la mayoría de capacidades reales
  // (2, 3 pops...) apenas dejarían mover un slider de paso 10. La única
  // división por EFFECT_SCALE ocurre una vez, al final, al convertir la
  // población asignada en la tasa de recursos por trabajo (JOB_OUTPUTS,
  // que sí está en unidades reales por trabajo, confirmadas contra la wiki).
  const jobCapacities = {}; // jobId -> capacidad máxima, en unidades ×100
  const resourceTotals = {};
  const producedTotals = {};
  const consumedTotals = {};
  let housing = 0;
  let amenities = 0;

  // Suma un importe con signo al total neto de un recurso, y además lo
  // reparte en "producido" (solo la parte positiva) o "consumido" (solo la
  // parte negativa), para los paneles de desglose.
  // P8.1: desglose por fuente de cada recurso (breakdown[recurso][fuente] = importe con signo).
  // `source` es una de BREAKDOWN_SOURCES; los empleos se anotan aparte (recordBreakdown) porque
  // sus tres partes (base, bonos de edificios, eficacia) comparten una sola llamada de totales.
  const breakdown = {};
  // P8.2: lista de modificadores activos { source: {kind, id}, category, job?, resource?, stratum?, stat?, value, count }.
  // Los iguales (mismo origen y mismo objetivo) se fusionan: suman el valor y cuentan copias.
  const modifierMap = new Map();
  const pushModifier = (source, category, target, value) => {
    if (!value) return;
    const key = [source.kind, source.id, category, target.job || "", target.resource || "", target.stratum || "", target.stat || ""].join("|");
    const found = modifierMap.get(key);
    if (found) { found.value += value; found.count += 1; }
    else modifierMap.set(key, { source, category, ...target, value, count: 1 });
  };
  const recordBreakdown = (resourceId, source, amount) => {
    if (!amount) return;
    breakdown[resourceId] = breakdown[resourceId] || {};
    breakdown[resourceId][source] = (breakdown[resourceId][source] || 0) + amount;
  };
  const addSignedResource = (resourceId, amount, source) => {
    if (!amount) return;
    if (source) recordBreakdown(resourceId, source, amount);
    resourceTotals[resourceId] = (resourceTotals[resourceId] || 0) + amount;
    if (amount > 0) {
      producedTotals[resourceId] = (producedTotals[resourceId] || 0) + amount;
    } else {
      consumedTotals[resourceId] = (consumedTotals[resourceId] || 0) + amount;
    }
  };

  // P21.2: jobs are added unswapped; the job swaps (js/job-swaps.js) are applied once every source is known (after the
  // branch office), since their conditions depend on buildings, specializations and branch office buildings.
  // T5102: a job that only exists as a swap (Educator, Priest...) is created as its base job.
  const addJobCapacity = (createdId, rawAmount) => {
    if (!rawAmount) return;
    const jobId = baseJob(createdId);
    jobCapacities[jobId] = (jobCapacities[jobId] || 0) + rawAmount;
  };

  // P10.5: active buildings first, for the upkeep multipliers of the Synaptic Lathe buildings (Expanded Reactor: −15 %
  // building upkeep, capital included, and −15 % district energy upkeep).
  // T5102: what they give depends on the planet (js/building-effects.js), with the same conditions as the jobs.
  const civicState = getPlanetState();
  const civicSpecies = allowedSpeciesTypes(civicState.authorityId);
  const activeEntries = activeBuildingEntries();
  const branchBuildings = activeBranchBuildings();
  const swapCtx = swapContext([currentCapital().id, ...activeEntries.map(([, building]) => building.id)],
    branchBuildings.map((building) => (branchBuildingVariant(building, branchOffice.illegal) || building).id));
  // Species type of the pops: the saved one, or the first one the authority allows.
  swapCtx.speciesType = civicSpecies.includes(civicState.speciesType) ? civicState.speciesType : civicSpecies[0];
  const capital = buildingGives(currentCapital(), swapCtx);
  const activeBuildings = activeEntries.map(([, building]) => buildingGives(building, swapCtx));
  const upkeepStacking = getStackingRules(getPlanetState().rulesetId).upkeepMult;
  const upkeepMultValues = { buildings: [], districtEnergy: [] };
  [capital, ...activeBuildings].forEach((building) => Object.entries(building.upkeepMult || {}).forEach(([target, fraction]) => {
    upkeepMultValues[target].push(fraction);
    pushModifier({ kind: "building", id: building.id }, "upkeepMult", { stat: target === "buildings" ? "buildingUpkeep" : "districtEnergyUpkeep" }, fraction);
  }));
  // Civics: species type (the default one when the saved one does not fit the authority) decides some effects.
  // T5604: the planet effects of the origin's own modifier join them (Subterranean: +10 % structure upkeep).
  const activeCivicEffects = [
    ...civicEffects(civicState.civicIds, civicSpecies.includes(civicState.speciesType) ? civicState.speciesType : civicSpecies[0], civicState.originId),
    ...(ORIGINS.find((origin) => origin.id === civicState.originId)?.effects || []).map((effect) => ({ ...effect, originId: civicState.originId }))
  ];
  const civicEffectsOf = (type) => activeCivicEffects.filter((effect) => effect.type === type);
  const civicSource = (effect) => (effect.originId ? { kind: "origin", id: effect.originId } : { kind: "civic", id: effect.civicKey });
  civicEffectsOf("structureUpkeep").forEach((effect) => {
    upkeepMultValues.buildings.push(effect.value);
    upkeepMultValues.districtEnergy.push(effect.value);
    pushModifier(civicSource(effect), "upkeepMult", { stat: "buildingUpkeep" }, effect.value);
    pushModifier(civicSource(effect), "upkeepMult", { stat: "districtEnergyUpkeep" }, effect.value);
  });
  // T5609: building upkeep only (Planetary Purgers −90 %).
  civicEffectsOf("buildingUpkeep").forEach((effect) => {
    upkeepMultValues.buildings.push(effect.value);
    pushModifier(civicSource(effect), "upkeepMult", { stat: "buildingUpkeep" }, effect.value);
  });
  const buildingUpkeepFactor = stackFactor(upkeepStacking, upkeepMultValues.buildings);
  const districtEnergyUpkeepFactor = stackFactor(upkeepStacking, upkeepMultValues.districtEnergy);
  const districtUpkeep = (resourceId, amount) => (resourceId === "energy" && amount < 0 ? amount * districtEnergyUpkeepFactor : amount);

  // Edificio capital (fijo, siempre presente).
  Object.entries(capital.upkeep || {}).forEach(([resourceId, amount]) => addSignedResource(resourceId, amount * buildingUpkeepFactor, "capital"));
  housing += divideEffect(capital.housing || 0);
  amenities += divideEffect(capital.amenities || 0);
  // P7.10: desglose de vivienda para el tooltip de la cabecera (capital, distritos, tecnologías, edificios, designación).
  const housingSources = [];
  if (capital.housing) housingSources.push({ kind: "capital", amount: divideEffect(capital.housing) });
  // Desglose de servicios para el tooltip de la cabecera (ver renderStats).
  const amenitySources = [];
  if (capital.amenities) amenitySources.push({ kind: "capital", amount: divideEffect(capital.amenities) });
  const amenityBuildings = new Map(); // id de edificio -> { count, amount }

  // Vivienda y mantenimiento de los distritos (P7.1). Contexto del imperio: gestalt,
  // autoridad (el distrito primario cambia), Idilio Agrario y mundo colmena.
  const districtCtx = getPlanetState();
  const districtGestalt = ethicsSatisfy(districtCtx.ethicIds || [], GESTALT_CONSCIOUSNESS.id);
  const agrarianIdyll = (districtCtx.civicIds || []).includes("civicAgrarianIdyll");
  const urbanDef = primaryDistrictDef();
  // T5609: the origin's habitat district jobs (Void Dwellers ×1.5) multiply every job of the districts of a habitat.
  const habitatJobs = habitatDistrictJobMultiplier();
  const jobMultiplier = specializationJobMultiplier() * habitatJobs;
  // T5612: a nomadic empire gets more jobs from each zone copy (game zone rows with is_nomadic = yes), from the zone variant
  // of the body and not multiplied by it.
  const nomadicZoneVariant = { city: "arcology", ringworld: "ringWorld", machine: "nexus", nanite: "nexus", hive: "hive" }[getPlanetState().celestialTypeId] || "base";
  const addNomadicZoneJobs = (option, copies) => {
    if (!getPlanetState().nomadic) return;
    (NOMADIC_ZONE_JOBS[option.id]?.[nomadicZoneVariant] || []).filter((row) => ruleHolds(row.when, swapCtx))
      .forEach((row) => Object.entries(row.jobs).forEach(([jobId, raw]) => addJobCapacity(jobId, raw * copies)));
  };
  // T5117: jobs a district gives only with a civic (Tankbound: Production Overseers in the urban districts).
  ["urban", ...RESOURCE_DISTRICT_ORDER].forEach((group) => (districtState[group].count > 0 ? DISTRICT_CIVIC_JOBS[districtGameId(group)] || [] : [])
    .filter((entry) => ruleHolds(entry.when, swapCtx)).forEach((entry) => Object.entries(entry.jobs).forEach(([jobId, raw]) => addJobCapacity(jobId, raw * habitatJobs * districtState[group].count))));
  // T5609: the origin's housing per mining district (Subterranean +200: Mining District, Magma Conduit) and per mining
  // zone of a secondary urban district (the Mineral Extraction zones of Hive and Machine Worlds).
  const miningHousing = originMiningDistrictHousing();
  const miningDistrictHousing = (cat, def) => {
    if (!miningHousing) return 0;
    if (def.secondaryUrban) {
      const option = secondaryOption(cat, districtState[cat].optionId);
      return option && DISTRICTS.mining.specializationOptions.some((entry) => entry.id === option.id) ? miningHousing : 0;
    }
    const volcanicMining = bodyRules()?.districtLayout === "volcanic" && cat === "mining";
    return cat === "mining" && (def === DISTRICTS.mining || volcanicMining) ? miningHousing : 0;
  };
  // Imperial Cult: +100 Priests per level of the ruler on their home planet (read as the capital of the empire).
  const imperialCult = (districtCtx.civicIds || []).includes("civicImperialCult") && isEmpireCapital();
  if (imperialCult) addJobCapacity("bureaucrat", 100 * sim.civicInputs.rulerLevel);
  // P7.10: bonos de vivienda por tecnología de un distrito (todas las tecnologías investigadas; las de tradición no).
  const addTechnologyHousing = (def, count) => {
    (def.technologyHousing || []).forEach((tech) => {
      const civics = districtCtx.civicIds || [];
      if ((tech.excludedCivics || []).some((id) => civics.includes(id))) return;
      if ((tech.requiredCivics || []).some((id) => !civics.includes(id))) return;
      const perDistrict = tech.housingByAuthority?.[districtCtx.authorityId] ?? tech.housing;
      if (!perDistrict) return;
      const amount = divideEffect(perDistrict * count);
      housing += amount;
      const found = housingSources.find((source) => source.kind === "technology" && source.id === tech.id);
      if (found) found.amount += amount;
      else housingSources.push({ kind: "technology", id: tech.id, i18nKey: tech.i18nKey, amount });
    });
  };
  if (districtState.urban.count > 0) {
    const count = districtState.urban.count;
    let perDistrict = urbanDef.housingByAuthority?.[districtCtx.authorityId] ?? urbanDef.housing;
    if (urbanDef.hiveWorldHousing && districtCtx.authorityId === "hiveMind" && districtCtx.celestialTypeId === "hive") perDistrict += urbanDef.hiveWorldHousing;
    if (agrarianIdyll) perDistrict += urbanDef.agrarianIdyllHousing || 0;
    districtState.urban.slots.forEach((optionId) => {
      const option = primaryOption(optionId);
      if (option) perDistrict += option.housing || 0;
    });
    housing += divideEffect(perDistrict * count);
    housingSources.push({ kind: "district", district: "urban", count, amount: divideEffect(perDistrict * count) });
    addTechnologyHousing(urbanDef, count);
    Object.entries(urbanDef.upkeep).forEach(([resourceId, amount]) => addSignedResource(resourceId, districtUpkeep(resourceId, amount) * count, "districts"));
  }
  RESOURCE_DISTRICT_ORDER.forEach((cat) => {
    const def = secondaryDistrictDef(cat);
    const count = districtState[cat].count;
    if (count <= 0) return;
    let perDistrict = def.housing + (districtGestalt ? def.gestaltHousing || 0 : 0) + (agrarianIdyll ? def.agrarianIdyllHousing || 0 : 0);
    // P10.2: a secondary urban district loses the housing of its specialization (×3 on an Ecumenopolis).
    if (def.secondaryUrban) {
      const option = secondaryOption(cat, districtState[cat].optionId);
      if (option) perDistrict += (option.housing || 0) * secondaryHousingPenaltyMultiplier();
    }
    perDistrict += miningDistrictHousing(cat, def);
    housing += divideEffect(perDistrict * count);
    housingSources.push({ kind: "district", district: cat, count, amount: divideEffect(perDistrict * count) });
    addTechnologyHousing(def, count);
    Object.entries(def.upkeep).forEach(([resourceId, amount]) => addSignedResource(resourceId, districtUpkeep(resourceId, amount) * count, "districts"));
  });

  // Distritos de recursos básicos: empleo base por copia, y bonus de la
  // especialización elegida (si hay una) por copia.
  RESOURCE_DISTRICT_ORDER.forEach((cat) => {
    const state = districtState[cat];
    const def = secondaryDistrictDef(cat);
    if (state.count > 0) {
      Object.entries(districtBaseJobs(def)).forEach(([jobId, raw]) => addJobCapacity(jobId, raw * habitatJobs * state.count));
      const option = secondaryOption(cat, state.optionId);
      if (option) {
        Object.entries(specializationJobs(option)).forEach(([jobId, raw]) => addJobCapacity(jobId, raw * jobMultiplier * state.count));
        addNomadicZoneJobs(option, state.count);
      }
    }
  });

  // Distrito urbano: construirlo no aporta nada por sí mismo. Cada una de
  // sus 2 ranuras de especialización que tenga una especialización elegida
  // aporta sus empleos, multiplicados por el número de copias construidas.
  if (districtState.urban.count > 0) {
    // P10.2: base jobs of the body's own primary district (Residential Arcology: Clerks / Logistic Drones).
    Object.entries(districtBaseJobs(urbanDef)).forEach(([jobId, raw]) => addJobCapacity(jobId, raw * habitatJobs * districtState.urban.count));
    districtState.urban.slots.forEach((optionId) => {
      const option = primaryOption(optionId);
      if (!option) return;
      Object.entries(specializationJobs(option)).forEach(([jobId, raw]) => addJobCapacity(jobId, raw * jobMultiplier * districtState.urban.count));
      addNomadicZoneJobs(option, districtState.urban.count);
    });
  }

  // Edificios normales, solo los que caen en una ranura actualmente activa.
  // Además, cada edificio puede traer bonos por tipo de empleo que se aplican
  // a TODOS los empleos de ese tipo del planeta (no solo a los que da el
  // propio edificio): "jobModifiers" (recursos por empleo), "jobEfficiency" y
  // "jobUpkeepMult". Solo los traen edificios con límite de colonia 1 (ver
  // planet-data.js), así que no se acumulan.
  const jobBonuses = jobCollector(); // cantidad por empleo
  const jobResourceMult = {}; // resourceId -> fracción extra sobre lo producido por empleos (P7.8)
  const addJobModifiers = (source, modifiersByJob) => {
    Object.entries(modifiersByJob).forEach(([jobId, modifiers]) => Object.entries(modifiers).forEach(([resourceId, amount]) => jobBonuses.add(source, jobId, resourceId, amount)));
  };
  // P10.5: Synaptic Lathe buildings — stability points, "% resources from jobs" (applied after the job output) and
  // resources per 100 Neural Chips.
  let buildingStability = 0;
  const buildingJobResourcePcts = []; // [{ pcts, source }]
  const buildingChipPops = isLatheLayout() ? divideEffect(sim.neuralChipsRaw) : 0;
  // Un edificio inactivo (requisitos perdidos, o la especialización de su ranura ya no lo permite) no cuenta.
  // Points and percentages of the buildings that are applied further down, with the modifier of each one.
  const buildingConditions = { happiness: 0, crime: 0 };
  const buildingPct = { amenitiesPct: 0, housingPct: 0, crimePct: 0, amenitiesUsagePct: 0, housingUsagePct: 0, popUpkeepPct: 0 };
  const popUpkeepBuildings = []; // [source, %]
  const automatedJobs = {}; // job id -> fraction of its jobs that need no pops
  const buildingStats = []; // defence armies and naval capacity, only shown
  [capital, ...activeBuildings].forEach((building) => {
    const id = building.id;
    const isCapital = building === capital;
    Object.entries(building.jobs || {}).forEach(([jobId, raw]) => addJobCapacity(jobId, raw));
    const buildingSource = { kind: "building", id: building.id };
    Object.entries(building.perBlocker?.jobs || {}).forEach(([jobId, raw]) => addJobCapacity(jobId, raw * sim.civicInputs.naturalBlockers));
    Object.entries(building.perBlocker?.produces || {}).forEach(([resourceId, amount]) => addSignedResource(resourceId, amount * sim.civicInputs.naturalBlockers, "buildingFlat"));
    if (building.stability) {
      if (!isCapital) buildingStability += building.stability;
      pushModifier(buildingSource, "conditionFlat", { stat: "stability" }, building.stability);
    }
    if (building.jobResourcePct) buildingJobResourcePcts.push({ pcts: building.jobResourcePct, source: buildingSource });
    Object.entries(building.perNeuralChips || {}).forEach(([key, per]) => {
      if (!buildingChipPops) return;
      if (key === "jobResourcePct") {
        buildingJobResourcePcts.push({ pcts: { all: per * buildingChipPops }, source: buildingSource });
        return;
      }
      addSignedResource(key, per * buildingChipPops, "buildingFlat");
    });
    const noteJobModifiers = (modifiersByJob) => Object.entries(modifiersByJob).forEach(([jobId, modifiers]) => {
      Object.entries(modifiers).forEach(([resourceId, amount]) => pushModifier(buildingSource, "jobFlat", { job: jobId, resource: resourceId }, amount));
    });
    addJobModifiers(buildingSource, building.jobModifiers || {});
    noteJobModifiers(building.jobModifiers || {});
    Object.entries(building.stratumOutput || {}).forEach(([stratum, fraction]) => pushModifier(buildingSource, "stratumOutput", { stratum }, fraction));
    Object.entries(building.stratumEfficiency || {}).forEach(([stratum, fraction]) => pushModifier(buildingSource, "stratumEfficiency", { stratum }, fraction));
    Object.entries(building.resourceMult || {}).forEach(([resourceId, fraction]) => pushModifier(buildingSource, "resourceMult", { resource: resourceId }, fraction));
    Object.keys(buildingConditions).forEach((stat) => {
      if (!building[stat]) return;
      buildingConditions[stat] += building[stat];
      pushModifier(buildingSource, "conditionFlat", { stat }, building[stat]);
    });
    Object.keys(buildingPct).forEach((key) => { buildingPct[key] += building[key] || 0; });
    if (building.popUpkeepPct) popUpkeepBuildings.push([buildingSource, building.popUpkeepPct / 100]);
    Object.entries(building.automated || {}).forEach(([jobId, fraction]) => { automatedJobs[jobId] = (automatedJobs[jobId] || 0) + fraction; });
    if (building.defenseArmies || building.navalCapacity) buildingStats.push(building);
    // Producción plana del propio edificio (p. ej. Centro de reprocesado de residuos).
    Object.entries(building.produces || {}).forEach(([resourceId, amount]) => addSignedResource(resourceId, amount, "buildingFlat"));
    Object.entries(building.jobEfficiency || {}).forEach(([jobId, fraction]) => {
      pushModifier(buildingSource, "jobEfficiency", { job: jobId }, fraction);
    });
    Object.entries(building.jobUpkeepMult || {}).forEach(([jobId, fraction]) => {
      pushModifier(buildingSource, "jobUpkeep", { job: jobId }, fraction);
    });
    if (isCapital) return; // its housing, amenities and upkeep are above
    housing += divideEffect(building.housing || 0);
    if (building.housing) {
      const found = housingSources.find((source) => source.kind === "building" && source.id === id);
      if (found) { found.count += 1; found.amount += divideEffect(building.housing); }
      else housingSources.push({ kind: "building", id, count: 1, amount: divideEffect(building.housing) });
    }
    amenities += divideEffect(building.amenities || 0);
    if (building.amenities) {
      const entry = amenityBuildings.get(id) || { count: 0, amount: 0 };
      entry.count += 1;
      entry.amount += divideEffect(building.amenities);
      amenityBuildings.set(id, entry);
    }
    Object.entries(building.upkeep || {}).forEach(([resourceId, amount]) => {
      addSignedResource(resourceId, amount * buildingUpkeepFactor, "buildings");
    });
  });

  // P19.3: branch office of another empire (GDD §5.2). Its jobs work for this planet; "Per 100 X: +a Trade" is a per-job
  // bonus on every X job of the colony (own breakdown line, before job efficiency); "% Trade from jobs" is step 4;
  // "% Worker pop resource output" is stratum output; happiness and crime are condition points; the building upkeep is
  // paid by this planet (owner decision 2026-11-20). Owner effects are never applied here.
  const branchJobFlat = jobCollector();
  const branchConditions = { happiness: 0, crime: 0 };
  branchBuildings.forEach((building) => {
    const variant = branchBuildingVariant(building, branchOffice.illegal) || building;
    const source = { kind: "branch", id: variant.id };
    Object.entries(branchBuildingJobs(building, branchOffice.illegal)).forEach(([jobId, raw]) => addJobCapacity(jobId, raw));
    const addFlat = (jobId, resourceId, amount) => {
      if (!amount) return;
      branchJobFlat.add(source, jobId, resourceId, amount);
      pushModifier(source, "jobFlat", { job: jobId, resource: resourceId }, amount);
    };
    branchJobTrade(building, branchOffice.illegal, branchOffice.ownerCivicIds).forEach(({ jobs, total }) => jobs.forEach((jobId) => addFlat(jobId, "trade", total)));
    const colony = building.colony || {};
    // "+100 Amenities per 100 Medical Workers": wiki amenities are ×100, so +1 amenity per staffed job.
    if (colony.amenitiesPer100) colony.amenitiesPer100.jobs.forEach((jobId) => addFlat(jobId, "amenities", divideEffect(colony.amenitiesPer100.amount)));
    if (colony.tradeFromJobsPct) buildingJobResourcePcts.push({ pcts: { trade: colony.tradeFromJobsPct }, source });
    if (colony.workerOutputPct) pushModifier(source, "stratumOutput", { stratum: "worker" }, colony.workerOutputPct / 100);
    if (colony.happinessPct) {
      branchConditions.happiness += colony.happinessPct;
      pushModifier(source, "conditionFlat", { stat: "happiness" }, colony.happinessPct);
    }
    const crime = isIllegalVariant(building, branchOffice.illegal) ? ILLEGAL_BRANCH_RULES.crime : (branchOffice.illegal ? building.illegalCrime || 0 : 0);
    if (crime) {
      branchConditions.crime += crime;
      pushModifier(source, "conditionFlat", { stat: "crime" }, crime);
    }
    Object.entries(building.upkeep || {}).forEach(([resourceId, amount]) => addSignedResource(resourceId, -amount, "branchBuildings"));
  });

  Object.entries(manualJobs).forEach(([jobId, raw]) => addJobCapacity(jobId, raw));

  // P21.2: job swaps (GDD §6.1). Every job of a base job becomes the winning swap (highest weight among the met ones).
  const resolvedSwaps = resolveJobSwaps(swapCtx);
  // T5102: districts and buildings name the individualist jobs; a gestalt empire has its drones instead.
  Object.keys(jobCapacities).forEach((jobId) => {
    const ownId = empireJob(jobId, swapCtx);
    if (ownId === jobId) return;
    jobCapacities[ownId] = (jobCapacities[ownId] || 0) + jobCapacities[jobId];
    delete jobCapacities[jobId];
  });
  const preSwapJobIds = Object.keys(jobCapacities).filter((jobId) => jobCapacities[jobId] > 0);
  const appliedSwaps = swapMap(resolvedSwaps);
  const swappedFrom = {}; // swapped job -> the job of the planet it comes from
  Object.entries(appliedSwaps).forEach(([base, swapped]) => {
    if (!jobCapacities[base]) return;
    swappedFrom[swapped] = base;
    jobCapacities[swapped] = (jobCapacities[swapped] || 0) + jobCapacities[base];
    delete jobCapacities[base];
  });

  // La población asignada a cada empleo (slider) se ajusta a la nueva
  // capacidad antes de calcular recursos: ver syncJobAssignments más abajo.
  syncJobAssignments(jobCapacities);

  // Los recursos se calculan a partir de la población REALMENTE asignada a
  // cada empleo (jobAssignments, en unidades ×100 igual que jobCapacities),
  // convertida a trabajos reales con divideEffect() justo aquí — la única
  // división por 100 de todo el cálculo. Si hay una designación planetaria
  // elegida, su eficacia laboral multiplica la salida de ESE empleo (ver
  // js/designation-data.js).
  const designation = getDesignation(sim.selectedDesignationId);
  if (designation) {
    const designationSource = { kind: "designation", id: designation.id };
    Object.entries(designation.jobEfficiency || {}).forEach(([jobId, fraction]) => pushModifier(designationSource, "jobEfficiency", { job: jobId }, fraction));
    Object.entries(designation.flat || {}).forEach(([key, amount]) => pushModifier(designationSource, "flat", { stat: key }, amount));
    // P10.5: "Upkeep from Jobs" of the designation (Synaptic Lathe −5 %), on every job.
    if (designation.jobUpkeepPct) pushModifier(designationSource, "jobUpkeep", { job: "all" }, designation.jobUpkeepPct / 100);
  }
  // Efectos de éticas y autoridad que sí se aplican a los cálculos (los demás son solo informativos, ver empire-data.js).
  const empireModifierState = getPlanetState();
  const ethicCivilianFlat = {}; // T2537: resourceId -> amount per civilian pop (Absolute Egalitarian)
  const noteEmpireEffects = (kind, id, effects) => (effects || []).forEach((effect) => {
    if (!effect.apply) return;
    const { type, resource, stratum } = effect.apply;
    const source = { kind, id };
    if (type === "resourceMult") pushModifier(source, "resourceMult", { resource }, effect.value);
    else if (type === "resourceFlat") pushModifier(source, "resourceFlat", { resource }, effect.value);
    else if (type === "stratumEfficiency") pushModifier(source, "stratumEfficiency", { stratum }, effect.value);
    else if (type === "civilianFlat") {
      ethicCivilianFlat[resource] = (ethicCivilianFlat[resource] || 0) + effect.value;
      pushModifier(source, "jobFlat", { job: "civilian", resource }, effect.value);
    }
  });
  (empireModifierState.ethicIds || []).forEach((id) => noteEmpireEffects("ethic", id, ETHIC_EFFECTS[id]));
  // Políticas del imperio (P16.6): política económica (% de lo que producen los empleos), política de producción (% por estrato) y postura (% mensual).
  // La conversión de comercio de la política comercial (P16.7) se anota aquí como modificador y se aplica más abajo.
  let tradePolicy = null; // { optionId, rates } de la política comercial elegida
  Object.entries(empireModifierState.policyIds || {}).forEach(([groupId, optionId]) => {
    const option = getPolicyOption(groupId, optionId);
    if (!option) return;
    const source = { kind: "policy", id: `${groupId}:${optionId}` };
    const policyEffects = option.effects || {};
    Object.entries(policyEffects.jobResourceMult || {}).forEach(([resourceId, fraction]) => {
      jobResourceMult[resourceId] = (jobResourceMult[resourceId] || 0) + fraction;
      pushModifier(source, "jobResourceMult", { resource: resourceId }, fraction);
    });
    Object.entries(policyEffects.stratumOutput || {}).forEach(([stratum, fraction]) => pushModifier(source, "stratumOutput", { stratum }, fraction));
    Object.entries(policyEffects.resourceMult || {}).forEach(([resourceId, fraction]) => pushModifier(source, "resourceMult", { resource: resourceId }, fraction));
    if (policyEffects.tradeConversion) {
      tradePolicy = { optionId, rates: policyEffects.tradeConversion };
      Object.entries(policyEffects.tradeConversion).forEach(([resourceId, rate]) => pushModifier(source, "tradeConversion", { resource: resourceId }, rate));
    }
  });
  // P10.6: a Wilderness Hive Mind has the Mutualistic Intelligence effects instead.
  const authorityShown = authorityVariant(empireModifierState.authorityId, empireModifierState.originId)?.id || empireModifierState.authorityId;
  noteEmpireEffects("authority", authorityShown, AUTHORITY_EFFECTS[authorityShown]);
  // P18.4: edictos activos del imperio (js/edict-data.js). Eficacia, mantenimiento y % mensual van a las categorías de siempre;
  // los recursos por empleo y por civil se suman aparte (línea propia del desglose) y los puntos de felicidad, estabilidad y
  // delincuencia entran en las condiciones (categoría conditionFlat).
  const edictJobFlat = jobCollector(); // cantidad por empleo
  const edictCivilianFlat = {}; // resourceId -> cantidad por civil
  const edictConditions = { happiness: 0, stability: 0, crime: 0 };
  const edictSpeciesHappiness = []; // [source, { speciesType: points }], applied once the species type is known
  (empireModifierState.edictIds || []).forEach((edictId) => {
    const edict = getEdict(edictId);
    if (!edict) return;
    const source = { kind: "edict", id: edict.id };
    const effects = edict.effects || {};
    Object.entries(effects.jobEfficiency || {}).forEach(([jobId, fraction]) => pushModifier(source, "jobEfficiency", { job: jobId }, fraction));
    Object.entries(effects.stratumEfficiency || {}).forEach(([stratum, fraction]) => pushModifier(source, "stratumEfficiency", { stratum }, fraction));
    Object.entries(effects.jobUpkeep || {}).forEach(([jobId, fraction]) => pushModifier(source, "jobUpkeep", { job: jobId }, fraction));
    Object.entries(effects.resourceMult || {}).forEach(([resourceId, fraction]) => pushModifier(source, "resourceMult", { resource: resourceId }, fraction));
    Object.entries(effects.jobFlat || {}).forEach(([jobId, perJob]) => Object.entries(perJob).forEach(([resourceId, amount]) => {
      edictJobFlat.add(source, jobId, resourceId, amount);
      pushModifier(source, "jobFlat", { job: jobId, resource: resourceId }, amount);
    }));
    Object.entries(effects.civilianFlat || {}).forEach(([resourceId, amount]) => {
      edictCivilianFlat[resourceId] = (edictCivilianFlat[resourceId] || 0) + amount;
      pushModifier(source, "jobFlat", { job: "civilian", resource: resourceId }, amount);
    });
    Object.entries(effects.conditions || {}).forEach(([stat, value]) => {
      edictConditions[stat] += value;
      pushModifier(source, "conditionFlat", { stat }, value);
    });
    // P20.4: pop upkeep change per resource (applied with the pop upkeep, after the civilians).
    Object.entries(effects.popUpkeep || {}).forEach(([resourceId, fraction]) => pushModifier(source, "popUpkeepMult", { resource: resourceId }, fraction));
    edictSpeciesHappiness.push([source, effects.speciesHappiness || {}]);
  });
  // Civics of the empire (js/civic-effects-data.js, GDD §5): the same categories as the edicts; "% resources from jobs", pop
  // upkeep, amenities usage, crime and worker happiness are applied further down.
  const civicJobFlat = jobCollector();
  const civicCivilianFlat = {}; // resourceId -> amount per Maintenance Drone
    const civicConditions = { happiness: 0, stability: 0 };
  activeCivicEffects.forEach((effect) => {
    const { type, job, resource, stratum, stat, value } = effect;
    const source = civicSource(effect);
    if (type === "jobFlat") {
      civicJobFlat.add(source, job, resource, value);
      if (job === "civilian") civicCivilianFlat[resource] = (civicCivilianFlat[resource] || 0) + value;
      pushModifier(source, "jobFlat", { job, resource }, value);
    } else if (type === "jobStability") {
      civicJobFlat.add(source, job, "stability", value);
      pushModifier(source, "conditionFlat", { job, stat: "stability" }, value);
    } else if (type === "automated") automatedJobs[job] = (automatedJobs[job] || 0) + value;
    else if (type === "crimeEfficiency") pushModifier(source, "jobEfficiency", { job }, (value * knownCrime) / 10);
    else if (type === "habitabilityEfficiency") pushModifier(source, "jobEfficiency", { job }, (value * (100 - sim.civicInputs.habitability)) / 10);
    else if (type === "jobEfficiency" || type === "jobUpkeep") pushModifier(source, type, { job }, value);
    else if (type === "stratumEfficiency" || type === "stratumOutput") pushModifier(source, type, { stratum }, value);
    else if (type === "resourceMult") pushModifier(source, type, { resource }, value);
    else if (type === "jobResourcePct") buildingJobResourcePcts.push({ pcts: { [resource]: value * 100 }, source });
    else if (type === "condition") {
      if (!stratum) civicConditions[stat] += value;
      pushModifier(source, "conditionFlat", { stat, stratum }, value);
    }
  });
  // P20.3: living standard of the empire (js/living-standard-data.js, GDD §5.3). Its job efficiency goes to the usual
  // categories here; pop upkeep, pop output and happiness come after the civilians (they need the pops of each stratum).
  const livingStandard = getLivingStandard(resolveLivingStandard(empireModifierState.livingStandardId, empireModifierState).livingStandardId);
  const livingSource = { kind: "livingStandard", id: livingStandard.id };
  if (livingStandard.researcherEfficiency) ["physicist", "engineer", "biologist"].forEach((jobId) => pushModifier(livingSource, "jobEfficiency", { job: jobId }, livingStandard.researcherEfficiency));
  if (livingStandard.jobEfficiency) ["ruler", "specialist", "worker"].forEach((stratum) => pushModifier(livingSource, "stratumEfficiency", { stratum }, livingStandard.jobEfficiency));
  // T2537: workforce of one stratum (Crushing: +25 % workers).
  Object.entries(livingStandard.strataEfficiency || {}).forEach(([stratum, fraction]) => pushModifier(livingSource, "stratumEfficiency", { stratum }, fraction));
  // P10.8: planet modifiers — stratum output / job efficiency, job upkeep and condition points.
  const planetModifierConditions = { happiness: 0, stability: 0, crime: 0 };
  const modifierEmpireKey = ethicsSatisfy(empireModifierState.ethicIds || [], GESTALT_CONSCIOUSNESS.id) ? "gestalt" : "individualist";
  activePlanetModifiers().forEach((modifier) => {
    const source = { kind: "planetModifier", id: modifier.id };
    const effects = modifier.effects;
    Object.entries(effects.stratumOutput || {}).forEach(([stratum, pct]) => pushModifier(source, "stratumOutput", { stratum }, pct / 100));
    Object.entries(effects.stratumEfficiency || {}).forEach(([stratum, pct]) => pushModifier(source, "stratumEfficiency", { stratum }, pct / 100));
    if (effects.jobUpkeepPct) pushModifier(source, "jobUpkeep", { job: "all" }, effects.jobUpkeepPct / 100);
    [effects.conditions || {}, effects.conditionsByEmpire?.[modifierEmpireKey] || {}].forEach((stats) => Object.entries(stats).forEach(([stat, value]) => {
      planetModifierConditions[stat] += value;
      pushModifier(source, "conditionFlat", { stat }, value);
    }));
  });
  // Salida por empleo = base (JOB_OUTPUTS) + bonos de edificios; la eficacia
  // de la designación multiplica solo la parte positiva (la wiki la define
  // sobre la producción, no sobre el mantenimiento).
  const jobUnitOutputs = {};
  const jobProduced = {}; // resourceId -> producción positiva procedente de empleos (para jobResourceMult)
  const jobProducedByStratum = {}; // T2528: stratum -> resourceId -> positive job output of that stratum (for stratumOutput)
  const empireState = getPlanetState();
  // Reglas de apilado de la versión de datos (P8.3) y valores de modificador por categoría, tomados de la lista de modificadores activos.
  const stacking = getStackingRules(empireState.rulesetId);
  const modifierValues = (category, target) => [...modifierMap.values()]
    .filter((modifier) => modifier.category === category && Object.entries(target).every(([field, value]) => modifier[field] === value))
    .map((modifier) => modifier.value);
  const gestaltEmpire = ethicsSatisfy(empireState.ethicIds || [], GESTALT_CONSCIOUSNESS.id);
  const allowedSpecies = allowedSpeciesTypes(empireState.authorityId);
  const speciesType = SPECIES_TYPES.find((type) => type.id === empireState.speciesType && allowedSpecies.includes(type.id))
    || SPECIES_TYPES.find((type) => type.id === allowedSpecies[0]);
  // P20.4: edict happiness for some species types (biological / lithoid pops); no happiness in gestalt.
  if (!gestaltEmpire) edictSpeciesHappiness.forEach(([source, bySpecies]) => {
    const value = bySpecies[speciesType.id] || 0;
    if (!value) return;
    edictConditions.happiness += value;
    pushModifier(source, "conditionFlat", { stat: "happiness" }, value);
  });
  // T5102: staffed jobs per tag of the game (Thermotechnic Mentor output).
  swapCtx.tagPops = {};
  Object.keys(jobCapacities).forEach((jobId) => jobTags(jobId).forEach((tag) => {
    swapCtx.tagPops[tag] = (swapCtx.tagPops[tag] || 0) + divideEffect(jobAssignments[jobId] || 0);
  }));
  // Efficiency and upkeep changes of a job: of each source, the one of the nearest job of its chain (as jobCollector).
  const jobValues = (category, jobId) => {
    const chain = jobChain(jobId);
    const bySource = new Map();
    modifierMap.forEach((modifier) => {
      if (modifier.category !== category || !modifier.job) return;
      const distance = chain.categories.includes(modifier.job) ? -1 : chain.jobs.indexOf(modifier.job);
      if (distance < 0 && !chain.categories.includes(modifier.job)) return;
      const key = `${modifier.source.kind}|${modifier.source.id}${distance < 0 ? modifier.job : ""}`;
      if (!bySource.has(key) || bySource.get(key).distance > distance) bySource.set(key, { distance, value: modifier.value });
    });
    return [...bySource.values()].map((entry) => entry.value);
  };
  // What the staffed jobs change on the others: efficiency of a stratum or a job, pop upkeep, efficiency of the automated jobs.
  let automationBonus = 0;
  Object.keys(jobCapacities).forEach((jobId) => {
    const staffed = divideEffect(jobAssignments[jobId] || 0);
    const gives = jobGives(jobId, swapCtx, swappedFrom[jobId]);
    automationBonus += ((gives.stats.automation || 0) / 100) * staffed;
    Object.entries(gives.eff).forEach(([target, fraction]) => {
      const source = { kind: "job", id: jobId };
      if (target.startsWith("popUpkeep:")) popUpkeepBuildings.push([source, fraction * staffed, target.slice(10)]);
      else if (target.startsWith("@")) pushModifier(source, "stratumEfficiency", { stratum: target.slice(1) }, fraction * staffed);
      else pushModifier(source, "jobEfficiency", { job: target }, fraction * staffed);
    });
  });
  const automatedShare = (jobId) => Math.min(1, jobChain(jobId).jobs.map((id) => automatedJobs[id]).find(Boolean) || 0);
  const featureBonuses = featureJobBonuses();
  Object.keys(jobStats).forEach((jobId) => { delete jobStats[jobId]; });
  const jobPcts = []; // [{ jobId, pct }]: % of job output each staffed job adds
  Object.keys(jobCapacities).forEach((jobId) => {
    // T5102: what the game files give under the current conditions (js/game-job-data.js).
    const gives = jobGives(jobId, swapCtx, swappedFrom[jobId]);
    const unit = { ...gives.out };
    const civicFlat = civicJobFlat.of(jobId);
    jobInfo[jobId] = gives.info;
    jobStats[jobId] = { ...gives.stats };
    if (civicFlat.stability) jobStats[jobId].stability = (jobStats[jobId].stability || 0) + civicFlat.stability;
    delete civicFlat.stability;
    if (Object.keys(gives.pct).length) jobPcts.push({ jobId, pct: gives.pct });
    const baseUnit = { ...unit };
    Object.entries(jobBonuses.of(jobId)).forEach(([resourceId, amount]) => {
      unit[resourceId] = (unit[resourceId] || 0) + amount;
    });
    const buildingUnit = { ...unit };
    // P10.6: per-job bonuses scaling with the staffed jobs of a tag (Thermotechnic Mentor), own breakdown line.
    Object.entries(gives.scaled).forEach(([resourceId, amount]) => {
      unit[resourceId] = (unit[resourceId] || 0) + amount;
      pushModifier({ kind: "job", id: jobId }, "jobFlat", { job: jobId, resource: resourceId }, amount);
    });
    // P10.8: strategic deposits and Betharian Processing, per staffed job of their job category (same breakdown line).
    featureBonuses.forEach((bonus) => {
      if (!bonus.jobs.includes(jobId)) return;
      unit[bonus.resource] = (unit[bonus.resource] || 0) + bonus.perJob;
      pushModifier(bonus.source, "jobFlat", { job: jobId, resource: bonus.resource }, bonus.perJob);
    });
    const scaledUnit = { ...unit };
    Object.entries(edictJobFlat.of(jobId)).forEach(([resourceId, amount]) => {
      unit[resourceId] = (unit[resourceId] || 0) + amount;
    });
    const edictUnit = { ...unit };
    // P19.3: per-job bonuses of the branch office buildings (own breakdown line).
    Object.entries(branchJobFlat.of(jobId)).forEach(([resourceId, amount]) => {
      unit[resourceId] = (unit[resourceId] || 0) + amount;
    });
    const branchUnit = { ...unit };
    // Per-job bonuses of the civics (own breakdown line).
    Object.entries(civicFlat).forEach(([resourceId, amount]) => {
      unit[resourceId] = (unit[resourceId] || 0) + amount;
    });
    const bonusedUnit = { ...unit };
    // Eficacia laboral (designación + edificios): puede ser positiva o negativa
    // (+10%, -5%...) y solo afecta a la producción. El cambio de mantenimiento
    // (p. ej. -10% de mantenimiento) solo afecta al mantenimiento.
    // La eficacia de designación, edificios y estrato forma un solo montón (ver stacking-rules.js).
    // T2528: the stratum output % (stratumOutput: Production Policy, planet modifiers, branch offices) is not efficiency:
    // it is step 4, below (the game's planet_jobs_<stratum>_produces_mult).
    const efficiencyFactor = stackFactor(stacking.jobEfficiency, [
      ...jobValues("jobEfficiency", jobId),
      ...modifierValues("jobEfficiency", { job: "all" }),
      ...modifierValues("stratumEfficiency", { stratum: JOBS[jobId]?.stratum })
    ]);
    // The automated part of a job has no pops: their efficiency does not reach it, only the one of the automated workforce
    // (confirmed in the game, owner, 2026-12-24, T5904).
    const automated = automatedShare(jobId);
    const outputFactor = efficiencyFactor * (1 - automated) + (1 + automationBonus) * automated;
    const upkeepFactor = stackFactor(stacking.jobUpkeep, [...jobValues("jobUpkeep", jobId), ...modifierValues("jobUpkeep", { job: "all" })]);
    Object.keys(unit).forEach((resourceId) => {
      if (unit[resourceId] > 0) unit[resourceId] *= outputFactor;
      else if (unit[resourceId] < 0) unit[resourceId] *= upkeepFactor;
    });
    jobUnitOutputs[jobId] = unit;

    const assignedRaw = jobAssignments[jobId] || 0;
    const assigned = divideEffect(assignedRaw);
    Object.entries(unit).forEach(([resourceId, perJob]) => {
      addSignedResource(resourceId, perJob * assigned);
      recordBreakdown(resourceId, "jobsBase", (baseUnit[resourceId] || 0) * assigned);
      recordBreakdown(resourceId, "jobsBonus", ((buildingUnit[resourceId] || 0) - (baseUnit[resourceId] || 0)) * assigned);
      recordBreakdown(resourceId, "jobWorkforceScaling", ((scaledUnit[resourceId] || 0) - (buildingUnit[resourceId] || 0)) * assigned);
      recordBreakdown(resourceId, "edictJobFlat", ((edictUnit[resourceId] || 0) - (scaledUnit[resourceId] || 0)) * assigned);
      recordBreakdown(resourceId, "branchJobFlat", ((branchUnit[resourceId] || 0) - (edictUnit[resourceId] || 0)) * assigned);
      recordBreakdown(resourceId, "civicJobFlat", ((bonusedUnit[resourceId] || 0) - (branchUnit[resourceId] || 0)) * assigned);
      recordBreakdown(resourceId, "jobsModifier", (perJob - (bonusedUnit[resourceId] || 0)) * assigned);
      if (perJob > 0) jobProduced[resourceId] = (jobProduced[resourceId] || 0) + perJob * assigned;
      const stratum = JOBS[jobId]?.stratum;
      if (perJob > 0 && stratum) {
        jobProducedByStratum[stratum] = jobProducedByStratum[stratum] || {};
        jobProducedByStratum[stratum][resourceId] = (jobProducedByStratum[stratum][resourceId] || 0) + perJob * assigned;
      }
    });
    if (unit.amenities && assigned) {
      amenitySources.push({ kind: "job", jobId, assignedRaw, amount: unit.amenities * assigned });
    }
  });

  // P10.5: Neural Chips (Synaptic Lathe: all pops, manual count ×100). Job output ×(total chips / 2000) and upkeep
  // ×(total chips / 4000) per chip job (100 chips); their output is job output (it gets the "% from jobs" below). The Lathe
  // districts add per 100 chips per copy (Neural Gate "Research" read as each of the three research types).
  const neuralChipPops = isLatheLayout() ? divideEffect(sim.neuralChipsRaw) : 0;
  if (neuralChipPops > 0) {
    const chip = SPECIAL_BODY_JOBS.neural_chip;
    Object.entries(chip.outputs).forEach(([resourceId, perJob]) => {
      const amount = perJob * neuralChipPops * (sim.neuralChipsRaw / chip.scaling.output);
      addSignedResource(resourceId, amount, "neuralChips");
      jobProduced[resourceId] = (jobProduced[resourceId] || 0) + amount;
    });
    // Job upkeep modifiers (designation, buildings) apply to the chip jobs too.
    const chipUpkeepFactor = stackFactor(stacking.jobUpkeep, [...modifierValues("jobUpkeep", { job: "neural_chip" }), ...modifierValues("jobUpkeep", { job: "all" })]);
    Object.entries(chip.upkeep).forEach(([resourceId, perJob]) => {
      addSignedResource(resourceId, perJob * neuralChipPops * (sim.neuralChipsRaw / chip.scaling.upkeep) * chipUpkeepFactor, "neuralChips");
    });
    const latheCounts = { [bodyRules().latheDistricts[0]]: districtState.urban.count, [bodyRules().latheDistricts[1]]: districtState[RESOURCE_DISTRICT_ORDER[0]].count };
    Object.entries(latheCounts).forEach(([districtId, count]) => {
      if (!count) return;
      Object.entries(SPECIAL_DISTRICTS[districtId].perNeuralChips || {}).forEach(([key, per]) => {
        const resourceIds = key === "research" ? ["physics", "society", "engineering"] : [key];
        resourceIds.forEach((resourceId) => addSignedResource(resourceId, per * neuralChipPops * count, "districts"));
      });
    });
  }

  // P10.2: "+X% resources from jobs" of the body type (Ecumenopolis +20 %) and per staffed job (Clerk +1 % trade).
  // Only resources that jobs actually produce get a modifier, so the panel lists what applies.
  // P10.5: the same for the designation (Synaptic Lathe +15 %).
  const bodyType = bodyRules();
  const addJobResourcePct = (pcts, source) => Object.entries(pcts || {}).forEach(([key, pct]) => {
    const resourceIds = key === "all" ? Object.keys(jobProduced).filter((id) => id !== "amenities") : [key];
    resourceIds.forEach((resourceId) => {
      if (!(jobProduced[resourceId] > 0)) return;
      jobResourceMult[resourceId] = (jobResourceMult[resourceId] || 0) + pct / 100;
      pushModifier(source, "jobResourceMult", { resource: resourceId }, pct / 100);
    });
  });
  addJobResourcePct(bodyType?.jobResourcePct, { kind: "celestial", id: empireState.celestialTypeId });
  if (designation) addJobResourcePct(designation.jobResourcePct, { kind: "designation", id: designation.id });
  activePlanetModifiers().forEach((modifier) => addJobResourcePct(modifier.effects.jobResourcePct, { kind: "planetModifier", id: modifier.id }));
  // T5611: origin deposits (Tree of Life: +10 % society research from jobs).
  activeBlockers().forEach((blocker) => addJobResourcePct(blocker.effects?.jobResourcePct, { kind: "blocker", id: blocker.id }));
  // P10.6: planet effects of the chosen primary specializations (Central Spire +15 % research), once per option.
  if (districtState.urban.count > 0) {
    new Set(districtState.urban.slots.filter(Boolean)).forEach((optionId) => {
      const option = primaryOption(optionId);
      if (option?.jobResourcePct) addJobResourcePct(option.jobResourcePct, { kind: "specialization", id: option.id });
    });
  }
  buildingJobResourcePcts.forEach(({ pcts, source }) => addJobResourcePct(pcts, source));
  jobPcts.forEach(({ jobId, pct }) => {
    const staffed = divideEffect(jobAssignments[jobId] || 0);
    if (!staffed) return;
    Object.entries(pct).forEach(([key, fraction]) => {
      if (key.startsWith("@")) pushModifier({ kind: "job", id: jobId }, "stratumOutput", { stratum: key.slice(1) }, fraction * staffed);
      else addJobResourcePct({ [key]: fraction * staffed * 100 }, { kind: "job", id: jobId });
    });
  });

  // "+X % de recurso de los empleos" de edificios (Refinería Antigua, Monumentos): solo sobre lo que producen los empleos.
  Object.keys(jobResourceMult).forEach((resourceId) => {
    const fromJobs = jobProduced[resourceId] || 0;
    const entries = [...modifierMap.values()].filter((modifier) => modifier.category === "jobResourceMult" && modifier.resource === resourceId);
    const fraction = combineFraction(stacking.jobResourceMult, entries.map((modifier) => modifier.value));
    if (fromJobs <= 0) return;
    // En el desglose se separa la parte de las políticas de la de los edificios (con la regla de suma, la parte de cada uno es su propio valor).
    const kindFraction = (kind) => (stacking.jobResourceMult.combine === "add"
      ? entries.filter((modifier) => modifier.source.kind === kind).reduce((sum, modifier) => sum + modifier.value, 0)
      : 0);
    const policyFraction = kindFraction("policy");
    const celestialFraction = kindFraction("celestial");
    const jobFraction = kindFraction("job");
    const designationFraction = kindFraction("designation");
    const specializationFraction = kindFraction("specialization");
    const planetModifierFraction = kindFraction("planetModifier");
    const branchFraction = kindFraction("branch");
    const civicFraction = kindFraction("civic");
    const blockerFraction = kindFraction("blocker");
    addSignedResource(resourceId, fromJobs * (fraction - policyFraction - celestialFraction - jobFraction - designationFraction - specializationFraction - planetModifierFraction - branchFraction - civicFraction - blockerFraction), "jobBuildingMult");
    if (blockerFraction) addSignedResource(resourceId, fromJobs * blockerFraction, "blockers");
    if (civicFraction) addSignedResource(resourceId, fromJobs * civicFraction, "civicJobMult");
    if (branchFraction) addSignedResource(resourceId, fromJobs * branchFraction, "branchJobMult");
    if (planetModifierFraction) addSignedResource(resourceId, fromJobs * planetModifierFraction, "planetModifierJobMult");
    if (specializationFraction) addSignedResource(resourceId, fromJobs * specializationFraction, "specializationJobMult");
    if (designationFraction) addSignedResource(resourceId, fromJobs * designationFraction, "designationJobMult");
    if (policyFraction) addSignedResource(resourceId, fromJobs * policyFraction, "policyJobMult");
    if (celestialFraction) addSignedResource(resourceId, fromJobs * celestialFraction, "celestialJobMult");
    if (jobFraction) addSignedResource(resourceId, fromJobs * jobFraction, "jobJobMult");
  });
  // T2528 (GDD §9.1): "% output of <stratum> jobs" (Production Policy ±20 % simple / complex drones = worker / specialist
  // strata, planet modifiers, branch offices) on what the jobs of that stratum produce, as the game's
  // planet_jobs_<stratum>_produces_mult; amenities are a planet modifier in the game, not job output.
  Object.entries(jobProducedByStratum).forEach(([stratum, produced]) => {
    const fraction = combineFraction(stacking.stratumOutput, modifierValues("stratumOutput", { stratum }));
    if (!fraction) return;
    Object.entries(produced).forEach(([resourceId, amount]) => {
      if (resourceId !== "amenities" && amount > 0) addSignedResource(resourceId, amount * fraction, "stratumJobMult");
    });
  });

  // P16.12: civiles (pops sin empleo, entrada manual ×100). Producen servicios y comercio (CIVILIAN_OUTPUTS) como un empleo
  // más: su comercio entra en el efecto de la estabilidad y en la conversión de comercio; no reciben eficacia de estrato
  // ni el % de los empleos de edificios y políticas.
  // T1011: Pliable Biomass (Wilderness) produces nothing and is not a Maintenance Drone (no edict bonus per drone).
  const civilianKind = civilianOutputKind(gestaltEmpire, empireState.originId);
  const civilianDef = CIVILIAN_OUTPUTS[civilianKind];
  const civilianOutput = jobGives(civilianDef.job, swapCtx).out;
  const civilianPops = isLatheLayout() ? 0 : divideEffect(sim.civiliansRaw); // P10.5: every Lathe pop is a Neural Chip
  if (civilianPops > 0) {
    Object.entries(civilianOutput).forEach(([resourceId, perPop]) => {
      const amount = perPop * civilianPops;
      addSignedResource(resourceId, amount, "civilians");
      jobProduced[resourceId] = (jobProduced[resourceId] || 0) + amount;
    });
    // P18.4: edictos con recursos por civil (Refuerzo sináptico / Mantenimiento industrial: +1 comercio por dron de mantenimiento).
    if (civilianKind !== "wilderness") Object.entries(edictCivilianFlat).forEach(([resourceId, perPop]) => {
      const amount = perPop * civilianPops;
      addSignedResource(resourceId, amount, "edictJobFlat");
      if (amount > 0) jobProduced[resourceId] = (jobProduced[resourceId] || 0) + amount;
    });
    // Civics with resources per Maintenance Drone (gestalt civilians).
    if (civilianKind !== "wilderness") Object.entries(civicCivilianFlat).forEach(([resourceId, perPop]) => {
      const amount = perPop * civilianPops;
      addSignedResource(resourceId, amount, "civicJobFlat");
      if (amount > 0) jobProduced[resourceId] = (jobProduced[resourceId] || 0) + amount;
    });
    // T2537: ethic output per civilian (Absolute Egalitarian: +1 unity per civilian), its own breakdown line.
    if (civilianKind !== "wilderness") Object.entries(ethicCivilianFlat).forEach(([resourceId, perPop]) => {
      const amount = perPop * civilianPops;
      addSignedResource(resourceId, amount, "ethicCivilianFlat");
      if (amount > 0) jobProduced[resourceId] = (jobProduced[resourceId] || 0) + amount;
    });
    if (civilianOutput.amenities) amenitySources.push({ kind: "civilians", i18nKey: civilianDef.i18nKey, assignedRaw: sim.civiliansRaw, amount: civilianOutput.amenities * civilianPops });
  }

  // P9.1: pops (1 por empleo cubierto), vivienda y servicios (wiki 4.5.2, Colony management). Todo en unidades reales;
  // al mostrarse se multiplica por EFFECT_SCALE. Redondeos de la wiki: servicios de edificios al entero más cercano,
  // servicios de empleos hacia abajo, uso de servicios al entero más cercano. Los modificadores de uso de servicios
  // (especie, colonia, imperio) no se modelan: cada pop usa 1.
  // T5107: automated workforce (automation buildings): that share of the jobs is staffed without pops.
  const jobPopsOf = (jobId) => divideEffect(jobAssignments[jobId] || 0) * (1 - automatedShare(jobId));
  const automatedUpkeepFactor = Math.max(0, 1 + civicEffectsOf("automatedUpkeep").reduce((sum, effect) => sum + effect.value, 0));
  Object.keys(jobAssignments).forEach((jobId) => {
    const automated = divideEffect(jobAssignments[jobId] || 0) * automatedShare(jobId);
    Object.entries(automated ? AUTOMATION_UPKEEP[JOBS[jobId]?.stratum] || {} : {}).forEach(([resourceId, amount]) => addSignedResource(resourceId, -amount * automated * automatedUpkeepFactor, "automation"));
  });
  const jobPops = Object.keys(jobAssignments).reduce((sum, jobId) => sum + jobPopsOf(jobId), 0);
  const automatedPops = Object.values(jobAssignments).reduce((sum, raw) => sum + divideEffect(raw), 0) - jobPops;
  const pops = jobPops + civilianPops + neuralChipPops;
  // P20.3: pop upkeep on top of job upkeep (GDD §5.3): the species type upkeep of every pop and the living standard's upkeep
  // per stratum (ruler / specialist / worker jobs and civilians; special-stratum jobs and Neural Chips have no stratum), added
  // like the other upkeep (no job upkeep modifiers). The living standard's trade per pop and civilian output are pop output:
  // they join the job and civilian output (stability effect, trade conversion, empire multipliers).
  const strataPops = { ruler: 0, specialist: 0, worker: 0, civilian: civilianPops };
  Object.keys(jobAssignments).forEach((jobId) => {
    const stratum = JOBS[jobId]?.stratum;
    if (stratum && stratum !== "civilian" && stratum in strataPops) strataPops[stratum] += jobPopsOf(jobId);
  });
  const stratumTarget = (stratum, resourceId) => (stratum === "civilian" ? { job: "civilian", resource: resourceId } : { stratum, resource: resourceId });
  // P20.4: edicts change the pop upkeep of a resource (popUpkeepMult, e.g. Recycling Campaign −10 % consumer goods); the
  // change is shown on its own breakdown line "Pop upkeep: edicts".
  // Civics change it too (line "Pop upkeep: civics"), added to the edicts in the same pool.
  const popUpkeepResources = new Set([...Object.keys(SPECIES_POP_UPKEEP[speciesType.id] || {}), ...Object.values(livingStandard.upkeep).flatMap((upkeep) => Object.keys(upkeep))]);
  const civicPopUpkeep = {}; // resourceId -> fraction
  civicEffectsOf("popUpkeep").forEach((effect) => (effect.resource === "all" ? [...popUpkeepResources] : [effect.resource]).forEach((resourceId) => {
    civicPopUpkeep[resourceId] = (civicPopUpkeep[resourceId] || 0) + effect.value;
    pushModifier(civicSource(effect), "popUpkeepMult", { resource: resourceId }, effect.value);
  }));
  popUpkeepBuildings.forEach(([source, fraction, only = "all"]) => popUpkeepResources.forEach((resourceId) => (only === "all" || only === resourceId) && pushModifier(source, "popUpkeepMult", { resource: resourceId }, fraction)));
  const popUpkeepFactor = (resourceId) => stackFactor(stacking.popUpkeepMult, modifierValues("popUpkeepMult", { resource: resourceId }));
  const addPopUpkeep = (resourceId, baseAmount, breakdownId) => {
    if (!baseAmount) return;
    addSignedResource(resourceId, -baseAmount, breakdownId);
    const change = baseAmount * (popUpkeepFactor(resourceId) - 1);
    const civicChange = baseAmount * (civicPopUpkeep[resourceId] || 0);
    const otherChange = baseAmount * popUpkeepBuildings.reduce((sum, [, fraction, only = "all"]) => sum + (only === "all" || only === resourceId ? fraction : 0), 0);
    if (otherChange) addSignedResource(resourceId, -otherChange, "popUpkeepOther");
    if (civicChange) addSignedResource(resourceId, -civicChange, "popUpkeepCivics");
    if (Math.abs(change - civicChange - otherChange) > 1e-9) addSignedResource(resourceId, -(change - civicChange - otherChange), "popUpkeepEdicts");
  };
  Object.entries(SPECIES_POP_UPKEEP[speciesType.id] || {}).forEach(([resourceId, perPop]) => {
    pushModifier({ kind: "species", id: speciesType.id }, "popUpkeep", { resource: resourceId }, -perPop);
    addPopUpkeep(resourceId, perPop * pops, "popUpkeepSpecies");
  });
  Object.entries(livingStandard.upkeep).forEach(([stratum, upkeep]) => Object.entries(upkeep).forEach(([resourceId, perPop]) => {
    pushModifier(livingSource, "popUpkeep", stratumTarget(stratum, resourceId), -perPop);
    addPopUpkeep(resourceId, perPop * strataPops[stratum], "popUpkeepLivingStandard");
  }));
  const addPopOutput = (stratum, resourceId, perPop) => {
    pushModifier(livingSource, "popOutput", stratumTarget(stratum, resourceId), perPop);
    const amount = perPop * strataPops[stratum];
    if (!amount) return;
    addSignedResource(resourceId, amount, "livingStandardOutput");
    jobProduced[resourceId] = (jobProduced[resourceId] || 0) + amount;
  };
  Object.entries(livingStandard.trade).forEach(([stratum, perPop]) => addPopOutput(stratum, "trade", perPop));
  Object.entries(livingStandard.civilianOutput).forEach(([resourceId, perPop]) => addPopOutput("civilian", resourceId, perPop));
  const livingStandardHappiness = gestaltEmpire ? 0 : livingStandard.happiness || 0;
  if (livingStandardHappiness) pushModifier(livingSource, "conditionFlat", { stat: "happiness" }, livingStandardHappiness);
  // P9.4: las condiciones se calculan antes del paso 4a (efecto de la estabilidad), así que se suman aquí los servicios y la
  // vivienda planos de la designación, que el paso 5 añade después a los totales (mismo resultado que calcularlas al final).
  // P10.8: amenities of the active blockers (Blazing Scourge with Fire Cult) and housing / amenities of the planet modifiers
  // (flat ×100 as on the wiki, then % of the planet's housing / amenities), before the conditions.
  activeBlockers().forEach((blocker) => {
    // T5611: housing of the origin deposits (Tree of Life +1000).
    const housingAmount = divideEffect(blocker.effects?.flat?.housing || 0);
    if (housingAmount) { housing += housingAmount; housingSources.push({ kind: "blocker", id: blocker.id, amount: housingAmount }); }
    if (!blocker.amenities) return;
    const amount = divideEffect(blocker.amenities);
    amenities += amount;
    amenitySources.push({ kind: "blocker", id: blocker.id, amount });
  });
  const designationHousingPre = designation ? (designation.flat.housing || 0) : 0;
  const designationAmenitiesPre = designation ? (designation.flat.amenities || 0) : 0;
  let modifierHousingUsagePct = 0;
  activePlanetModifiers().forEach((modifier) => {
    const effects = modifier.effects;
    modifierHousingUsagePct += effects.popHousingUsagePct || 0;
    const housingAmount = divideEffect(effects.flat?.housing || 0) + ((effects.pct?.housing || 0) / 100) * (housing + designationHousingPre);
    const amenityAmount = divideEffect(effects.flat?.amenities || 0) + ((effects.pct?.amenities || 0) / 100) * (amenities + (resourceTotals.amenities || 0) + designationAmenitiesPre);
    if (housingAmount) { housing += housingAmount; housingSources.push({ kind: "planetModifier", id: modifier.id, amount: housingAmount }); }
    if (amenityAmount) { amenities += amenityAmount; amenitySources.push({ kind: "planetModifier", id: modifier.id, amount: amenityAmount }); }
  });
  if (buildingPct.housingPct) { const amount = (buildingPct.housingPct / 100) * housing; housing += amount; housingSources.push({ kind: "buildings", amount }); }
  if (buildingPct.amenitiesPct) { const amount = (buildingPct.amenitiesPct / 100) * (amenities + (resourceTotals.amenities || 0)); amenities += amount; amenitySources.push({ kind: "buildings", amount }); }
  const designationHousing = designationHousingPre;
  const designationAmenities = designationAmenitiesPre;
  const conditionsHousing = housing + designationHousing;
  // P10.5: pop housing usage of the body (Machine World −10 %): housing needed = pops × (1 + pct/100).
  // P10.5: plus the designation's (Synaptic Lathe −10 %).
  const housingUsagePct = (bodyRules()?.popHousingUsagePct || 0) + (designation?.popHousingUsagePct || 0) + modifierHousingUsagePct + buildingPct.housingUsagePct;
  const housingUsage = pops * (1 + housingUsagePct / 100);
  const amenitiesFromBuildings = Math.round(amenities);
  const amenitiesFromJobs = Math.floor((resourceTotals.amenities || 0) + designationAmenities + 1e-9);
  const amenitiesProvided = amenitiesFromBuildings + amenitiesFromJobs;
  const amenitiesUsageMult = civicEffectsOf("amenitiesUsage").reduce((sum, effect) => {
    pushModifier(civicSource(effect), "popUpkeepMult", { resource: "amenities" }, effect.value);
    return sum + effect.value;
  }, buildingPct.amenitiesUsagePct / 100);
  const amenitiesUsage = Math.round(pops * (1 + amenitiesUsageMult));
  // P9.2: efecto de los servicios (wiki 4.5.2: bono máx. +20, penalización máx. −50). Se interpreta el "%" de la wiki como
  // puntos, porque felicidad y estabilidad van de 0 a 100. En un imperio normal actúa sobre la felicidad (P9.2) y en uno
  // gestalt directamente sobre la estabilidad (P9.6). Sin pops no hay nada que medir.
  const amenitiesAvailable = amenitiesProvided - (AMENITIES_LOST + amenitiesUsage);
  const amenitiesEffect = { mode: "none", raw: 0, effect: 0 };
  if (pops > 0 && amenitiesUsage > 0) {
    if (amenitiesAvailable > 0) {
      amenitiesEffect.mode = "bonus";
      amenitiesEffect.raw = (20 * amenitiesAvailable) / amenitiesUsage;
      amenitiesEffect.effect = Math.min(20, amenitiesEffect.raw);
    } else if (amenitiesAvailable < 0) {
      amenitiesEffect.mode = "penalty";
      amenitiesEffect.raw = ((200 / 3) * amenitiesAvailable) / amenitiesUsage;
      amenitiesEffect.effect = Math.max(-50, amenitiesEffect.raw);
    }
  }
  const jobEffect = (stat) => Object.keys(jobCapacities).reduce((sum, jobId) => sum + (jobStats[jobId]?.[stat] || 0) * divideEffect(jobAssignments[jobId] || 0), 0);
  // P10.6: happiness of the body type (Gaia "+10% Happiness", treated as points like the edicts); no happiness in gestalt.
  const bodyHappiness = gestaltEmpire ? 0 : bodyRules()?.happinessPct || 0;
  if (bodyHappiness) pushModifier({ kind: "celestial", id: getPlanetState().celestialTypeId }, "conditionFlat", { stat: "happiness" }, bodyHappiness);
  // Worker happiness of the civics: one happiness for all pops, so it counts by the share of workers.
  const civicHappiness = gestaltEmpire || !pops ? 0 : civicConditions.happiness
    + civicEffectsOf("condition").filter((effect) => effect.stratum).reduce((sum, effect) => sum + (effect.value * strataPops[effect.stratum]) / pops, 0);
  const happiness = { jobs: gestaltEmpire || !pops ? 0 : jobEffect("happiness"), buildings: gestaltEmpire ? 0 : buildingConditions.happiness, civics: civicHappiness, applicable: !gestaltEmpire && pops > 0, base: HAPPINESS_BASE, ...amenitiesEffect, manual: gestaltEmpire ? 0 : manualConditions.happiness, edicts: gestaltEmpire ? 0 : edictConditions.happiness, body: bodyHappiness, planetModifiers: gestaltEmpire ? 0 : planetModifierConditions.happiness, branchOffice: gestaltEmpire ? 0 : branchConditions.happiness, livingStandard: livingStandardHappiness, value: HAPPINESS_BASE };
  if (happiness.applicable) happiness.value = Math.max(0, Math.min(100, HAPPINESS_BASE + amenitiesEffect.effect + happiness.edicts + happiness.body + happiness.planetModifiers + happiness.branchOffice + happiness.livingStandard + happiness.civics + happiness.jobs + happiness.buildings + happiness.manual));
  // P9.3 / P9.6: estabilidad automática. Base 50 + (no gestalt) bono de aprobación o (gestalt) efecto de servicios − penalización
  // por vivienda faltante (40 · faltante / necesaria). Aprobación = felicidad (todos los pops son del mismo estrato y tienen la
  // misma felicidad); la wiki redondea hacia abajo la aprobación mostrada y el bono de estabilidad.
  // Estabilidad de los empleos (jobStats × empleos cubiertos, igual que las píldoras de "otros efectos"). Es un
  // modificador, no un recurso: no recibe el efecto de la estabilidad (paso 4a) ni la eficacia de los empleos.
  const stabilityFromJobs = jobEffect("stability");
  const stability = { civics: civicConditions.stability, applicable: pops > 0, gestalt: gestaltEmpire, base: STABILITY_BASE, approval: 0, approvalBonus: 0, amenitiesEffect: 0, jobs: stabilityFromJobs, edicts: edictConditions.stability, planetModifiers: planetModifierConditions.stability, capital: capital.stability || 0, buildings: buildingStability, housingPenalty: 0, manual: manualConditions.stability, value: STABILITY_BASE };
  if (stability.applicable) {
    if (gestaltEmpire) {
      stability.amenitiesEffect = amenitiesEffect.effect;
    } else {
      stability.approval = Math.floor(happiness.value);
      const delta = stability.approval - 50;
      stability.approvalBonus = delta >= 0 ? Math.floor(0.6 * delta + 1e-9) : delta;
    }
    stability.housingPenalty = housingUsage > 0 ? (40 * Math.max(0, housingUsage - conditionsHousing)) / housingUsage : 0;
    stability.value = Math.max(0, Math.min(100, STABILITY_BASE + stability.approvalBonus + stability.amenitiesEffect + stability.jobs + stability.edicts + stability.civics + stability.planetModifiers + stability.capital + stability.buildings + stability.manual - stability.housingPenalty));
  }
  // P9.5: delincuencia por baja felicidad (wiki 4.5.2, Colony management: cada pop produce de 0 con 100 de felicidad a +2 con 0,
  // es decir 0,02 por pop y punto por debajo de 100). Gestalt: se llama desviación y, sin felicidad, no se modela la de los pops.
  // Solo se muestra: no cambia la estabilidad (GDD §9). Las reducciones de los empleos (agentes de la ley, educadores...) se
  // suman aparte con los empleos cubiertos; el total no baja de 0.
  const crimeFromHappiness = happiness.applicable ? pops * 0.02 * (100 - happiness.value) : 0;
  const crimeFromJobs = jobEffect("crime");
  const crimeFromEdicts = pops > 0 ? edictConditions.crime : 0;
  const crimeFromModifiers = pops > 0 ? planetModifierConditions.crime : 0;
  const crimeFromBranch = pops > 0 ? branchConditions.crime : 0;
  const crimeFromBuildings = pops > 0 ? buildingConditions.crime + (crimeFromHappiness * buildingPct.crimePct) / 100 : 0;
  // planet_crime_mult of the civics, read as a change of the crime the pops produce.
  const crimeFromCivics = civicEffectsOf("crimeMult").reduce((sum, effect) => sum + crimeFromHappiness * effect.value, 0);
  const crime = { fromBuildings: crimeFromBuildings, fromCivics: crimeFromCivics, gestalt: gestaltEmpire, fromHappiness: crimeFromHappiness, fromJobs: crimeFromJobs, fromEdicts: crimeFromEdicts, fromModifiers: crimeFromModifiers, fromBranch: crimeFromBranch, total: Math.max(0, crimeFromHappiness + crimeFromJobs + crimeFromEdicts + crimeFromCivics + crimeFromBuildings + crimeFromModifiers + crimeFromBranch) };
  const conditions = {
    happiness,
    stability,
    crime,
    amenitiesEffect,
    pops,
    automatedPops,
    crimeScaled: civicEffectsOf("crimeEfficiency").length > 0 && !knownCrime,
    // Values entered by hand that the current civics and buildings use.
    civicInputs: [civicEffectsOf("habitabilityEfficiency").length && "habitability", imperialCult && "rulerLevel", activeBuildings.some((building) => building.perBlocker) && "naturalBlockers"].filter(Boolean),
    buildingStats,
    housingProvided: conditionsHousing,
    housingUsage,
    housingUsagePct,
    housingMissing: Math.max(0, housingUsage - conditionsHousing),
    amenitiesFromBuildings,
    amenitiesFromJobs,
    amenitiesProvided,
    amenitiesLost: AMENITIES_LOST,
    amenitiesUsage,
    amenitiesAvailable,
    civilians: civilianPops,
    neuralChips: neuralChipPops,
    lathe: isLatheLayout(),
    civilianI18nKey: civilianDef.i18nKey,
    strataPops,
    livingStandardId: livingStandard.id
  };

  // P9.4: efecto de la estabilidad (GDD §6), paso propio 4a. +0,6 % por punto por encima de 50 y −1 % por punto por debajo,
  // solo sobre los recursos que producen los empleos (tras los pasos 1–4). No afecta a los servicios (son un modificador) ni a
  // los modificadores planetarios. Se usa el valor de estabilidad sin redondear. Va antes de la conversión de comercio, así
  // que el comercio de los empleos se convierte ya con el efecto aplicado.
  const stabilityFraction = stability.applicable
    ? (stability.value >= 50 ? 0.006 * (stability.value - 50) : -0.01 * (50 - stability.value))
    : 0;
  if (stabilityFraction) {
    pushModifier({ kind: "stability", id: "stability" }, "stabilityEffect", {}, stabilityFraction);
    Object.keys(jobProduced).forEach((resourceId) => {
      if (resourceId === "amenities") return;
      const amount = jobProduced[resourceId] * stabilityFraction;
      if (Math.abs(amount) < 1e-12) return;
      // Cambia lo producido (no es un coste): se suma a producidos y netos, como la conversión de comercio.
      producedTotals[resourceId] = (producedTotals[resourceId] || 0) + amount;
      resourceTotals[resourceId] = (resourceTotals[resourceId] || 0) + amount;
      recordBreakdown(resourceId, "stabilityEffect", amount);
      jobProduced[resourceId] += amount;
    });
  }
  conditions.stabilityEffect = stabilityFraction;

  // Conversión de comercio (P16.7 = P8.5): el comercio que producen los empleos (tras la eficacia y antes de los multiplicadores
  // porcentuales del imperio) se reparte según las tasas de cambio de la política comercial. La parte no conservada sale de
  // producidos/netos y cada recurso destino recibe su parte (que después recibe los multiplicadores como cualquier producción).
  let tradeConversion = null;
  const tradeFromJobs = jobProduced.trade || 0;
  // P19.3: branch office value (info only): the owner gains a share of the colony's trade, read here as the trade the jobs
  // and civilians produce before the trade conversion (assumption, GDD §5.2). Never charged to this planet.
  const branchValueInfo = branchOffice.present && !branchHostBlock()
    ? { trade: tradeFromJobs, illegal: branchOffice.illegal, value: branchOffice.illegal ? null : tradeFromJobs * BRANCH_OFFICE_VALUE.legal,
      min: tradeFromJobs * BRANCH_OFFICE_VALUE.illegal.min, max: tradeFromJobs * BRANCH_OFFICE_VALUE.illegal.max, buildings: branchBuildings.map((building) => building.id) }
    : null;
  if (tradePolicy && tradeFromJobs > 0) {
    const kept = tradePolicy.rates.trade ?? 0;
    const lost = tradeFromJobs * (1 - kept);
    if (Math.abs(lost) > 1e-9) {
      producedTotals.trade = (producedTotals.trade || 0) - lost;
      resourceTotals.trade = (resourceTotals.trade || 0) - lost;
      recordBreakdown("trade", "tradeConversion", -lost);
    }
    Object.entries(tradePolicy.rates).forEach(([resourceId, rate]) => {
      if (resourceId === "trade" || !rate) return;
      addSignedResource(resourceId, tradeFromJobs * rate, "tradeConversion");
    });
    tradeConversion = { optionId: tradePolicy.optionId, rates: tradePolicy.rates, amount: tradeFromJobs };
  }

  // P10.8: flat output of the active blockers (Blazing Scourge, Nanite Harvest Basin...); their amenities are counted before the conditions.
  activeBlockers().forEach((blocker) => {
    Object.entries(blocker.flat || {}).forEach(([resourceId, amount]) => {
      addSignedResource(resourceId, amount, "blockers");
      pushModifier({ kind: "blocker", id: blocker.id }, "flat", { resource: resourceId }, amount);
    });
  });

  // Bonos planos de la designación planetaria a servicios/vivienda/unidad.
  if (designation) {
    Object.entries(designation.flat).forEach(([key, amount]) => {
      if (key === "housing") {
        housing += amount;
        if (amount) housingSources.push({ kind: "designation", amount });
      } else {
        addSignedResource(key, amount, "designation");
        if (key === "amenities" && amount) amenitySources.push({ kind: "designation", amount });
      }
    });
  }

  // Éticas y autoridad elegidas en la pestaña Imperio (ver empire-data.js):
  // multiplicadores a la producción positiva de un recurso y bonos planos.
  const empireResources = (category) => [...new Set([...modifierMap.values()].filter((modifier) => modifier.category === category).map((modifier) => modifier.resource))];
  empireResources("resourceMult").forEach((resourceId) => {
    const produced = producedTotals[resourceId] || 0;
    const fraction = combineFraction(stacking.resourceMult, modifierValues("resourceMult", { resource: resourceId }));
    if (produced > 0) addSignedResource(resourceId, produced * fraction, "empireMult");
  });
  // P8.4: los bonos planos mensuales de éticas/autoridad son ingresos del imperio, no producción de este planeta:
  // se calculan aparte y NO entran en producidos/consumidos/netos del planeta.
  const externalTotals = {};
  empireResources("resourceFlat").forEach((resourceId) => {
    const amount = combineFraction(stacking.resourceFlat, modifierValues("resourceFlat", { resource: resourceId }));
    if (amount) externalTotals[resourceId] = amount;
  });

  // Servicios totales = capital + edificios + empleos (+ designación): es lo que muestra la cabecera.
  amenityBuildings.forEach((entry, id) => amenitySources.splice(1, 0, { kind: "building", id, count: entry.count, amount: entry.amount }));
  const amenitiesTotal = amenities + (resourceTotals.amenities || 0);

  const inconsistencies = checkTotalsConsistency(resourceTotals, producedTotals, consumedTotals, breakdown);

  return { jobCapacities, jobSwaps: { resolved: resolvedSwaps, applied: appliedSwaps, context: swapCtx, baseJobIds: preSwapJobIds }, jobUnitOutputs, resourceTotals, producedTotals, consumedTotals, breakdown, inconsistencies, conditions, tradeConversion, branchOffice: branchValueInfo, externalTotals, modifiers: [...modifierMap.values()], housing, housingSources, amenities, amenitiesTotal, amenitySources };
}

/**
 * P8.7: comprobación interna de coherencia. Para cada recurso, producidos + consumidos y la suma de las líneas del
 * desglose (bruto − costes) deben dar el neto de la columna "Netos". Devuelve la lista de recursos que no cuadran
 * ({ resourceId, net, produced, consumed, breakdownSum }); vacía si todo cuadra.
 */
const CONSISTENCY_TOLERANCE = 0.001;
/** Servicios que se pierden siempre en cada colonia por ineficiencias (wiki 4.5.2, Colony management). */
const AMENITIES_LOST = 5;
const HAPPINESS_BASE = 50;
const STABILITY_BASE = 50;
function checkTotalsConsistency(resourceTotals, producedTotals, consumedTotals, breakdown) {
  const ids = new Set([...Object.keys(resourceTotals), ...Object.keys(producedTotals), ...Object.keys(consumedTotals), ...Object.keys(breakdown)]);
  const problems = [];
  ids.forEach((resourceId) => {
    const net = resourceTotals[resourceId] || 0;
    const produced = producedTotals[resourceId] || 0;
    const consumed = consumedTotals[resourceId] || 0;
    const breakdownSum = Object.values(breakdown[resourceId] || {}).reduce((sum, amount) => sum + amount, 0);
    if (Math.abs(produced + consumed - net) > CONSISTENCY_TOLERANCE || Math.abs(breakdownSum - net) > CONSISTENCY_TOLERANCE) {
      problems.push({ resourceId, net, produced, consumed, breakdownSum });
    }
  });
  return problems;
}

/**
 * Sincroniza jobAssignments contra la capacidad actual de cada empleo.
 * Por defecto (empleo nuevo, o su valor coincidía con el máximo anterior)
 * el slider salta al nuevo máximo al añadir/quitar edificios. Si el valor
 * ya era distinto del máximo anterior, se respeta (solo se recorta hacia
 * abajo si ahora supera la nueva capacidad, reducida por ejemplo al
 * demoler un edificio).
 */
function syncJobAssignments(jobCapacities) {
  Object.entries(jobCapacities).forEach(([jobId, capacity]) => {
    const previousCapacity = jobCapacityMemo[jobId];
    const current = jobAssignments[jobId];
    if (current === undefined || (previousCapacity !== undefined && current === previousCapacity)) {
      jobAssignments[jobId] = capacity;
    } else if (current > capacity) {
      jobAssignments[jobId] = capacity;
    }
    jobCapacityMemo[jobId] = capacity;
  });

  Object.keys(jobAssignments).forEach((jobId) => {
    if (!(jobId in jobCapacities)) {
      delete jobAssignments[jobId];
      delete jobCapacityMemo[jobId];
    }
  });
}
