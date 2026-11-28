"""Relic, astral rift, Shroud and subject questions of the 4.6.0 bank (T4108): each answer against
the data."""
import re, unittest

from bank_case import BankCase


class RelicFactsTest(BankCase):
    ruleset = "stellaris-pc-4.6.0"

    def named(self, set_name, english):
        """Every item of a set shown with this English name (names may be shared)."""
        names = self.d.loc["en"][set_name]
        return [x for x in self.d.items(set_name) if (names.get(x["id"]) or "").strip() == english]

    def item(self, set_name, q):
        return self.d.by_id(set_name)[self.key(q)]

    def modifier(self, relic, mod):
        return [p["modifier"][mod] for p in relic["passive"] if mod in (p["modifier"] or {})]

    def test_recognise(self):
        for template, set_name, count in (("is_relic", "relics", 8), ("is_rift", "astral_rifts", 8),
                                          ("is_action", "artifact_actions", 5)):
            for q in self.questions(template, count):
                self.assert_one_true(q, lambda a: bool(self.named(set_name, a)))

    def test_relics(self):
        for q in self.questions("relic_score", 8):
            self.assertEqual(self.correct(q), str(self.item("relics", q)["score"]))
        for q in self.questions("relic_amount", 10):
            key, mod = q["id"].split(".")[2:4]
            (value,) = self.modifier(self.d.by_id("relics")[key], mod)
            self.assertEqual(self.correct(q), f"{value * 100:+g} %" if "%" in self.correct(q) else f"{value:+g}")
        for q in self.questions("relic_effect", 8):
            mod = q["id"].split(".")[3]
            self.assert_one_true(q, lambda a: any(self.modifier(r, mod) for r in self.named("relics", a)))
        for q in self.questions("action_cost", 5):
            self.assertEqual(int(self.correct(q)), self.item("artifact_actions", q)["cost"]["minor_artifacts"])

    def test_rifts(self):
        for q in self.questions("rift_relic", 4):
            relic = self.item("astral_rifts", q)["relic"]
            self.assert_one_true(q, lambda a: relic in {r["id"] for r in self.named("relics", a)})
        for q in self.questions("relic_rift", 4):
            relic = self.item("astral_rifts", q)["relic"]
            self.assert_one_true(q, lambda a: any(r["relic"] == relic for r in self.named("astral_rifts", a)))

    def test_patrons(self):
        ranks = {"a Great Patron": "great_patron", "a Major Patron": "major_patron", "a Minor Patron": "minor_patron"}
        for q in self.questions("patron_rank", 8):
            rank = next(v for k, v in ranks.items() if k in q["text"]["en"])
            self.assert_one_true(q, lambda a: any(p["category"] == rank for p in self.named("patrons", a)))
        for q in self.questions("accord_patron", 10):
            patron = self.item("patron_accords", q)["patron"]
            self.assert_one_true(q, lambda a: patron in {p["id"] for p in self.named("patrons", a)})
        for q in self.questions("patron_accord", 10):
            patron = self.item("patron_accords", q)["patron"]
            self.assert_one_true(q, lambda a: any(x["patron"] == patron for x in self.named("patron_accords", a)))
        for q in self.questions("accord_kind", 8):
            kind = self.item("patron_accords", q)["kind"]
            self.assert_one_true(q, lambda a: any(x["kind"] == kind for x in self.named("patron_accords", a)))

    def test_shroud_events(self):
        names = self.d.loc["en"]["shroud_events"]

        def choices(event):
            return {(names.get(o["id"]) or "").strip() for o in event["options"]}
        for q in self.questions("event_choice", 15):
            offered = choices(self.item("shroud_events", q))
            self.assert_one_true(q, lambda a: a in offered)
        for q in self.questions("choice_event", 12):
            choice = re.search("“(.*)” appear", q["text"]["en"]).group(1)
            self.assert_one_true(q, lambda a: any(choice in choices(e) for e in self.named("shroud_events", a)))

    def test_agreements(self):
        def shown(p):  # a preset the player sees under that name
            return "_ai" not in p["file"] and not p["id"].endswith("_ai") and p["id"] not in (
                "preset_nomad_tributary", "preset_relic_satrapy")
        for q in self.questions("preset_term", 8):
            key, term = q["id"].split(".")[2:4]
            value = self.d.by_id("agreement_presets")[key]["terms"][term]
            self.assert_one_true(q, lambda a: any(p["terms"].get(term) == value
                                                  for p in self.named("agreement_presets", a)
                                                  if shown(p)))
        for q in self.questions("preset_option", 8):
            key, term = q["id"].split(".")[2:4]
            value = self.d.by_id("agreement_presets")[key]["terms"][term]
            self.assertEqual(self.correct(q), self.d.label("agreement_term_values", value)["en"])


if __name__ == "__main__":
    unittest.main()
