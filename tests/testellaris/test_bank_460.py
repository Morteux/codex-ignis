"""The 4.6.0 bank (section 41, T4103 onwards): valid, a fresh generation, and reviewed."""
import unittest

from bank_case import ROOT, BankCase
import generate_questions as gq
import question_bank as qb
import review_bank as rb

RULESET = "stellaris-pc-4.6.0"
DATA = f"{ROOT}/data/generated/{RULESET}"


class Bank460Test(BankCase):
    ruleset = RULESET

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.report = rb.report(cls.bank)

    def test_valid(self):
        self.assertEqual(self.bank["rulesetId"], RULESET)
        self.assertEqual(qb.validate(self.bank, qb.dlc_names(RULESET)), [])

    def test_up_to_date_and_hand_questions_kept(self):
        self.assertEqual(gq.generate(DATA, self.bank), self.bank,
                         "run python tools/testellaris/generate_questions.py --data data/generated/" + RULESET)

    def test_reviewed(self):
        self.assertEqual((self.report["duplicates"], self.report["ambiguous"]), ([], []))
        for tier in qb.TIERS:
            self.assertGreaterEqual(self.report["baseGameTiers"][tier], 25, f"tier {tier}")

    def test_every_topic_and_categories_balanced(self):
        """T4110: every existing generator and the new topics run on 4.6.0, and the four categories
        are within the tolerance of their average overall and in every tier (GDD §5.4)."""
        topics = {q["topic"] for q in self.bank["questions"]}
        for topic in ("technology", "economy", "planets", "civics", "species", "ships", "megastructures",
                      "crises", "fallen_empires", "events"):
            self.assertIn(topic, topics)
        self.assertGreater(self.bank["count"], 4000)
        self.assertEqual(self.report["categoryBalance"], [])

    def test_wiki_copies_hold_on_460(self):
        wiki = [q for q in self.bank["questions"] if q["id"].split(".")[1] == qb.WIKI_TEMPLATE]
        self.assertGreater(len(wiki), 100)
        self.assertEqual(sorted(q["id"] for q in wiki), sorted(q["id"] for q in gq.wiki_copies(self.d, "stellaris-pc-4.5.4")))
        for q in wiki:
            self.assertTrue(q["source"].get("file") and q["source"].get("key"), q["id"])

    def test_saved_report_is_current(self):
        with open(rb.report_path(RULESET), encoding="utf-8") as f:
            self.assertEqual(f.read(), rb.dumps(self.report), "run python tools/testellaris/review_bank.py")

    def test_one_module_per_template(self):
        import importlib
        owner = {}
        for name in gq.MODULES + gq.MODULES_460:
            for template in importlib.import_module(name).CAPS:
                self.assertNotIn(template, owner, f"{template} in {name} and {owner.get(template)}")
                owner[template] = name

    def test_absolute_ethics_are_not_picks_of_a_new_empire(self):
        for q in self.bank["questions"]:
            if q["id"].split(".")[1] in ("ethic_points", "ethic_combination", "ethic_combination_illegal",
                                         "ethic_authority", "authority_ethic", "ethic_opposite"):
                self.assertNotIn("Absolute", " ".join(q["answers"]["en"]) + q["text"]["en"], q["id"])


if __name__ == "__main__":
    unittest.main()
