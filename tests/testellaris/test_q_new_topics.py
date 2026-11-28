"""Species trait, ship component, megastructure, crisis, fallen empire and event questions of the
4.6.0 bank (T4110): each answer against the data."""
import re, unittest

from bank_case import BankCase
import q_crises
import q_events


class NewTopicsFactsTest(BankCase):
    ruleset = "stellaris-pc-4.6.0"

    def named(self, set_name, english):
        """Every item of a set shown with this English name (names may be shared)."""
        names = self.d.loc["en"][set_name]
        return [x for x in self.d.items(set_name) if (names.get(x["id"]) or "").strip() == english]

    def item(self, set_name, q):
        return self.d.by_id(set_name)[self.key(q)]

    def test_species_traits(self):
        for q in self.questions("species_cost", 10):
            self.assertEqual(int(self.correct(q)), self.item("species_traits", q)["cost"])
        for q in self.questions("species_negative", 5):
            self.assert_one_true(q, lambda a: any((t["cost"] or 0) < 0 for t in self.named("species_traits", a)))
        for q in self.questions("species_opposite", 10):
            t = self.item("species_traits", q)
            self.assert_one_true(q, lambda a: any(x["id"] in t["opposites"] or t["id"] in x["opposites"]
                                                  for x in self.named("species_traits", a)))
        for q in self.questions("is_species_trait", 10):
            self.assert_one_true(q, lambda a: bool(self.named("species_traits", a)))
        for q in self.questions("species_not_initial", 10):
            self.assert_one_true(q, lambda a: any(not t["initial"] or "always = no" in (t["species_potential_add"] or "")
                                                  for t in self.named("species_traits", a)))

    def test_ship_components(self):
        for q in self.questions("component_tech", 10):
            tid = self.item("ship_components", q)["prerequisites"][0]
            self.assertEqual(self.correct(q), self.d.name("technologies", tid)["en"])
        for q in self.questions("component_upgrade", 10):
            up = self.item("ship_components", q)["upgrades_to"]
            self.assertEqual(self.correct(q), self.d.loc["en"]["ship_components"][up].strip())
        for q in self.questions("weapon_range", 10):
            self.assertEqual(float(self.correct(q)), self.item("ship_components", q)["stats"]["range"])
        for q in self.questions("weapon_damage", 5):
            s = self.item("ship_components", q)["stats"]
            self.assertEqual(self.correct(q), f"{s['min_damage']:g}–{s['max_damage']:g}")

    def test_megastructures(self):
        for q in self.questions("mega_time", 5):
            self.assertEqual(int(self.correct(q)), self.item("megastructures", q)["build_time"])
        for q in self.questions("mega_next", 5):
            key = self.key(q)
            after = [m["id"] for m in self.d.items("megastructures") if key in (m.get("upgrade_from") or [])]
            self.assertEqual([self.d.loc["en"]["megastructures"][a].strip() for a in after], [self.correct(q)])

    def test_crises(self):
        levels = self.d.by_id("crisis_levels")
        paths = {p["id"]: p for p in self.d.items("crisis_paths")}
        path_of_name = {self.d.label("ascension_perks", ap)["en"]: pid for pid, ap in q_crises.PATH_PERKS.items()}
        for q in self.questions("menace_path", 10):
            path = paths[path_of_name[self.correct(q)]]
            self.assertTrue(any(self.key(q) in levels[lid]["perks"] for lid in path["levels"]))
            for a in self.wrong(q):
                self.assertFalse(any(self.key(q) in levels[lid]["perks"] for lid in paths[path_of_name[a]]["levels"]))
        for q in self.questions("objective_path", 10):
            self.assertIn(self.key(q), paths[path_of_name[self.correct(q)]]["objectives"])
        for q in self.questions("menace_level", 10):
            path = paths[path_of_name[re.search(r"of the (.*) path", q["text"]["en"]).group(1)]]
            level = next(n for n, lid in enumerate(path["levels"], 1) if self.key(q) in levels[lid]["perks"])
            self.assertEqual(self.correct(q), str(level))

    def test_fallen_empires(self):
        civics = {c for f in self.d.items("fallen_empires") for c in f["civics"]}
        ethics = {e for f in self.d.items("fallen_empires") for e in f["ethics"]}
        for q in self.questions("fe_civic", 3):
            self.assert_one_true(q, lambda a: self.ids("civics").get(a) in civics)
        for q in self.questions("fe_ethic", 3):
            self.assert_one_true(q, lambda a: self.ids("ethics").get(a) in ethics)

    def test_events(self):
        names = self.d.loc["en"]["events"]
        offered = {e["id"]: {(names.get(o["id"]) or "").strip() for o in e["options"]} for e in self.d.items("events")}
        for q in self.questions("event_option", 20):
            self.assert_one_true(q, lambda a: a in offered[self.key(q)])
        for q in self.questions("option_event", 20):
            choice = re.search("choose “(.*)”", q["text"]["en"]).group(1)
            self.assert_one_true(q, lambda a: any(choice in offered[e["id"]] for e in self.named("events", a)))
        for q in self.questions("event_dlc", 10):
            e = self.item("events", q)
            self.assertEqual(q_events.file_dlc(e), [self.correct(q)])
            self.assertEqual(q["dlc"], [self.correct(q)])


if __name__ == "__main__":
    unittest.main()
