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


if __name__ == "__main__":
    unittest.main()
