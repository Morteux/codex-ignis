"""The questions of the 4.6.0 bank that carried() does not carry to 4.6.2, checked by hand (T6203).

generate_questions.carried already carries the hand and wiki questions whose cited data item did not
change and those that name nothing that changed. The other 121 were checked one by one against
data/generated/stellaris-pc-4.6.2/, reports/stellaris-pc-4.6.2/versions.md and, for what the extractor
does not read (defines, scripted variables, game rules, events), the installed 4.6.2 game. Most only
name a changed item in passing: the ascension perk Defender of the Galaxy (its Nomads copy now needs no
Galactic Emperor) shares its name with the ambition, the authorities only changed which ethics and civics
allow them, and jobs such as Scientist, Engineer, Trader or Civilian only gained ideology reach. HOLDS
are carried as they are, REWRITES with the given fields replaced (generate_questions.rewritten) and
DROPPED are not carried (with the reason).
"""


def _t(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


HOLDS = (
    "artifacts.wiki.artifacts_origin", "artifacts.wiki.artifacts_reverse", "astral.wiki.astral_scars_start",
    "combat.wiki.aliens_ghost_ship", "combat.wiki.armageddon_tomb", "combat.wiki.dreadnought_repair",
    "combat.wiki.guardian_ai_power", "combat.wiki.guardian_skull", "combat.wiki.hit_and_run_ftl",
    "combat.wiki.low_health_target", "combat.wiki.no_retreat_cooldown", "combat.wiki.no_retreat_doctrine",
    "combat.wiki.opus_sentinel", "combat.wiki.reanimated_naval_cap", "combat.wiki.reanimators_guardian",
    "combat.wiki.util_boarding_origin", "crises.wiki.amblevel_defender_of_the_galaxy_1",
    "crises.wiki.amblevel_defender_of_the_galaxy_2", "crises.wiki.amblevel_defender_of_the_galaxy_3",
    "crises.wiki.amblevel_defender_of_the_galaxy_4", "crises.wiki.amblevel_defender_of_the_galaxy_5",
    "crises.wiki.ambperk_accelerated_field_trials", "crises.wiki.ambperk_advanced_harvesting",
    "crises.wiki.ambperk_antibaryonic_advances", "crises.wiki.ambperk_base_breaker",
    "crises.wiki.ambperk_comrades_in_arms", "crises.wiki.ambperk_coronal_venting",
    "crises.wiki.ambperk_critical_mass", "crises.wiki.ambperk_cyclopean_hatcheries",
    "crises.wiki.ambperk_death_from_above", "crises.wiki.ambperk_defiance", "crises.wiki.ambperk_dutiful_fervor",
    "crises.wiki.ambperk_easily_replaced", "crises.wiki.ambperk_engulfing_flames",
    "crises.wiki.ambperk_eternal_expansion", "crises.wiki.ambperk_faster_growth_cycles",
    "crises.wiki.ambperk_forced_ignition", "crises.wiki.ambperk_gravitational_tools",
    "crises.wiki.ambperk_harder_chitin", "crises.wiki.ambperk_harmonized_strategy",
    "crises.wiki.ambperk_infused_ammunition", "crises.wiki.ambperk_inspired_orators",
    "crises.wiki.ambperk_intimidation", "crises.wiki.ambperk_misconfigured_thrusters",
    "crises.wiki.ambperk_noble_hearts", "crises.wiki.ambperk_non_baryonic_energy",
    "crises.wiki.ambperk_political_leaders", "crises.wiki.ambperk_radiant_ambitions",
    "crises.wiki.ambperk_relentless_aggression", "crises.wiki.ambperk_stalwart_allies",
    "crises.wiki.ambperk_supersized_crops", "crises.wiki.ambperk_targeted_severing",
    "crises.wiki.ambperk_transversal_enquiries", "crises.wiki.ambperk_undertaker", "crises.wiki.ambperk_wetware",
    "crises.wiki.basic_ambition_cosmogenesis", "crises.wiki.basic_ambition_galaxy",
    "crises.wiki.basic_ambition_nemesis", "crises.wiki.behemoth_guardian", "crises.wiki.behemoth_king",
    "crises.wiki.civilian_no_tempest", "crises.wiki.cosmo_fallen", "crises.wiki.defender_custodian",
    "crises.wiki.defender_opinion", "crises.wiki.defender_resource", "crises.wiki.defender_victory",
    "economy.wiki.gal_market_members", "events.wiki.archaeology_die", "events.wiki.msi_debt",
    "government.wiki.elections_democratic", "government.wiki.elections_imperial",
    "government.wiki.elections_oligarchic", "government.wiki.gc_imperium_civic", "government.wiki.spy_network_envoy",
    "leaders.wiki.council_civic_chief_hibernation_officer", "leaders.wiki.council_civic_director_of_cryonics",
    "leaders.wiki.council_civic_general_secretary_of_unions", "leaders.wiki.council_civic_head_arbiter",
    "leaders.wiki.council_civic_pyromanic_priest", "leaders.wiki.council_civic_thermal_engineer",
    "leaders.wiki.council_civic_watcher_of_the_imperium", "leaders.wiki.council_class_divine_conduit",
    "leaders.wiki.council_class_pyromanic_priest", "leaders.wiki.effective_oligarchy", "leaders.wiki.external_pool",
    "leaders.wiki.leader_immortal_trait", "leaders.wiki.leader_ruler_dismiss", "leaders.wiki.veteran_ambassador",
    "leaders.wiki.veteran_analyst", "leaders.wiki.veteran_commissioner", "leaders.wiki.veteran_delegate",
    "leaders.wiki.veteran_explorer", "leaders.wiki.veteran_general", "leaders.wiki.veteran_scholar",
    "megastructures.wiki.arkship_military", "origins.wiki.tale_shattered_ring", "planets.wiki.earth_sahara",
    "planets.wiki.engineer_stars", "planets.wiki.initial_colony", "planets.wiki.physicist_star",
    "ships.wiki.bombard_selective", "ships.wiki.preference_shield", "shroud.wiki.ap_attune_defender_of_the_galaxy",
    "shroud.wiki.covenant_attunement", "shroud.wiki.divine_sovereign_ethics", "subjects.wiki.fiefdom_breakup",
    "traditions.wiki.ap_rank_defender_of_the_galaxy", "traditions.wiki.need_corporate",
    "traditions.wiki.perkfx_defender_of_the_galaxy", "traditions.wiki.perkfx_enigmatic_engineering",
    "traditions.wiki.perkfx_galactic_weather_control", "traditions.wiki.perkfx_hive_worlds",
    "traditions.wiki.perkfx_imperial_prerogative", "traditions.wiki.perkfx_interstellar_dominion",
    "traditions.wiki.perkfx_one_vision", "traditions.wiki.perkfx_universal_transactions",
    "traditions.wiki.perkfx_world_shaper", "traditions.wiki.perkfx_xeno_compatibility",
    "traditions.wiki.tree_optimized_neurology",
)

# Fields that replace those of the 4.6.0 question ("correct" is the index of the new right answer)
REWRITES = {
    # 4.6.2: councilor_corporate_deep_sleep takes officials and scientists (leader_class)
    "leaders.wiki.council_class_chief_hibernation_officer": {
        "answers": {3: _t("Oficial o científico", "Official or Scientist", "役人または科学者")},
        "correct": 3,
        "explanation": _t(
            "Desde 4.6.2, Oficial jefe de hibernación admite líderes de clase Oficial o Científico.",
            "Since 4.6.2, Chief Hibernation Officer accepts Official and Scientist leaders.",
            "4.6.2以降、「主任冬眠担当官」には役人と科学者が就けます。"),
    },
    # 4.6.2: empires with bio-ships pay half the alloys and also food (galactic_halls_0_* resources)
    "megastructures.wiki.galactic_hall_cost": {
        "text": _t(
            "Además de 500 de influencia y 2500 aleaciones (sin naves biológicas), ¿cuánta unidad cuesta un Salón galáctico?",
            "Besides 500 influence and 2,500 alloys (without bio-ships), how much unity does a Galactic Hall cost?",
            "影響力500と合金2,500（生体艦を使わない場合）に加えて、銀河殿堂にかかる統合力は？"),
        "explanation": _t(
            "5000; además el imperio tiene que haber adoptado una ideología, cuyo nombre toma el salón. Con naves biológicas paga la mitad de aleaciones y también comida.",
            "5,000; the empire must also have adopted an ideology, whose name the hall takes. With bio-ships it pays half the alloys and also food.",
            "5,000です。さらにイデオロギーを採用している必要があり、殿堂はその名を冠します。生体艦の国家は合金が半分になり、食料も支払います。"),
    },
}

DROPPED = {}
