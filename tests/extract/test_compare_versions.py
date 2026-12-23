"""compare_versions.py: items added, removed and changed between two generated versions (T6201)."""
import json, os, shutil, tempfile, unittest
import helpers  # noqa: F401  (puts tools/extract on the path)
import compare_versions as cv


def data(set_name, ruleset, items):
    return {"set": set_name, "rulesetId": ruleset, "count": len(items), "items": items}


class CompareVersions(unittest.TestCase):
    def test_compare_set(self):
        old = data("jobs", "stellaris-pc-1.0.0", [{"id": "a", "name": "A", "rulesetId": "x"}, {"id": "b", "upkeep": {"food": 1}}, {"id": "c"}])
        new = data("jobs", "stellaris-pc-1.0.1", [{"id": "a", "name": "A", "rulesetId": "y"}, {"id": "b", "upkeep": {"food": 2}}, {"id": "d", "name": "D"}])
        n_old, n_new, added, removed, changed = cv.compare_set(old, new)
        self.assertEqual((n_old, n_new), (3, 3))
        self.assertEqual(added, ["d"])
        self.assertEqual(removed, ["c"])
        self.assertEqual(changed, [("b", ["upkeep"])])  # the version stamp of "a" is not a change

    def test_report_new_set(self):
        tmp = tempfile.mkdtemp()
        try:
            for ruleset, sets in (("stellaris-pc-1.0.0", {"jobs": [{"id": "a"}]}),
                                  ("stellaris-pc-1.0.1", {"jobs": [{"id": "a"}, {"id": "b", "name": "Bee"}], "armies": [{"id": "x"}]})):
                os.makedirs(os.path.join(tmp, ruleset))
                for name, items in sets.items():
                    with open(os.path.join(tmp, ruleset, name + ".json"), "w", encoding="utf-8") as f:
                        json.dump(data(name, ruleset, items), f)
            text, summary = cv.report(os.path.join(tmp, "stellaris-pc-1.0.0"), os.path.join(tmp, "stellaris-pc-1.0.1"))
            self.assertEqual(summary["armies"], {"old": None, "new": 1, "added": 1, "removed": 0, "changed": 0})
            self.assertEqual(summary["jobs"]["added"], 1)
            self.assertIn("armies (new data set)", text)
            self.assertIn("- `b` Bee", text)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
