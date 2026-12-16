"""Combat data sets of T5201 (armies, bombardment stances, war goals, casus belli, starbases,
premade ship designs and the fleet modifiers of commander traits) on the fixture game folder."""
import unittest
from helpers import TempGame, by_id
import extract_combat


class Combat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TempGame() as t:
            cls.sets = {ds.name: ds for ds in extract_combat.extract(t.game)}

    def items(self, name):
        return by_id(self.sets[name])

    def test_armies(self):
        a = self.items("armies")["test_assault_army"]
        self.assertEqual((a["name"], a["damage"], a["health"], a["collateral_damage"], a["time"]),
                         ("Test Assault Army", 1.5, 1.25, 0.5, 90))
        self.assertEqual((a["cost"], a["upkeep"], a["prerequisites"]), ({"minerals": 100}, {"energy": 1}, ["tech_test"]))
        self.assertTrue(self.items("armies")["test_defense_army"]["defensive"])

    def test_bombardment_stance(self):
        s = self.items("bombardment_stances")["test_selective"]
        self.assertEqual((s["name"], s["planet_damage"], s["army_damage"], s["kill_pop_chance"], s["kill_pop_amount"]),
                         ("Test Selective", 0.5, 1.0, 0.25, {"min": 0, "max": 200}))

    def test_war_goals_and_casus_belli(self):
        goals = self.items("war_goals")
        self.assertNotIn("wg_example_only", goals)  # wg_example.txt only documents the format
        g = goals["wg_test_conquest"]
        self.assertEqual((g["name"], g["casus_belli"], g["surrender_acceptance"], g["threat_multiplier"]),
                         ("Test Conquer", "cb_test_claim", -25, 0.75))
        c = goals["wg_test_cleansing"]
        self.assertEqual((c["total_war"], c["set_defender_wargoal"]), (True, "wg_test_conquest"))
        self.assertEqual(self.items("casus_belli")["cb_test_claim"]["name"], "Test Claim")

    def test_starbases(self):
        level = self.items("starbase_levels")["starbase_level_test_port"]
        self.assertEqual((level["next_level"], level["module_slots"], level["building_slots"]),
                         ("starbase_level_test_hold", 2, 1))
        modules = self.items("starbase_modules")
        self.assertNotIn("inline_script", modules)
        m = modules["test_gun_battery"]
        self.assertEqual((m["name"], m["cost"], m["station_modifier"]),
                         ("Test Gun Battery", {"alloys": 50}, {"starbase_defense_platform_capacity_add": 1}))

    def test_designs_keep_every_design(self):
        designs = self.items("ship_designs")
        first, second = designs["NAME_Test_Crisis_Hunter"], designs["NAME_Test_Crisis_Hunter@2"]
        self.assertEqual((first["name"], first["ship_size"]), ("Test Hunter", "test_hull"))
        self.assertEqual(first["components"], {"TEST_LASER": 2, "TEST_ARMOR": 1, "TEST_THRUSTER": 1})
        self.assertEqual(second["components"], {"TEST_MISSILE": 1})

    def test_fleet_traits(self):
        traits = self.items("fleet_traits")
        t = traits["leader_trait_test_gunner"]
        self.assertEqual((t["name"], t["fleet_modifier"], t["councilor_modifier"], t["dlc"]),
                         ("Test Gunner", {"ship_fire_rate_mult": 0.1}, {"ship_weapon_damage": 0.05}, ["Test DLC"]))
        self.assertNotIn("leader_trait_test_quiet", traits)  # no fleet or army modifier


if __name__ == "__main__":
    unittest.main()
