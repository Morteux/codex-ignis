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
        """T4110: the wiki questions whose cited data did not change; T4408: plus the checked list."""
        checked = gq.WIKI_CHECKED[RULESET]
        wiki = {q["id"]: q for q in self.bank["questions"]
                if q["id"].split(".")[1] == qb.WIKI_TEMPLATE and qb.wiki_version(q["source"]) == qb.WIKI_VERSION}
        copies = gq.wiki_copies(self.d, "stellaris-pc-4.5.4", checked)
        self.assertEqual(sorted(wiki), sorted(q["id"] for q in copies))
        unchanged = {q["id"] for q in gq.wiki_copies(self.d, "stellaris-pc-4.5.4")}
        listed = [list(checked.HOLDS), list(checked.REWRITES), list(checked.DROPPED)]
        every = [i for ids in listed for i in ids]
        self.assertEqual(len(every), len(set(every)), "a question is listed twice")
        self.assertFalse(unchanged & set(every), "the list is only for questions the data does not decide")
        self.assertEqual(set(wiki), unchanged | set(checked.HOLDS) | set(checked.REWRITES))
        old = {q["id"] for q in qb.load(qb.bank_path("stellaris-pc-4.5.4"))["questions"]
               if q["id"].split(".")[1] == qb.WIKI_TEMPLATE}
        self.assertEqual(old, unchanged | set(checked.HOLDS) | set(checked.REWRITES), "every 4.5.4 wiki question has a verdict")
        self.assertFalse(old & set(checked.DROPPED), "T5908: the dropped questions leave the 4.5.4 bank too")
        for qid, q in wiki.items():
            if qid in unchanged:
                self.assertTrue(q["source"].get("file") and q["source"].get("key"), qid)
        needle = wiki["crises.wiki.cosmo_days"]
        self.assertEqual(needle["answers"]["en"][needle["correct"]], "4800")
        self.assertEqual(needle["source"]["key"], "cosmogenesis_needle")

    def test_rewrite_replaces_only_its_fields(self):
        q = {"id": "x.wiki.y", "text": {"en": "old name"}, "answers": {"en": ["a", "b"]}, "source": {"kind": "wiki"}}
        new = gq.rewritten(q, {"answers": {1: {"en": "c"}}, "text_replace": {"en": ("old", "new")},
                               "source": {"file": "f", "key": "k"}})
        self.assertEqual((new["text"]["en"], new["answers"]["en"]), ("new name", ["a", "c"]))
        self.assertEqual(new["source"], {"kind": "wiki", "file": "f", "key": "k"})
        self.assertEqual(q["answers"]["en"], ["a", "b"])
        with self.assertRaises(ValueError):
            gq.rewritten(q, {"text_replace": {"en": ("missing", "x")}})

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
