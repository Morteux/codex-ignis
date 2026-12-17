"""Combat questions of the 4.6.0 bank (T5201, topic `combat`): how many, where, and their facts
checked again against the extractor data."""
import unittest

from bank_case import BankCase
import q_combat
import question_bank as qb


class Combat460(BankCase):
    ruleset = "stellaris-pc-4.6.0"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # the generated ones (q_combat); the wiki 4.6 questions of the topic are tested in test_wiki_46
        cls.combat = [q for q in cls.bank["questions"] if q["topic"] == "combat" and not qb.is_wiki(q)]
        cls.comps = {}
        for c in cls.d.items("ship_components"):
            n = cls.d.label("ship_components", c["id"])
            if n and not c["hidden"]:
                cls.comps.setdefault(n["en"], []).append(c)

    def test_at_least_20_per_category_and_tier(self):
        """Owner 2026-12-04: about 400 questions, at least 20 per category and tier."""
        self.assertGreaterEqual(len(self.combat), 400)
        for cat in qb.CATEGORIES:
            for tier in qb.TIERS:
                n = sum(1 for q in self.combat if q["category"] == cat and q["tier"] == tier)
                self.assertGreaterEqual(n, 20, f"{cat} tier {tier}")
                self.assertLessEqual(n, q_combat.PER_CELL, f"{cat} tier {tier}")

    def test_categories_follow_the_templates(self):
        for q in self.combat:
            self.assertEqual(q["category"], q_combat.CATEGORY[q["id"].split(".")[1]], q["id"])

    def stats(self, name):
        """Stats of every visible component with that English name (all must agree)."""
        return [c["stats"] for c in self.comps[name]]

    def test_counter_weapons(self):
        """The right weapon has a bonus against the defence, the three others a malus (any component of that name)."""
        for template, field in (("counter_shields", "shield_damage"), ("counter_armor", "armor_damage")):
            for q in self.questions(template, 10):
                for i, name in enumerate(q["answers"]["en"]):
                    for s in self.stats(name):
                        if i == q["correct"]:
                            self.assertGreater(s[field], 1, (q["id"], name))
                        else:
                            self.assertLess(s[field], 1, (q["id"], name))

    def test_bypass_shields_and_point_defense(self):
        for q in self.questions("bypass_shields", 5):
            for i, name in enumerate(q["answers"]["en"]):
                for s in self.stats(name):
                    self.assertEqual(s["shield_penetration"], 1 if i == q["correct"] else 0, (q["id"], name))
        for q in self.questions("point_defense", 5):
            for i, name in enumerate(q["answers"]["en"]):
                for c in self.comps[name]:
                    self.assertEqual("weapon_type_point_defense" in c["tags"], i == q["correct"], (q["id"], name))

    def test_at_least_questions(self):
        """"At least N": only the right answer reaches the figure."""
        for template, field in (("longest_range", "range"), ("best_tracking", "tracking")):
            for q in self.questions(template, 10):
                c = self.d.by_id("ship_components")[self.key(q)]
                limit = c["stats"][field]
                for i, name in enumerate(q["answers"]["en"]):
                    for s in self.stats(name):
                        self.assertEqual(s[field] >= limit, i == q["correct"], (q["id"], name))

    def test_raises(self):
        """"Which X raises Y": the right item has the effect, the others never name it."""
        sets = {"civic_raises": "civics", "ethic_raises": "ethics", "trait_raises": "leader_traits",
                "tradition_raises": "traditions", "perk_raises": "ascension_perks", "edict_raises": "edicts"}
        for template, set_name in sets.items():
            items = {}
            for x in self.d.items(set_name):
                if self.d.label(set_name, x["id"]) and (template != "trait_raises" or x["leader_class"] == ["commander"]):
                    items[self.d.label(set_name, x["id"])["en"]] = x
            for q in self.questions(template, 1):
                group = q["id"].split(".")[-1]
                keys = q_combat.GROUPS[group][0]
                for i, name in enumerate(q["answers"]["en"]):
                    named = []
                    q_combat.walk_keys(items[name], named)
                    self.assertEqual(any(k in named for k in keys), i == q["correct"], (q["id"], name))

    def test_hull_figures(self):
        sizes = self.d.by_id("ship_sizes")
        field = {"hull_points": "max_hitpoints", "command_points": "fleet_slot_size", "hull_speed": "max_speed",
                 "hull_build_time": "base_buildtime"}
        for template, f in field.items():
            for q in self.questions(template, 3):
                self.assertEqual(float(self.correct(q)), sizes[self.key(q)][f], q["id"])


if __name__ == "__main__":
    unittest.main()
