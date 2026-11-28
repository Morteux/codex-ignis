"""Tradition, ascension perk, decision and ambition questions of the 4.6.0 bank (T4107): each answer
against the data."""
import unittest

from bank_case import BankCase


class TraditionFactsTest(BankCase):
    ruleset = "stellaris-pc-4.6.0"

    def named(self, set_name, english):
        """Every item of a set shown with this English name (names may be shared)."""
        names = self.d.loc["en"][set_name]
        return [x for x in self.d.items(set_name) if (names.get(x["id"]) or "").strip() == english]

    def item(self, set_name, q):
        return self.d.by_id(set_name)[self.key(q).split(".")[0]]

    def test_recognise(self):
        for template, set_name, count in (("is_perk", "ascension_perks", 10), ("is_tree", "tradition_categories", 10),
                                          ("is_decision", "decisions", 10)):
            for q in self.questions(template, count):
                self.assert_one_true(q, lambda a: bool(self.named(set_name, a)))

    def test_trees(self):
        for q in self.questions("tree_of", 20):
            tree = self.item("traditions", q)["category"]
            self.assert_one_true(q, lambda a: tree in {c["id"] for c in self.named("tradition_categories", a)})
        for q in self.questions("tradition_in", 10):
            tree = self.item("traditions", q)["category"]
            self.assert_one_true(q, lambda a: tree in {t["category"] for t in self.named("traditions", a)})

    def test_dlc(self):
        for template, set_name in (("tree_dlc", "tradition_categories"), ("perk_dlc", "ascension_perks"),
                                   ("decision_dlc", "decisions")):
            for q in self.questions(template, 5):
                self.assertIn(self.correct(q), q["dlc"])
                for other in self.wrong(q):
                    self.assertNotIn(other, self.item(set_name, q)["dlc"])

    def test_perk_requirements(self):
        for q in self.questions("perk_technology", 4):
            possible = self.item("ascension_perks", q)["possible"]
            self.assert_one_true(q, lambda a: any(f"has_technology = {t['id']}\n" in possible + "\n"
                                                  for t in self.named("technologies", a)))
        for q in self.questions("technology_perk", 4):
            tech = next(t for t, n in self.d.loc["en"]["technologies"].items()
                        if q["text"]["en"].endswith(f"requires the technology {n}?")
                        and t in self.item("ascension_perks", q)["possible"])
            self.assert_one_true(q, lambda a: any(tech in (p["possible"] or "") for p in self.named("ascension_perks", a)))
        for q in self.questions("perk_count", 5):
            possible = self.item("ascension_perks", q)["possible"]
            self.assertIn(f"num_ascension_perks > {int(self.correct(q)) - 1}", possible)

    def test_amounts(self):
        for template, set_name in (("perk_amount", "ascension_perks"), ("tradition_amount", "traditions"),
                                   ("ambition_amount", "edicts")):
            for q in self.questions(template, 4):
                value = self.item(set_name, q)["modifier"][self.key_modifier(q)]
                shown = f"{value * 100:+g} %" if self.correct(q).endswith("%") else f"{value:+g}"
                self.assertEqual(self.correct(q), shown, q["id"])

    def key_modifier(self, q):
        return q["id"].split(".")[3]

    def test_decision_costs(self):
        resources = {r["id"]: self.d.label("resources", r["id"]) for r in self.d.items("resources")}
        for q in self.questions("decision_cost", 10):
            self.assertEqual(self.item("decisions", q)["cost"], {q["resource"]: int(self.correct(q))})
        for q in self.questions("decision_resource", 10):
            (res,) = self.item("decisions", q)["cost"]
            self.assertEqual(self.correct(q), resources[res]["en"])

    def test_ambition_effects(self):
        for q in self.questions("ambition_effect", 3):
            mod = self.key_modifier(q)
            self.assert_one_true(q, lambda a: any(mod in (e["modifier"] or {}) for e in self.named("edicts", a)))


if __name__ == "__main__":
    unittest.main()
