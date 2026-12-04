"""Jobs of the planet simulator from the extracted game files (T5101–T5106):

python tools/extract/build_sim_jobs.py [--data DIR] [--check]

Writes js/game-job-data.js: every job of jobs.json and every job swap, with what it produces and costs under each
condition (PLANET_SIM_GDD.md §6.1). The conditions are translated by sim_conditions.py; what a condition needs and the
simulator does not model is absent. Nothing is copied by hand: a value that looks wrong is fixed here or in the extractor.
--check exits 1 if the file is not up to date and writes nothing.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_ids  # noqa: E402
from sim_conditions import Translator, combine, script_value_call, to_rule  # noqa: E402

OUT = os.path.join(sim_ids.ROOT, "js", "game-job-data.js")

# Stratum of each pop category of the game (js/planet-data.js JOB_STRATA); any other category is "special".
STRATA = {"ruler": "ruler", "specialist": "specialist", "complex_drone": "specialist", "worker": "worker", "simple_drone": "worker"}

# Individualist job → drone job that takes its place in a gestalt empire (the districts and buildings of the simulator that
# every empire shares name the individualist one; the game gives each its own).
GESTALT = {
    "physicist": "calculator_physicist", "biologist": "calculator_biologist", "engineer": "calculator_engineer",
    "miner": "mining_drone", "farmer": "agri_drone", "technician": "technician_drone", "foundry": "fabricator",
    "artisan": "artisan_drone", "soldier": "warrior_drone", "enforcer": "patrol_drone", "bureaucrat": "coordinator",
    "trader": "logistics_drone", "telepath": "telepath_drone", "polytechnic_mentor": "polytechnic_drone",
    "experiment_engineer": "experiment_engineer_drone", "test_subject": "test_subject_drone", "augmentor": "augmentor_drone",
    "chemist": "chemist_drone", "translucer": "translucer_drone", "gas_refiner": "gas_refiner_drone", "culture_worker": "culture_worker_gestalt",
    "wrangler": "drone_wrangler", "treasure_gatherer": "treasure_gatherer_gestalt", "energy_thrall": "drone_energy_thrall",
}

# Scale of an output (`mult`): 1 = the value as written; None = nothing without something the simulator does not model.
SCALES_ONE = {"scripted_modifier_mult", "scripted_modifier_job_weight_mult", "knight_commander_research_output_modifier",
              "knight_commander_unity_output_modifier", "knights_research_output_modifier", "knights_unity_output_modifier",
              "knights_upkeep_modifier", "materiality_engine_produces_mult", "hab_void_dweller_jobs"}
# num_chip_slave: Neural Chips (SPECIAL_BODY_JOBS).
# Scales by the staffed jobs with a tag, up to a number of them: script value → that number.
PER_TAG = {"mentor_scale_value": 40}


def scale(text):
    """Number a `mult` text multiplies by, or None (absent)."""
    text = str(text).split("=", 1)[1].strip() if str(text).startswith("mult =") else str(text)
    call = script_value_call(text)
    return 1 if call and call[0] in SCALES_ONE else None


def clean_number(value):
    value = round(value, 6)
    return int(value) if float(value).is_integer() else value


# Planet modifiers of a job that the simulator computes: modifier → (stat, scale).
STATS = {
    "planet_stability_add": ("stability", 1), "planet_crime_add": ("crime", 1), "planet_crime_no_happiness_add": ("crime", 1),
    "planet_defense_armies_add": ("defenseArmies", 1), "country_naval_cap_add": ("navalCapacity", 1),
    "pop_happiness": ("happiness", 100), "pop_citizen_happiness": ("happiness", 100), "bonus_automated_workforce_mult": ("automation", 100),
}
WORKFORCE = re.compile(r"^pop_(\w+)_bonus_workforce_mult$")  # efficiency of a stratum or of another job
POP_UPKEEP = {"planet_pops_upkeep_mult": "all", "planet_pops_consumer_goods_upkeep_mult": "consumer_goods"}
AMENITIES = {"planet_amenities_add", "planet_amenities_no_happiness_add"}
JOBS_MULT = re.compile(r"^planet_jobs_(?:(\w+)_)?produces_mult$")
STRATUM_MULT = {"ruler": "ruler", "specialist": "specialist", "worker": "worker", "simple_drone": "worker", "complex_drone": "specialist"}
NOT_MODIFIERS = {"_text", "mult", "custom_tooltip"}


class Jobs:
    def __init__(self, data_dir, ids):
        self.ids = ids
        self.items = sim_ids.load(data_dir, "jobs")["items"]
        self.ruleset = sim_ids.load(data_dir, "jobs")["rulesetId"]
        self.tr = Translator(data_dir, None, ids.game)
        self.swap_of = {}  # game swap id → base game job
        for job in self.items:
            for s in job["swaps"]:
                if s["id"]:
                    self.swap_of.setdefault(s["id"], sim_ids.SWAP_BASE.get(s["id"], job["id"]))
        # `<scripted trigger> = yes` of a swap: outputs that name it point at the swap.
        self.by_trigger = {}
        for job in self.items:
            for s in job["swaps"]:
                m = re.fullmatch(r"(\w+) = yes", (s["trigger"] or "").strip())
                if m and s["id"]:
                    self.by_trigger.setdefault(m.group(1), {"type": "swap", "id": ids.job(s["id"])})
        self.mods = set()
        self.ids_of_jobs = {j["id"] for j in self.items}
        self.tags = set(re.findall(r"mentor_scale_value\|TAG\|(\w+)\|", json.dumps(self.items)))

    def rule(self, trigger, as_swap=False, skip=None):
        self.tr.swap_rules = {k: v for k, v in self.by_trigger.items() if k != skip}
        self.tr._cache = {}
        node = self.tr.node(trigger)
        return self.tr.as_swap(node) if as_swap else self.tr.as_effect(node)

    def entry(self, trigger, values, key):
        """Adds the condition; None if it can never hold."""
        rule = self.rule(trigger)
        if rule is False or not values:
            return None
        return {**({} if rule is True else {"when": rule}), key: values}

    def outputs(self, job):
        """What one staffed job (100 workforce) gives and costs: [{when?, out?, stats?, pct?, eff?, info?}]."""
        entries = []
        for kind, sign in (("produces", 1), ("upkeep", -1)):
            for e in (job["resources"] or {}).get(kind) or []:
                factor, per = sign, None
                for k in ("mult", "multiplier"):
                    call = script_value_call(e.get(k)) if k in e else None
                    if call and call[0] in PER_TAG:
                        per = {"tag": call[1]["TAG"], "max": PER_TAG[call[0]]}
                    elif k in e:
                        s = e[k] if isinstance(e[k], (int, float)) else scale(e[k])
                        factor = None if s is None or factor is None else factor * s
                if factor is None:
                    continue
                values = {sim_ids.RESOURCES.get(k, k): clean_number(v * factor) for k, v in e.items()
                          if k not in ("trigger", "mult", "multiplier") and isinstance(v, (int, float)) and v}
                entry = self.entry(e.get("trigger"), values, "out")
                entries.append({**entry, "per": per} if entry and per else entry)
        blocks = [(None, job["planet_modifier"]), (None, job["country_modifier"])]
        blocks += [(t.get("potential"), t.get("modifier")) for f in ("triggered_planet_modifier", "triggered_country_modifier") for t in job[f] or []]
        for trigger, modifier in blocks:
            modifier = modifier or {}
            factor = scale(modifier["_text"]) if str(modifier.get("_text", "")).startswith("mult") else modifier.get("mult", 1)
            if factor is None or not isinstance(factor, (int, float)):
                continue
            out, stats, pct, eff, info = {}, {}, {}, {}, {}
            for k, v in modifier.items():
                if k in NOT_MODIFIERS or not isinstance(v, (int, float)) or not v:
                    continue
                v = clean_number(v * factor)
                if k in AMENITIES:
                    out["amenities"] = clean_number(out.get("amenities", 0) + v / 100)
                elif k in STATS:
                    stats[STATS[k][0]] = clean_number(stats.get(STATS[k][0], 0) + v * STATS[k][1])
                elif JOBS_MULT.match(k):
                    target = JOBS_MULT.match(k).group(1) or "all"
                    target = "@" + STRATUM_MULT[target] if target in STRATUM_MULT else sim_ids.RESOURCES.get(target, target)
                    pct[target] = v
                elif k == "planet_pops_trade_produces_mult":
                    pct["trade"] = v
                elif k in POP_UPKEEP:
                    eff["popUpkeep:" + POP_UPKEEP[k]] = v
                elif WORKFORCE.match(k) and WORKFORCE.match(k).group(1)[4:] in STRATUM_MULT and "_cat_" in k:
                    eff["@" + STRATUM_MULT[WORKFORCE.match(k).group(1)[4:]]] = v
                elif WORKFORCE.match(k) and WORKFORCE.match(k).group(1) in self.ids_of_jobs:
                    eff[self.ids.job(WORKFORCE.match(k).group(1))] = v
                elif not k.startswith("fake_"):
                    info[k] = v
                    self.mods.add(k)
            for key, values in (("out", out), ("stats", stats), ("pct", pct), ("eff", eff), ("info", info)):
                entries.append(self.entry(trigger, values, key))
        merged = []
        for e in entries:
            if not e:
                continue
            same = next((m for m in merged if m.get("when") == e.get("when") and m.get("per") == e.get("per")), None)
            if not same:
                merged.append({k: (dict(v) if k != "when" else v) for k, v in e.items()})
                continue
            for k, v in e.items():
                if k in ("when", "per"):
                    continue
                target = same.setdefault(k, {})
                for r, amount in v.items():
                    target[r] = clean_number(target.get(r, 0) + amount)
        for m in merged:
            for k in ("out", "stats", "pct", "eff", "info"):
                if k in m:
                    m[k] = {r: a for r, a in m[k].items() if a}
                    if not m[k]:
                        del m[k]
        return [m for m in merged if set(m) - {"when", "per"}]

    def build(self):
        jobs, swaps = {}, []
        for job in self.items:
            sid = self.ids.job(job["id"])
            res = job["resources"] or {}
            entry = {"game": job["id"], "img": sim_ids.asset(job), "stratum": STRATA.get(job["category"], "special")}
            if res.get("category"):
                entry["cat"] = res["category"]
            # The game has a display copy of most swaps; the swap takes its values from its base job.
            base = self.swap_of.get(job["id"])
            if base and job["id"] not in sim_ids.STANDALONE_SWAPS:
                entry["swapOf"] = self.ids.job(base)
            else:
                values = self.outputs(job)
                if values:
                    entry["gives"] = values
            tags = [t for t in job["tags"] or [] if t in self.tags]
            if tags:
                entry["tags"] = tags
            if job["id"] in GESTALT:
                entry["gestalt"] = self.ids.job(GESTALT[job["id"]])
            jobs[sid] = entry
        for job in self.items:
            for s in job["swaps"]:
                if not s["id"] or s["id"] in sim_ids.STANDALONE_SWAPS:
                    continue
                m = re.fullmatch(r"(\w+) = yes", (s["trigger"] or "").strip())
                rule = self.rule(s["trigger"], as_swap=True, skip=m and m.group(1))
                requires = [] if rule is True else [{"type": "unmodelled"}] if rule is False else rule["rules"] if rule["type"] == "all" else [rule]
                sid = self.ids.job(s["id"])
                base = jobs[self.ids.job(job["id"])]
                if sid not in jobs:
                    jobs[sid] = {"game": s["id"], "img": sim_ids.asset(s) or base["img"], "stratum": base["stratum"], "cat": base.get("cat"), "swapOf": self.ids.job(self.swap_of[s["id"]])}
                elif not jobs[sid].get("img"):
                    jobs[sid]["img"] = sim_ids.asset(s) or base["img"]
                weight = s["weight"] if isinstance(s["weight"], (int, float)) else 0
                swaps.append({"id": sid, "base": self.ids.job(job["id"]), "weight": weight, "requires": requires})
        for entry in jobs.values():  # a job with no icon of its own shows the generic one
            entry["img"] = entry["img"] or "jobs/job_unemployment.png"
        return jobs, swaps


HEADER = """/**
 * Jobs of the planet simulator. GENERATED by `python tools/extract/build_sim_jobs.py` from the game files extractor data
 * (data/generated/{ruleset}/jobs.json, scripted_triggers.json): do not edit by hand. GDD §6.1.
 *
 * GAME_JOBS: simulator job id → {{ game: game id, img, stratum, cat: economic category, gives, gestalt, swapOf }}
 *  - gives: [{{ when, out, stats, pct, eff, info }}] per staffed job (100 workforce); `when` = rule of js/building-requirements.js
 *    (none = always); out = resources (upkeep negative, amenities ÷100); stats = stability, crime...; pct = fraction added to
 *    the job output of a resource, "all" or an "@stratum"; info = game modifiers the simulator does not compute.
 *    per = {{ tag, max }}: `out` for each staffed job of the planet with that tag, up to max.
 *  - gestalt: the drone job that replaces it in a gestalt empire.
 *  - swapOf: it only exists as a swap of that job, whose `gives` it uses.
 * GAME_JOB_SWAPS: {{ id, base, weight, requires }}; every job of `base` becomes the met swap with the highest weight.
 * JOB_CATEGORY_PARENTS: economic category of jobs → its parent.
 */
"""


def render(ruleset, jobs, swaps, parents):
    dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    lines = [HEADER.format(ruleset=ruleset), "export const GAME_JOBS = {"]
    lines += [f"  {json.dumps(k)}: {dump(v)}," for k, v in jobs.items()]
    lines += ["};", "", "export const GAME_JOB_SWAPS = ["] + [f"  {dump(s)}," for s in swaps] + ["];", "", f"export const JOB_CATEGORY_PARENTS = {dump(parents)};", ""]
    return "\n".join(lines)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="data/generated/<rulesetId>/ folder (default: the newest)")
    ap.add_argument("--check", action="store_true", help="exit 1 if the file is not up to date")
    args = ap.parse_args()
    data_dir = args.data or sim_ids.newest_data_dir()
    builder = Jobs(data_dir, sim_ids.Ids(data_dir))
    jobs, swaps = builder.build()
    cats = {c["id"]: c.get("parent") for c in sim_ids.load(data_dir, "economic_categories")["items"]}
    used, todo = {}, [j["cat"] for j in jobs.values() if j.get("cat")]
    while todo:
        c = todo.pop()
        if c not in used and cats.get(c) not in (None, "planets", "country"):
            used[c] = cats[c]
            todo.append(cats[c])
    text = render(builder.ruleset, jobs, swaps, dict(sorted(used.items())))
    if args.check:
        current = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        print("up to date" if current == text else "stale")
        sys.exit(current != text)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"{len(jobs)} jobs, {len(swaps)} swaps; not computed modifiers: {len(builder.mods)}; unknown conditions: {builder.tr.unknown}")
    print(f"written {OUT}")


if __name__ == "__main__":
    main()
