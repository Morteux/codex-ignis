"""Government type, council and leader questions of the 4.6.0 bank (T4103): each answer against the data."""
import re, unittest

from bank_case import BankCase

AUTHORITY = {"auth_democratic": "is_democratic_authority", "auth_oligarchic": "is_oligarchic_authority",
             "auth_dictatorial": "is_dictatorial_authority", "auth_imperial": "is_imperial_authority",
             "auth_corporate": "is_megacorp", "auth_hive_mind": "is_hive_empire",
             "auth_machine_intelligence": "is_machine_empire"}


class LeaderFactsTest(BankCase):
    ruleset = "stellaris-pc-4.6.0"

    def named(self, set_name, english):
        """Every item of a set shown with this English name (names may be shared)."""
        names = self.d.loc["en"][set_name]
        return [x for x in self.d.items(set_name) if (names.get(x["id"]) or "").strip() == english]

    def item(self, set_name, item_id):
        return self.d.by_id(set_name)[item_id]

    def test_government_requirements(self):
        for q in self.questions("gov_authority", 8):
            possible = self.item("governments", self.key(q))["possible"]
            self.assert_one_true(q, lambda a: AUTHORITY[self.named("authorities", a)[0]["id"]] + " = yes" in possible)
        for q in self.questions("gov_ethic", 5):
            possible = self.item("governments", self.key(q))["possible"]
            self.assert_one_true(q, lambda a: re.search(
                f"^is_{self.named('ethics', a)[0]['id'][len('ethic_'):]} = yes$", possible, re.M) is not None)
        for q in self.questions("gov_civic", 10):
            possible = self.item("governments", self.key(q))["possible"]
            self.assert_one_true(q, lambda a: any(c["id"] in possible for c in self.named("civics", a)))
        for q in self.questions("civic_gov", 5):
            civic = self.d.name("civics", next(i for i, n in self.d.loc["en"]["civics"].items()
                                               if q["text"]["en"].endswith(f"the civic {n}?")))["en"]
            ids = {c["id"] for c in self.named("civics", civic)}
            self.assert_one_true(q, lambda a: any(i in g["possible"] for g in self.named("governments", a) for i in ids
                                                  if g["id"] == self.key(q)))

    def test_ruler_titles(self):
        def titles(gov):
            return {self.d.loc["en"]["ruler_titles"].get(gov.get(f)) for f in ("ruler_title", "ruler_title_female")}
        for q in self.questions("gov_title", 5):
            self.assert_one_true(q, lambda a: a in titles(self.item("governments", self.key(q))))
        for q in self.questions("title_gov", 5):
            gov = self.item("governments", self.key(q))
            asked = next(t for t in titles(gov) if t and f"the title {t}?" in q["text"]["en"])
            self.assert_one_true(q, lambda a: any(asked in titles(g) for g in self.named("governments", a)
                                                  if "_ai_" not in g["file"]))

    def test_council(self):
        for q in self.questions("council_civic", 5):
            civic = self.item("councilors", self.key(q))["civic"]
            self.assert_one_true(q, lambda a: civic in {c["id"] for c in self.named("civics", a)})
        for q in self.questions("civic_council", 5):
            civic = self.item("councilors", self.key(q))["civic"]
            self.assert_one_true(q, lambda a: civic in {c["civic"] for c in self.named("councilors", a)})
        for q in self.questions("council_class", 5):
            cls = self.item("councilors", self.key(q))["leader_class"]
            self.assertEqual(len(cls), 1)
            self.assert_one_true(q, lambda a: any(cls[0] in c["leader_class"] for c in self.named("councilors", a)))

    def test_subclasses(self):
        for q in self.questions("subclass_of", 10):
            cls = self.item("leader_traits", self.key(q))["leader_class"]
            self.assert_one_true(q, lambda a: any(t["leader_class"] == cls and t["type"] == "subclass"
                                                  for t in self.named("leader_traits", a)))
        for q in self.questions("subclass_class", 10):
            cls = self.item("leader_traits", self.key(q))["leader_class"]
            self.assert_one_true(q, lambda a: [c["id"] for c in self.named("leader_classes", a)] == cls)

    def test_traits(self):
        for q in self.questions("trait_class", 5):
            cls = self.item("leader_traits", self.key(q))["leader_class"][0]
            self.assert_one_true(q, lambda a: any({cls, "all"} & set(t["leader_class"])
                                                  for t in self.named("leader_traits", a)))
        for template, kind in (("trait_negative", "negative"), ("trait_destiny", "destiny")):
            for q in self.questions(template, 5):
                self.assert_one_true(q, lambda a: any(t["type"] == kind for t in self.named("leader_traits", a)))
        for q in self.questions("trait_opposite", 5):
            trait = self.item("leader_traits", self.key(q))
            self.assert_one_true(q, lambda a: any(t["id"] in trait["opposites"] or trait["id"] in t["opposites"]
                                                  for t in self.named("leader_traits", a)))
        for q in self.questions("trait_technology", 2):
            required = self.item("leader_traits", self.key(q))["prerequisites"]
            self.assert_one_true(q, lambda a: any(t["id"] in required for t in self.named("technologies", a)))


if __name__ == "__main__":
    unittest.main()
