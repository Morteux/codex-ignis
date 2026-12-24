/**
 * Why each dangerous technology is dangerous (T5701), read by hand from the game files of each data version.
 *
 * Only the newest data version has it (owner, 2026-12-24: always the newest available game files), so the
 * older data versions show no reasons. Each reason has:
 * - `text`: the i18n key of its sentence (js/i18n-tech-tree.js, js/ui-texts/<code>.js), with `{name}` placeholders;
 * - `names`: {placeholder: "gn:dangerNames/<localisation key>"}, official game names from js/game-names/<lang>.js
 *   (tools/extract/build_game_names.py reads these keys from the game folder);
 * - `sources`: the game files and the event / trigger ids that say it.
 * `unexplained` lists the dangerous technologies whose files say nothing about why (a task for the owner, T5702).
 */

const reasons462 = {
  machineUprising: {
    text: "techTreeDangerMachineUprising",
    names: {
      uprising: "gn:dangerNames/concept_machine_uprising",
      situation: "gn:dangerNames/situation_machine_uprising",
      gestalt: "gn:dangerNames/ethic_gestalt_consciousness",
      aiPolicy: "gn:dangerNames/policy_artificial_intelligence_policy",
      citizenRights: "gn:dangerNames/ai_full_rights",
      robotPolicy: "gn:dangerNames/policy_robot_pop_policy",
      outlawed: "gn:dangerNames/robot_pops_outlawed",
    },
    sources: ["common/on_actions/00_on_actions.txt · on_decade_pulse", "events/synthetic_dawn_events.txt · syndaw.400, syndaw.401, syndaw.500"],
  },
  contingencySynths: {
    text: "techTreeDangerContingencySynths",
    names: { contingency: "gn:dangerNames/NAME_Contingency", mechanical: "gn:dangerNames/trait_mechanical" },
    sources: ["events/crisis_events_3.txt · crisis.2006, crisis.2007"],
  },
  fallenEmpireRobotTask: {
    text: "techTreeDangerFallenEmpireRobotTask",
    names: {
      fallenEmpire: "gn:dangerNames/concept_fallen_empire",
      citizenRights: "gn:dangerNames/ai_full_rights",
      servitude: "gn:dangerNames/ai_servitude",
    },
    sources: ["events/fallen_empire_tasks_events.txt · fallen_empires_tasks.20"],
  },
  fallenEmpireOpinion: {
    text: "techTreeDangerFallenEmpireOpinion",
    names: {
      fallenEmpire: "gn:dangerNames/concept_fallen_empire",
      opinion: "gn:dangerNames/opinion_fallen_wannabe",
      scion: "gn:dangerNames/origin_scion",
    },
    sources: ["common/on_actions/00_on_actions.txt · on_tech_increased",
      "common/scripted_triggers/02_scripted_triggers_machine_age.txt · just_researched_fe_tech",
      "events/machine_age_crisis_events.txt · crisis.7275, crisis.7280",
      "common/opinion_modifiers/00_opinion_modifiers.txt · opinion_fallen_wannabe"],
  },
  crisisEarlyStart: {
    text: "techTreeDangerCrisisEarlyStart",
    names: { crisis: "gn:dangerNames/CRISIS_FACTOR" },
    sources: ["common/on_actions/00_on_actions.txt · on_five_year_pulse", "events/crisis_trigger_events.txt · crisis_trigger.1"],
  },
  lGateOpening: {
    text: "techTreeDangerLGateOpening",
    names: {
      lGate: "gn:dangerNames/concept_l_gate",
      project: "gn:dangerNames/LCLUSTER_PROJECT",
      tempest: "gn:dangerNames/NAME_Gray_Goo",
      dragons: "gn:dangerNames/NAME_Spawning_Dragons",
      dessanu: "gn:dangerNames/NAME_Dessanu_Consonance",
    },
    sources: ["events/distant_stars_events_3.txt · distar.10903, distar.10950, distar.10951", "events/gray_goo_events.txt · graygoo.1, graygoo.100"],
  },
  lClusterClue: {
    text: "techTreeDangerLClusterClue",
    names: { lGates: "gn:dangerNames/concept_l_gates", activation: "gn:dangerNames/tech_lgate_activation" },
    sources: ["events/distant_stars_events_3.txt · distar.12000, distar.10904"],
  },
  cosmogenesisThesis: {
    text: "techTreeDangerCosmogenesisThesis",
    names: { cosmogenesis: "gn:dangerNames/ap_cosmogenesis" },
    sources: ["events/machine_age_crisis_events.txt · crisis.7200"],
  },
};

const FE_TECHS = ["affluence", "nourishment", "fabricator", "singularity", "forge", "dome", "fortress", "administration",
  "assembly", "clinic", "security", "market", "silo", "entertainment", "lab", "mine"].flatMap((name) => ["tech_fe_" + name + "_1", "tech_fe_" + name + "_2"]);
const FE_OPINION_TECHS = ["tech_dark_matter_deflector", "tech_dark_matter_power_core", "tech_dark_matter_propulsion", "tech_cloaking_dark_matter",
  ...FE_TECHS, "tech_cosmogenesis_escort", "tech_cosmogenesis_battlecruiser", "tech_cosmogenesis_FE_titan", "tech_cosmogenesis_mauler", "tech_cosmogenesis_weaver",
  "tech_cosmogenesis_harbinger", "tech_cosmogenesis_stinger"];

const techs462 = {
  tech_synthetic_workers: ["machineUprising", "contingencySynths", "fallenEmpireRobotTask"],
  tech_combat_computers_3: ["machineUprising"],
  tech_jump_drive_1: ["crisisEarlyStart"],
  tech_psi_jump_drive_1: ["crisisEarlyStart"],
  tech_lgate_activation: ["lGateOpening"],
  tech_repeatable_lcluster_clue: ["lClusterClue"],
  tech_cosmogenesis_thesis: ["cosmogenesisThesis"],
  ...Object.fromEntries(FE_OPINION_TECHS.map((id) => [id, ["fallenEmpireOpinion"]])),
};

export const TECH_DANGERS = {
  "stellaris-pc-4.6.2": { reasons: reasons462, techs: techs462, unexplained: ["tech_akx_worm_3", "tech_existential_campaigns"] },
};

/** The reasons of a technology in a data version: [] when its files say nothing, null when that version has no reasons. */
export function techDangerReasons(rulesetId, techId) {
  const version = TECH_DANGERS[rulesetId];
  if (!version) return null;
  return (version.techs[techId] || []).map((id) => ({ id, ...version.reasons[id] }));
}
