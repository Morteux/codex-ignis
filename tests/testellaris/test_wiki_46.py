"""Questions from the 4.6 copy of the wiki in the 4.6.0 bank (T5202): all there, citing that copy,
and the figures they take from the 4.6.0 data checked again against it."""
import os
import unittest

from bank_case import BankCase
import question_bank as qb
import wiki_46


class Wiki46(BankCase):
    ruleset = "stellaris-pc-4.6.0"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.by_id = {q["id"]: q for q in cls.bank["questions"]}

    def item(self, set_name, item_id):
        return self.d.by_id(set_name)[item_id]

    def test_every_question_is_in_the_bank_as_written(self):
        self.assertGreaterEqual(len(wiki_46.QUESTIONS), 50)
        self.assertEqual(len({q["id"] for q in wiki_46.QUESTIONS}), len(wiki_46.QUESTIONS))
        for q in wiki_46.QUESTIONS:
            self.assertEqual(self.by_id.get(q["id"]), q, q["id"])
            self.assertEqual(q["source"]["version"], "4.6")
        ours = {q["id"] for q in wiki_46.QUESTIONS}
        self.assertEqual({q["id"] for q in self.bank["questions"] if qb.is_wiki(q) and qb.wiki_version(q["source"]) == "4.6"}, ours)

    def test_valid_against_the_4_6_copy(self):
        if not os.path.isdir(qb.wiki_copy_dir("4.6")):
            self.skipTest("no local 4.6 copy of the wiki")
        b = {"rulesetId": self.ruleset, "count": len(wiki_46.QUESTIONS), "questions": wiki_46.QUESTIONS}
        self.assertEqual(qb.validate(b, qb.dlc_names(self.ruleset), qb.WIKI_DIR), [])

    def test_every_category_and_tier(self):
        for cat in qb.CATEGORIES:
            self.assertTrue(any(q["category"] == cat for q in wiki_46.QUESTIONS), cat)
        for tier in qb.TIERS:
            self.assertTrue(any(q["tier"] == tier for q in wiki_46.QUESTIONS), tier)
        positions = [sum(1 for q in wiki_46.QUESTIONS if q["correct"] == p) for p in range(4)]
        self.assertTrue(all(positions), positions)

    def test_cited_items_exist_in_their_files(self):
        files = {}
        for name in self.d.manifest["sets"]:
            if os.path.exists(f"{self.d.folder}/{name}.json"):
                for x in self.d.items(name):
                    if isinstance(x, dict) and "file" in x:
                        files.setdefault(x["id"], set()).add(x["file"])
                        for option in x.get("options") or []:  # policy options live in their policy's file
                            files.setdefault(option["id"], set()).add(x["file"])
        for q in wiki_46.QUESTIONS:
            if "key" in q["source"]:
                self.assertIn(q["source"]["file"], files.get(q["source"]["key"], set()), q["id"])

    def test_figures_from_the_data(self):
        no_retreat = {o["id"]: o for o in self.item("policies", "war_doctrine")["options"]}
        self.assertEqual(no_retreat["no_retreat_doctrine"]["modifier"]["ship_disengage_chance_reduction"], 1)
        self.assertEqual(no_retreat["no_retreat_doctrine"]["modifier"]["ship_emergency_ftl_min_days_mult"], 0.5)
        self.assertEqual(no_retreat["hit_and_run_doctrine"]["modifier"]["ship_emergency_ftl_mult"], -0.25)
        self.assertEqual(self.item("ship_components", "PSI_JUMP_DRIVE_1")["ship_modifier"]["ship_disengage_opportunities_add"], 2)
        self.assertEqual(self.item("ship_sizes", "starbase_citadel")["max_hitpoints"], 80000)
        self.assertEqual(self.item("ship_sizes", "starbase_outpost")["max_hitpoints"], 5000)
        self.assertEqual(self.item("civics", "civic_hive_devouring_swarm")["modifier"]["ship_hull_mult"], 0.25)
        self.assertEqual(self.item("civics", "civic_fanatic_purifiers")["modifier"]["country_naval_cap_mult"], 0.33)
        self.assertEqual(self.item("civics", "civic_nationalistic_zeal")["modifier"]["country_war_exhaustion_mult"], -0.2)
        self.assertEqual(self.item("civics", "civic_private_military_companies")["modifier"]["army_starting_experience_add"], 100)
        self.assertEqual(self.item("edicts", "motes_armor")["modifier"]["ship_armor_mult"], 0.25)
        self.assertEqual(self.item("edicts", "shield_gases")["modifier"]["ship_shield_mult"], 0.25)
        self.assertEqual(self.item("edicts", "fleet_supremacy")["modifier"]["ship_starting_experience_add"], 100)
        self.assertEqual(self.item("ascension_perks", "ap_defender_of_the_galaxy")["modifier"]["damage_vs_country_type_swarm_mult"], 0.5)
        self.assertEqual(self.item("ascension_perks", "ap_colossus")["modifier"]["country_war_exhaustion_mult"], -0.15)
        self.assertEqual(self.item("traditions", "tr_unyielding_never_surrender")["modifier"]["country_war_exhaustion_mult"], -0.25)
        self.assertEqual(self.item("traditions", "tr_supremacy_fleet_logistical_corps")["modifier"]["country_naval_cap_mult"], 0.2)
        self.assertEqual(self.item("menace_perks", "menp_relentless_aggression")["modifier"]["country_war_exhaustion_mult"], -0.75)
        self.assertEqual(self.item("static_modifiers", "crisis_studied")["modifier"]["damage_vs_country_type_swarm_mult"], 0.2)
        self.assertEqual([self.item("ship_sizes", f"starbase_deep_space_citadel_{n}")["max_hitpoints"] for n in (1, 2, 3)], [20000, 40000, 80000])
        self.assertNotIn("starbase_deep_space_citadel_4", self.d.by_id("ship_sizes"))
        station = self.item("ship_sizes", "mining_station")["resources"]
        self.assertEqual([(c.get("minerals"), c.get("food"), c.get("mult")) for c in station["cost"][:2]], [(100, None, None), (None, 100, 1.25)])
        self.assertEqual(station["upkeep"], [{"energy": 1}])
        self.assertEqual(self.item("ship_sizes", "research_station")["resources"]["cost"], station["cost"])
        self.assertEqual(self.item("technologies", "tech_deep_space_citadel")["prerequisites"], ["tech_starbase_3"])
        vigilance = self.item("ascension_perks", "ap_eternal_vigilance")["triggered_modifier"]
        self.assertEqual(vigilance[0]["modifier"], {"deep_space_citadel_limit_add": 1})
        stats = self.item("ship_components", "SMALL_MASS_DRIVER_1")["stats"]
        self.assertGreater(stats["shield_damage"], stats["armor_damage"])
        self.assertEqual(self.item("ship_components", "MISSILE_1")["stats"]["shield_penetration"], 1)

    def test_figures_of_the_other_articles(self):
        """T5203: what the questions of the other 4.6-only articles take from the 4.6.0 data."""
        sizes = {k: self.item("ship_sizes", k) for k in ("corvette", "destroyer", "cruiser", "battleship")}
        self.assertEqual([s["size_multiplier"] for s in sizes.values()], [5, 10, 20, 40])
        self.assertEqual(self.item("ship_sizes", "ember_cruiser")["resources"]["cost"], [{"entropy_crystals": 225}])
        self.assertEqual(self.item("ship_sizes", "offspring_corvette")["resources"]["upkeep"][0]["mult"], 2)
        cables = self.item("ship_components", "BOARDING_CABLES_MODULES")["ship_modifier"]
        self.assertEqual((cables["ship_steal_defeated_ship_chance"], cables["fleet_capture_defeated_leader_chance"]), (0.05, 0.005))
        plasma = self.item("ship_components", "SMALL_PLASMA_1")["stats"]
        self.assertEqual((plasma["shield_damage"], plasma["armor_damage"], plasma["hull_damage"]), (0.25, 2, 1.5))
        perdition = self.item("ship_components", "PERDITION_BEAM_TITAN")["stats"]
        self.assertEqual((perdition["shield_damage"], perdition["armor_damage"], perdition["hull_damage"]), (0.75, 1.5, 1.25))
        arc = self.item("ship_components", "ARC_EMITTER_1")["stats"]
        self.assertEqual((arc["shield_penetration"], arc["armor_penetration"], arc["accuracy"]), (1, 1, 1))
        self.assertEqual(self.item("ship_components", "SWARMER_MISSILE_1")["stats"]["cooldown"] * 2, self.item("ship_components", "MISSILE_1")["stats"]["cooldown"])
        pd, flak = self.item("ship_components", "POINT_DEFENCE_1")["stats"], self.item("ship_components", "FLAK_BATTERY_1")["stats"]
        self.assertGreater(pd["armor_damage"], flak["armor_damage"])
        self.assertLess(pd["tracking"], flak["tracking"])
        self.assertEqual(self.item("ascension_perks", "ap_archaeoengineers")["modifier"]["weapon_archaeotech_weapon_damage_mult"], 0.33)
        rubricator = self.item("relics", "r_rubricator")
        self.assertEqual(rubricator["passive"][0]["modifier"]["weapon_archaeotech_weapon_damage_mult"], 0.15)
        self.assertEqual(rubricator["activation_duration"], 3600)
        self.assertEqual(self.item("static_modifiers", "crystal_hunting_buff")["modifier"]["damage_vs_country_type_crystal_mult"], 0.33)
        self.assertEqual(self.item("static_modifiers", "drone_mining_techniques")["modifier"]["station_gatherers_minerals_produces_mult"], 0.1)
        habitat = self.item("megastructures", "habitat_central_complex")
        self.assertEqual([(c.get("influence"), c.get("alloys"), c.get("food"), c.get("mult")) for c in habitat["resources"]["cost"]],
                         [(200, None, None, None), (None, 1500, None, None), (None, 1500, None, 0.5), (None, None, 1500, 1.75)])
        self.assertEqual(habitat["build_time"], 1800)
        self.assertEqual(self.item("megastructures", "grand_archive_0")["upkeep"], {"energy": 10})
        self.assertEqual(self.item("megastructures", "galactic_halls_0_empty")["resources"]["cost"], [{"alloys": 2500, "unity": 5000, "influence": 500}])
        self.assertEqual(self.item("megastructures", "shroud_seal")["resources"]["cost"], [{"alloys": 500, "sr_zro": 100}])
        ring = self.item("ship_sizes", "orbital_ring_tier_1")
        self.assertEqual([(c.get("influence"), c.get("alloys")) for c in ring["resources"]["cost"][:2]], [(50, None), (None, 1000)])
        self.assertEqual(ring["base_buildtime"], 720)
        self.assertEqual(self.item("leader_traits", "leader_trait_meticulous")["modifier"]["ship_anomaly_generation_chance_mult"], 0.1)
        theory = self.item("leader_traits", "leader_trait_expertise_military_theory")["councilor_modifier"]
        self.assertEqual(theory["category_military_theory_research_speed_mult"], 0.15)
        self.assertEqual(self.item("leader_traits", "leader_trait_gale_speed")["councilor_modifier"]["ship_speed_mult"], 0.1)
        self.assertEqual(self.item("councilors", "councilor_executive_astrologist")["modifier"]["cycle_positive_effects_bonus_mult"], 0.13)
        self.assertEqual(self.item("councilors", "councilor_chief_medium")["modifier"]["cycle_negative_effects_bonus_mult"], -0.13)


if __name__ == "__main__":
    unittest.main()
