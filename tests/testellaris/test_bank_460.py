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

    def test_absolute_ethics_are_not_picks_of_a_new_empire(self):
        for q in self.bank["questions"]:
            if q["id"].split(".")[1] in ("ethic_points", "ethic_combination", "ethic_combination_illegal",
                                         "ethic_authority", "authority_ethic", "ethic_opposite"):
                self.assertNotIn("Absolute", " ".join(q["answers"]["en"]) + q["text"]["en"], q["id"])


if __name__ == "__main__":
    unittest.main()
