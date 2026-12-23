"""Buildings of the planet simulator from the extracted game files (T5102, T5107–T5115):

python tools/extract/build_sim_buildings.py [--data DIR] [--check]

Writes js/game-building-data.js: every building of buildings.json but the branch offices (js/branch-office-data.js), with its
cost, upkeep, jobs, effects under each condition, requirements and upgrades (PLANET_SIM_GDD.md §4.3). Buildings the simulator
already had keep their id, category and place in the catalogue; what they give and cost comes from here.
--check exits 1 if the file is not up to date and writes nothing.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_ids  # noqa: E402
from build_sim_jobs import NOT_MODIFIERS, STRATUM_MULT, clean_number, scale  # noqa: E402
from sim_conditions import Translator, combine  # noqa: E402

OUT = os.path.join(sim_ids.ROOT, "js", "game-building-data.js")
BRANCH_FILE = "common/buildings/14_branch_office_buildings.txt"

# Catalogue category by game file (buildings no player simply builds) or by game category.
FILE_CATEGORY = {"11_primitive": "preFtl", "16_first_contact": "preFtl", "12_event": "event", "13_fallen_empire": "fallen", "15_overlord": "holding"}
CATEGORY = {"government": "civic", "pop_assembly": "assembly", "resource": "resource", "manufacturing": "industryOutput", "research": "research",
            "trade": "trade", "amenity": "amenity", "amenities": "amenity", "unity": "unity", "army": "military"}
# How those buildings are obtained, shown as a requirement that never blocks.
OBTAINED = {"preFtl": "obtainedPreFtl", "event": "obtainedEvent", "fallen": "obtainedFallen", "holding": "obtainedHolding"}
DISTRICT_CAPS = {"district_generator_max_add": "generator", "district_mining_max_add": "mining", "district_farming_max_add": "agriculture"}

PLAIN = {  # planet modifier → (field, scale)
    "planet_housing_add": ("housing", 1), "planet_amenities_add": ("amenities", 1), "planet_amenities_no_happiness_add": ("amenities", 1),
    "planet_stability_add": ("stability", 1), "planet_crime_add": ("crime", 1), "planet_crime_no_happiness_add": ("crime", 1),
    "pop_happiness": ("happiness", 100), "planet_defense_armies_add": ("defenseArmies", 1), "pop_housing_usage_mult": ("housingUsagePct", 100),
    "country_naval_cap_add": ("navalCapacity", 1), "planet_max_districts_add": ("planetSize", 1), "pc_cosmogenesis_world_max_districts_add": ("maxDistrictsAdd", 1),
    "planet_amenities_mult": ("amenitiesPct", 100), "planet_housing_mult": ("housingPct", 100), "planet_crime_mult": ("crimePct", 100),
    "planet_crime_no_happiness_mult": ("crimePct", 100), "pop_amenities_usage_mult": ("amenitiesUsagePct", 100),
    "pop_amenities_usage_no_happiness_mult": ("amenitiesUsagePct", 100), "planet_pops_upkeep_mult": ("popUpkeepPct", 100),
}
# Modifiers of the organic (True) or robotic (False) pops → the one of every pop.
SPECIES = {"planet_pops_organics_upkeep_mult": ("planet_pops_upkeep_mult", True), "planet_pops_robotics_upkeep_mult": ("planet_pops_upkeep_mult", False),
           "pop_amenities_usage_organic_mult": ("pop_amenities_usage_mult", True)}
AUTOMATED = re.compile(r"^job_(\w+)_automated_workforce_mult$")
COUNTRY_MULT = re.compile(r"^country_(\w+)_produces_mult$")
BLOCKERS = "value:natural_blocker_count"
CHIPS = "value:num_chip_slave_raw"  # Neural Chips of the Synaptic Lathe
UPKEEP = {"planet_buildings_upkeep_mult": ["buildings"], "planet_districts_energy_upkeep_mult": ["districtEnergy"],
          "planet_structures_upkeep_mult": ["buildings", "districtEnergy"], "planet_districts_upkeep_mult": ["districtEnergy"]}
JOB_ADD = re.compile(r"^job_(\w+)_add$")
JOBS_MULT = re.compile(r"^planet_jobs_(?:(\w+)_)?produces_mult$")
CATEGORY_ADD = re.compile(r"^(planet_\w+?|industrial_jobs)_(\w+)_(produces|upkeep)_add$")
CATEGORY_MULT = re.compile(r"^(planet_\w+)_(produces|upkeep)_mult$")
WORKFORCE = re.compile(r"^pop_(\w+)_bonus_workforce_mult$")
RESOURCES = {"energy", "minerals", "food", "alloys", "consumer_goods", "unity", "trade", "influence", "physics_research", "society_research",
             "engineering_research", "volatile_motes", "rare_crystals", "exotic_gases", "minor_artifacts", "astral_threads", "advanced_logic",
             "nanites", "sr_zro", "sr_dark_matter", "sr_living_metal"}


class Buildings:
    def __init__(self, data_dir, ids):
        self.ids, self.data_dir = ids, data_dir
        data = sim_ids.load(data_dir, "buildings")
        self.ruleset, self.items = data["rulesetId"], data["items"]
        self.tr = Translator(data_dir, None, ids.game)
        self.cats = {c["id"] for c in sim_ids.load(data_dir, "economic_categories")["items"]}
        self.static = {s["id"]: s.get("modifier") or {} for s in sim_ids.load(data_dir, "static_modifiers")["items"]}
        self.jobs = {j["id"] for j in sim_ids.load(data_dir, "jobs")["items"]}
        self.parent = {}
        for b in self.items:
            for up in b["upgrades"]:
                self.parent.setdefault(up, b["id"])
        self.by_id = {b["id"]: b for b in self.items}
        self.info = set()

    # -- effects
    def put(self, target, field, key, value):
        box = target.setdefault(field, {})
        box[key] = clean_number(box.get(key, 0) + value)

    def modifier(self, out, key, v):
        """One planet modifier in the simulator's building fields."""
        if key in PLAIN:
            field, factor = PLAIN[key]
            out[field] = clean_number(out.get(field, 0) + v * factor)
        elif key in DISTRICT_CAPS:
            self.put(out, "maxDistricts", DISTRICT_CAPS[key], v)
        elif key in UPKEEP:
            for k in UPKEEP[key]:
                self.put(out, "upkeepMult", k, v)
        elif JOB_ADD.match(key) and JOB_ADD.match(key).group(1) in self.jobs:
            self.put(out, "jobs", self.ids.job(JOB_ADD.match(key).group(1)), v)
        elif key == "planet_jobs_upkeep_mult":
            self.put(out, "jobUpkeepMult", "all", v)
        elif JOBS_MULT.match(key):
            target = JOBS_MULT.match(key).group(1) or "all"
            if target in STRATUM_MULT:
                self.put(out, "stratumOutput", STRATUM_MULT[target], v)
            else:
                self.put(out, "jobResourcePct", sim_ids.RESOURCES.get(target, target), v * 100)
        elif key == "planet_pops_trade_produces_mult":
            self.put(out, "jobResourcePct", "trade", v * 100)
        elif AUTOMATED.match(key) and AUTOMATED.match(key).group(1) in self.jobs:
            self.put(out, "automated", self.ids.job(AUTOMATED.match(key).group(1)), v)
        elif COUNTRY_MULT.match(key) and COUNTRY_MULT.match(key).group(1) in RESOURCES:
            res = COUNTRY_MULT.match(key).group(1)
            self.put(out, "resourceMult", sim_ids.RESOURCES.get(res, res), v)
        elif key == "pop_bonus_workforce_mult":
            self.put(out, "jobEfficiency", "all", v)
        elif key.startswith("pop_cat_") and WORKFORCE.match(key) and WORKFORCE.match(key).group(1)[4:] in STRATUM_MULT:
            self.put(out, "stratumEfficiency", STRATUM_MULT[WORKFORCE.match(key).group(1)[4:]], v)
        elif WORKFORCE.match(key) and WORKFORCE.match(key).group(1) in self.jobs:
            self.put(out, "jobEfficiency", self.ids.job(WORKFORCE.match(key).group(1)), v)
        elif self.category_add(out, key, v) or self.category_mult(out, key, v):
            pass
        elif key in self.static and key not in ("_text",) and any(isinstance(x, (int, float)) for x in self.static[key].values()):
            for k, x in self.static[key].items():  # a group of modifiers (researcher_jobs_bonus_workforce_mult...)
                if isinstance(x, (int, float)) and k != key:
                    self.modifier(out, k, v * x)
        elif not key.startswith("fake_"):
            self.put(out, "info", key, v)
            self.info.add(key)

    def category_add(self, out, key, v):
        m = re.match(r"^(\w+)_(produces|upkeep)_add$", key)
        if not m:
            return False
        for res in RESOURCES:
            cat = m.group(1)[: -len(res) - 1] if m.group(1).endswith("_" + res) else None
            if cat == "planet_neural_chips":
                self.put(out, "perNeuralChips", sim_ids.RESOURCES.get(res, res), v if m.group(2) == "produces" else -v)
                return True
            if cat == "deposit_blockers_natural":
                self.put(out.setdefault("perBlocker", {}), "produces", sim_ids.RESOURCES.get(res, res), v if m.group(2) == "produces" else -v)
                return True
            if cat in self.cats:
                box = out.setdefault("jobModifiers", {}).setdefault("@" + cat, {})
                r = sim_ids.RESOURCES.get(res, res)
                box[r] = clean_number(box.get(r, 0) + (v if m.group(2) == "produces" else -v))
                return True
        return False

    def category_mult(self, out, key, v):
        m = CATEGORY_MULT.match(key)
        if not m or m.group(1) not in self.cats or m.group(1).startswith("planet_pops"):
            return False
        self.put(out, "jobEfficiency" if m.group(2) == "produces" else "jobUpkeepMult", "@" + m.group(1), v)
        return True

    def rule(self, trigger):
        return self.tr.as_effect(self.tr.node(trigger))

    def effects(self, b):
        """(unconditional effects, [{when, ...effects}], something depends on what the simulator does not count)."""
        blocks, scaled = [], False
        for field in ("planet_modifier", "country_modifier"):
            blocks.append((None, b[field] or {}))
        for field in ("triggered_planet_modifier", "triggered_country_modifier"):
            blocks += [(t.get("potential"), t.get("modifier") or {}) for t in b[field] or []]
        base, conditional = {}, []

        def target(rule):
            if rule is True:
                return base
            found = next((c for c in conditional if c["when"] == rule), None)
            if not found:
                found = {"when": rule}
                conditional.append(found)
            return found

        for trigger, modifier in blocks:
            rule = self.rule(trigger)
            if rule is False:
                continue
            text = str(modifier.get("_text", ""))
            factor = scale(text) if text.startswith("mult") else modifier.get("mult", 1)
            if BLOCKERS in text:
                per = target(rule).setdefault("perBlocker", {})
                for k, v in modifier.items():
                    if isinstance(v, (int, float)):
                        self.modifier(per, k, v)
                continue
            if CHIPS in text and "planet_jobs_produces_mult" in modifier:
                self.put(target(rule), "perNeuralChips", "jobResourcePct", modifier["planet_jobs_produces_mult"] * 100)
                continue
            if not isinstance(factor, (int, float)):
                scaled = scaled or any(k not in NOT_MODIFIERS and isinstance(v, (int, float)) for k, v in modifier.items())
                continue
            for k, v in modifier.items():
                if k in NOT_MODIFIERS or not isinstance(v, (int, float)) or isinstance(v, bool) or not v:
                    continue
                if k in SPECIES:  # for the organic or the robotic pops only
                    when = {"type": "notSpecies" if SPECIES[k][1] else "species", "ids": ["machine"]}
                    self.modifier(target(when if rule is True else {"type": "all", "rules": [rule, when]}), SPECIES[k][0], v * factor)
                else:
                    self.modifier(target(rule), k, v * factor)
        for kind, sign in (("produces", 1), ("upkeep", -1)):
            for e in (b["resources"] or {}).get(kind) or []:
                rule = self.rule(e.get("trigger"))
                if rule is False:
                    continue
                factor = sign
                for k in ("mult", "multiplier"):
                    if k in e:
                        s = e[k] if isinstance(e[k], (int, float)) else 1 if kind == "upkeep" else scale(e[k])
                        factor = None if s is None or factor is None else factor * s
                if factor is None:
                    scaled = True
                    continue
                for k, v in e.items():
                    if k not in ("trigger", "mult", "multiplier") and isinstance(v, (int, float)) and v:
                        self.put(target(rule), kind, sim_ids.RESOURCES.get(k, k), v * factor)
        return base, [c for c in conditional if len(c) > 1], scaled

    def cost(self, b):
        """Building cost: settled and nomadic amounts (the ring world prices are not kept)."""
        items = []
        for e in (b["resources"] or {}).get("cost") or []:
            trigger = " ".join((e.get("trigger") or "").split())
            if "is_nomadic = yes" in trigger:
                when = "nomadic"
            else:
                # T5612: `is_nomadic = no` is kept as `when: settled`, not as a rule of the price.
                rule = self.rule(re.sub(r"\bis_nomadic\s*=\s*no\b", "", e.get("trigger") or ""))
                if rule is False or (rule is not True and rule["type"] not in ("notCelestial", "not", "notGestalt", "notOrigin", "notCivic")):
                    continue
                when = "settled" if "is_nomadic = no" in trigger else None
            factor = 1
            for k in ("mult", "multiplier"):
                if isinstance(e.get(k), (int, float)):
                    factor *= e[k]
            for k, v in e.items():
                if k in ("trigger", "mult", "multiplier") or not isinstance(v, (int, float)) or not v:
                    continue
                res = sim_ids.RESOURCES.get(k, k)
                same = next((i for i in items if i["resource"] == res and i.get("when") == when), None)
                if same:
                    same["amount"] = clean_number(same["amount"] + v * factor)
                else:
                    items.append({"resource": res, "amount": clean_number(v * factor), **({"when": when} if when else {})})
        if not items and b["base_buildtime"] is None:
            return None
        return {"time": clean_number(b["base_buildtime"] or 0), "items": items}

    def requires(self, b, category):
        nodes = [self.tr.node(b["potential"]), self.tr.node(b["allow"])]
        rules, possible = self.tr.as_requirements(combine("and", nodes))
        if category in OBTAINED:  # what its owner needs is not the player's empire: only how it is obtained
            return [{"type": "unmodelled", "i18nKey": OBTAINED[category]}]
        if not possible or not b["can_build"] and b["id"] not in self.parent:
            return [r for r in rules if r["type"] != "unmodelled"] + [{"type": "unmodelled", "i18nKey": "obtainedOther"}]
        return rules

    def chain(self, gid):
        """Simulator ids of the upgrade line of a building."""
        while gid in self.parent:
            gid = self.parent[gid]
        out, todo = [], [gid]
        while todo:
            gid = todo.pop()
            out.append(self.ids.building(gid))
            todo += [b for b in self.by_id[gid]["upgrades"] if self.ids.building(b) not in out]
        return out

    def limit(self, b):
        """Copies per planet: its own limit or, if it only comes from an upgrade, the one of what it upgrades."""
        own = b["planet_limit"]
        if isinstance(own, str):
            found = re.search(r"base = (\d+)", own)
            own = int(found.group(1)) if found else 1
        own = own or b["base_cap_amount"] or (1 if b["empire_limit"] else None)
        if not own and not b["can_build"] and b["id"] in self.parent:
            return self.limit(self.by_id[self.parent[b["id"]]])
        return own

    def district_jobs(self):
        """Jobs the districts give only with a civic: {game district: [{when, jobs}]}."""
        out = {}
        for d in sim_ids.load(self.data_dir, "districts")["items"]:
            for t in d["triggered_planet_modifier"] or []:
                modifier = t.get("modifier") or {}
                rule = self.rule(t.get("potential"))
                if isinstance(rule, bool) or '"civic"' not in json.dumps(rule):
                    continue
                factor = scale(modifier["_text"]) if "_text" in modifier else modifier.get("mult", 1)
                jobs = {self.ids.job(JOB_ADD.match(k).group(1)): clean_number(v * factor) for k, v in modifier.items()
                        if JOB_ADD.match(k) and isinstance(v, (int, float)) and factor and "dystopian" not in k}  # a swap of its own
                if jobs:
                    out.setdefault(d["id"], []).append({"when": rule, "jobs": jobs})
        return out

    def nomadic_zone_jobs(self):
        """T5612: jobs a zone adds only for a nomadic empire, once per copy (not ×3 / ×5 on the special bodies: each body has
        its own zone variant): {simulator specialization: {variant: [{when, jobs}]}}."""
        out = {}
        for option, zone in sim_ids.ZONES.items():
            for suffix in sim_ids.ZONE_VARIANTS:
                z = self.ids.zones.get(zone + suffix)
                for t in (z or {}).get("triggered_district_planet_modifier") or []:
                    if "is_nomadic = yes" not in " ".join((t.get("potential") or "").split()):
                        continue
                    rule = self.rule(t.get("potential"))
                    modifier = t.get("modifier") or {}
                    factor = scale(modifier["_text"]) if "_text" in modifier else modifier.get("mult", 1)
                    jobs = {self.ids.job(JOB_ADD.match(k).group(1)): clean_number(v * factor) for k, v in modifier.items()
                            if JOB_ADD.match(k) and isinstance(v, (int, float)) and factor}
                    if rule is not False and jobs:
                        out.setdefault(option, {}).setdefault(ZONE_VARIANT_KEYS[suffix], []).append({"when": rule, "jobs": jobs})
        return out

    def zone_sets(self):
        out = {}
        for option, zone in {"base": "zone_default", **sim_ids.ZONES}.items():
            z = self.ids.zones[zone]
            out[option] = {"permittedSets": z["included_building_sets"]} if z["included_building_sets"] else {"excludedSets": z["excluded_building_sets"]}
        return out

    def build(self):
        out = {}
        for b in self.items:
            if b["file"] == BRANCH_FILE:
                continue
            stem = b["file"].rsplit("/", 1)[1]
            category = next((c for k, c in FILE_CATEGORY.items() if stem.startswith(k)), None) or ("lathe" if "cosmogenesis_world" in b["building_sets"] else CATEGORY[b["category"]])
            base, conditional, scaled = self.effects(b)
            entry = {"game": b["id"], "img": sim_ids.asset(b), "category": category}
            if b["id"] in sim_ids.BUILDING_IDS:
                entry["i18nKey"] = sim_ids.BUILDING_IDS[b["id"]][1]
            parent = self.parent.get(b["id"])
            if parent:
                entry["upgradesFrom"] = self.ids.building(parent)
            if b["capital"]:
                entry["capital"] = b["capital_tier"] or 1
            limit = self.limit(b)
            entry["sets"] = b["building_sets"] or ["holding"]
            entry["requires"] = []
            for r in self.requires(b, category):  # "the planet does not have it yet" is a limit of 1
                if r["type"] == "not" and r["rule"]["type"] == "building" and set(r["rule"]["ids"]) & set(self.chain(b["id"])):
                    limit = limit or 1
                    others = [i for i in r["rule"]["ids"] if i not in self.chain(b["id"])]
                    if not others:
                        continue
                    r = {"type": "not", "rule": {"type": "building", "ids": others}}
                entry["requires"].append(r)
            entry["colonyLimit"] = limit or "none"
            entry["cost"] = self.cost(b)
            entry.update(base)
            if conditional:
                entry["conditional"] = conditional
            if scaled:
                entry["scaled"] = True
            out[self.ids.building(b["id"])] = entry
        for b in self.items:
            self.inherit(b, out, set())
        return out

    def inherit(self, b, out, done):
        """What only comes from an upgrade also needs what the building it upgrades needs (but its capital tier)."""
        entry, parent = out.get(self.ids.building(b["id"])), self.parent.get(b["id"])
        if b["id"] in done or not entry or b["can_build"] or b["capital"] or not parent or entry["category"] in OBTAINED:
            return
        done.add(b["id"])
        self.inherit(self.by_id[parent], out, done)
        own = entry["requires"]
        entry["requires"] = own + [r for r in out[self.ids.building(parent)]["requires"]
                                   if r not in own and r["type"] != "capitalTier" and not (r["type"] == "not" and r["rule"]["type"] == "building")]


JOBS_HEADER = """
/** Jobs one copy of a district gives only with a civic, by game district. */
export const DISTRICT_CIVIC_JOBS = {{
{jobs}
}};
/** Upkeep of one automated job (100 pops of workforce), by stratum. */
export const AUTOMATION_UPKEEP = {upkeep};
"""
ZONE_VARIANT_KEYS = {"": "base", "_arcology": "arcology", "_ring_world": "ringWorld", "_nexus": "nexus", "_hive": "hive"}
NOMADIC_ZONES_HEADER = """
/** T5612: jobs one copy of a district specialization adds only for a nomadic empire, by zone variant of the body
 * (base, arcology = Ecumenopolis, ringWorld, nexus = Machine World, hive = Hive World): [{ when, jobs }]. */
export const NOMADIC_ZONE_JOBS = {
"""
ZONES_HEADER = """
/** Building sets the slots of each district specialization permit (none: all but the excluded ones); "base" = the base slots. */
export const ZONE_SETS = {
"""
HEADER = """/**
 * Buildings of the planet simulator. GENERATED by `python tools/extract/build_sim_buildings.py` from the game files extractor
 * data (data/generated/{ruleset}/buildings.json): do not edit by hand. GDD §4.3.
 *
 * simulator id → {{ game: game id, img, category, i18nKey, upgradesFrom, capital: capital tier, colonyLimit, sets, requires, cost }}
 * and what one copy gives, described in js/building-effects.js; `conditional` = more of it while `when` holds, `info` = game
 * modifiers the simulator does not compute, `scaled` = part of it depends on something the simulator does not count.
 */
export const GAME_BUILDINGS = {{
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="data/generated/<rulesetId>/ folder (default: the newest)")
    ap.add_argument("--check", action="store_true", help="exit 1 if the file is not up to date")
    args = ap.parse_args()
    data_dir = args.data or sim_ids.newest_data_dir()
    builder = Buildings(data_dir, sim_ids.Ids(data_dir))
    items = builder.build()
    dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    text = HEADER.format(ruleset=builder.ruleset) + "\n".join(f"  {json.dumps(k)}: {dump(v)}," for k, v in items.items()) + "\n};\n"
    text += ZONES_HEADER + "\n".join(f"  {json.dumps(k)}: {dump(v)}," for k, v in builder.zone_sets().items()) + "\n};\n"
    text += NOMADIC_ZONES_HEADER + "\n".join(f"  {json.dumps(k)}: {dump(v)}," for k, v in builder.nomadic_zone_jobs().items()) + "\n};\n"
    upkeep = sim_ids.load(data_dir, "living_standards")["automation_upkeep"]
    text += JOBS_HEADER.format(jobs="\n".join(f"  {json.dumps(k)}: {dump(v)}," for k, v in builder.district_jobs().items()),
                               upkeep=dump({s: upkeep[s] for s in ("ruler", "specialist", "worker")}))
    if args.check:
        current = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        print("up to date" if current == text else "stale")
        sys.exit(current != text)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"{len(items)} buildings; not computed modifiers: {len(builder.info)} {sorted(builder.info)}")
    print(f"unknown conditions: {builder.tr.unknown}\nwritten {OUT}")


if __name__ == "__main__":
    main()
