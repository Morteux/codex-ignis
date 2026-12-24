"""The 4.6.2 bank (T6202): valid, a fresh generation, reviewed, and the 4.6.0 hand and wiki questions carried."""
import unittest

from bank_case import ROOT, BankCase
import generate_questions as gq
import question_bank as qb
import review_bank as rb
import rules as rl

RULESET = "stellaris-pc-4.6.2"
PREVIOUS = "stellaris-pc-4.6.0"
DATA = f"{ROOT}/data/generated/{RULESET}"


class Bank462Test(BankCase):
    ruleset = RULESET

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.report = rb.report(cls.bank)
        cls.carried, cls.dropped = gq.carried(cls.d, PREVIOUS)

    def test_valid(self):
        self.assertEqual(self.bank["rulesetId"], RULESET)
        self.assertEqual(qb.validate(self.bank, qb.dlc_names(RULESET)), [])

    def test_up_to_date(self):
        self.assertEqual(gq.generate(DATA, self.bank), self.bank,
                         "run python tools/testellaris/generate_questions.py --data data/generated/" + RULESET)

    def test_reviewed(self):
        self.assertEqual((self.report["duplicates"], self.report["ambiguous"]), ([], []))
        for tier in qb.TIERS:
            self.assertGreaterEqual(self.report["baseGameTiers"][tier], 25, f"tier {tier}")
        self.assertEqual(self.report["categoryBalance"], [])

    def test_saved_report_is_current(self):
        with open(rb.report_path(RULESET), encoding="utf-8") as f:
            self.assertEqual(f.read(), rb.dumps(self.report), "run python tools/testellaris/review_bank.py")

    def test_carried_questions(self):
        """Every 4.6.0 hand or wiki question is carried or dropped, never both; the carried ones are in
        the bank as they were; one that cites a changed item, or names one, is dropped."""
        old = {q["id"]: q for q in qb.load(qb.bank_path(PREVIOUS))["questions"]
               if q["id"].split(".")[1] in ("hand", qb.WIKI_TEMPLATE)}
        ids = {q["id"] for q in self.carried}
        self.assertEqual(ids | set(self.dropped), set(old))
        self.assertFalse(ids & set(self.dropped))
        self.assertGreater(len(ids), len(old) * 0.7)
        bank = {q["id"]: q for q in self.bank["questions"]}
        for q in self.carried:
            self.assertEqual(bank.get(q["id"]), old[q["id"]], q["id"])
        checked = gq.CARRY_CHECKED[RULESET]
        for qid in set(self.dropped) - set(checked.HOLDS) - set(checked.REWRITES):  # T6203: checked by hand
            self.assertNotIn(qid, bank)
        # Defender of the Galaxy (ascension perk) changed its `possible` in 4.6.2: the questions naming it wait
        self.assertIn("crises.wiki.amblevel_defender_of_the_galaxy_1", self.dropped)

    def test_checked_questions(self):
        """T6203: every question carried() drops is in the hand-checked list (HOLDS, REWRITES or DROPPED);
        with the list, HOLDS are in the bank as they were, REWRITES with their new fields, DROPPED not at all."""
        checked = gq.CARRY_CHECKED[RULESET]
        listed = set(checked.HOLDS) | set(checked.REWRITES) | set(checked.DROPPED)
        self.assertEqual(listed, set(self.dropped))
        self.assertEqual(len(listed), len(checked.HOLDS) + len(checked.REWRITES) + len(checked.DROPPED))
        old = {q["id"]: q for q in qb.load(qb.bank_path(PREVIOUS))["questions"]}
        bank = {q["id"]: q for q in self.bank["questions"]}
        for qid in checked.HOLDS:
            self.assertEqual(bank.get(qid), old[qid], qid)
        for qid, fields in checked.REWRITES.items():
            self.assertEqual(bank.get(qid), gq.rewritten(old[qid], fields), qid)
        for qid in checked.DROPPED:
            self.assertNotIn(qid, bank)
        q = bank["leaders.wiki.council_class_chief_hibernation_officer"]  # officials and scientists in 4.6.2
        self.assertEqual(q["answers"]["en"][q["correct"]], "Official or Scientist")
        carried, dropped = gq.carried(self.d, PREVIOUS, checked)
        self.assertEqual(dropped, [])
        self.assertEqual(len(carried), len(self.carried) + len(listed))

    def test_changed_names_skip_bookkeeping_sets(self):
        names = gq.changed_names(gq.Data(f"{ROOT}/data/generated/{PREVIOUS}"), self.d)
        self.assertIn("defender of the galaxy", names)
        self.assertNotIn("empire", names)  # economic category, changed in 4.6.2

    def test_authorities_read_at_empire_creation(self):
        """4.6.2 lets the egalitarian authorities take Shared Burden / Worker Cooperative with an active
        tenet: a game-time branch, so at empire creation the rules are the 4.6.0 ones."""
        old = rl.Empires(gq.Data(f"{ROOT}/data/generated/{PREVIOUS}")).authorities
        new = rl.Empires(self.d).authorities
        self.assertEqual(sorted(old), sorted(new))
        for key in old:
            self.assertEqual((old[key].need, old[key].ban, old[key].nomadic), (new[key].need, new[key].ban, new[key].nomadic), key)


if __name__ == "__main__":
    unittest.main()
