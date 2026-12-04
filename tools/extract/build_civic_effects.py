"""Civic effects of the simulator (js/civic-effects-data.js) from the modifiers of the extracted civics:
python tools/extract/build_civic_effects.py [--data DIR] [--out FILE] [--check]

Each simulator civic key (data/localisation/game-name-keys.json, `civic…` keys) gets the effects of its game
civic's `modifier` and of the `swap_type` blocks whose trigger the simulator can tell (TRIGGERS), translated with
MODIFIERS. A key that groups several game civics keeps only the effects every one of them has. Modifiers that
change the planet but have no equivalent in the simulator are listed in NOT_APPLIED; any other `planet_`, `pop_`…
modifier stops the build, so a new game version cannot lose one unnoticed.
--check exits 1 if the file is not up to date and writes nothing."""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_civic_rules import KEYS_FILE, ROOT, newest_data_dir  # noqa: E402

OUT = os.path.join(ROOT, "js", "civic-effects-data.js")

# Simulator jobs of each economic category (job swaps inherit the modifiers of their base job).
JOBS = {"planet_bureaucrats": ["bureaucrat", "mortal_initiate"], "planet_soldiers": ["soldier"],
        "planet_enforcers": ["enforcer"], "planet_doctors": ["medical_worker"], "planet_traders": ["trader"],
        "planet_augmentors": ["augmentor"], "planet_miners": ["miner"], "planet_technician": ["technician"],
        "planet_farmers": ["farmer"], "planet_pop_assemblers": ["spawning_drone", "roboticist", "replicator"],
        "planet_purge_jobs": ["@planet_purge_jobs"],  # every purge job (entered by hand)
        "planet_maintenance_drones": ["civilian"]}  # the gestalt civilians are the Maintenance Drones
RESOURCES = {"physics_research": "physics", "society_research": "society", "engineering_research": "engineering"}
JOB_ADD = re.compile("^(" + "|".join(JOBS) + r")_(\w+)_(produces|upkeep)_add$")

# game modifier → [(effect type, target)]; the game's happiness fractions are points here (0.05 → 5).
MODIFIERS = {
    "country_unity_produces_mult": [("resourceMult", {"resource": "unity"})],
    "planet_jobs_produces_mult": [("jobResourcePct", {"resource": "all"})],
    "planet_jobs_unity_produces_mult": [("jobResourcePct", {"resource": "unity"})],
    "planet_jobs_specialist_produces_mult": [("stratumOutput", {"stratum": "specialist"})],
    "planet_jobs_worker_produces_mult": [("stratumOutput", {"stratum": "worker"})],
    "planet_jobs_simple_drone_produces_mult": [("stratumOutput", {"stratum": "worker"})],
    "pop_cat_ruler_bonus_workforce_mult": [("stratumEfficiency", {"stratum": "ruler"})],
    "enforcer_jobs_bonus_workforce_mult": [("jobEfficiency", {"job": "enforcer"})],
    "pop_soldier_bonus_workforce_mult": [("jobEfficiency", {"job": "soldier"})],
    "pop_artisan_drone_bonus_workforce_mult": [("jobEfficiency", {"job": "artisan"})],
    "planet_bureaucrats_upkeep_mult": [("jobUpkeep", {"job": j}) for j in JOBS["planet_bureaucrats"]],
    "planet_structures_upkeep_mult": [("structureUpkeep", {})],
    "planet_pops_upkeep_mult": [("popUpkeep", {"resource": "all"})],
    "planet_pops_robotics_upkeep_mult": [("popUpkeep", {"resource": "all", "species": "machine"})],
    "planet_pops_consumer_goods_upkeep_mult": [("popUpkeep", {"resource": "consumer_goods"})],
    "pop_amenities_usage_no_happiness_mult": [("amenitiesUsage", {})],
    "planet_crime_mult": [("crimeMult", {})],
    # Tankbound: share of the jobs staffed without pops, and what the automated jobs cost
    "job_farmer_automated_workforce_mult": [("automated", {"job": "farmer"})],
    "job_miner_automated_workforce_mult": [("automated", {"job": "miner"})],
    "job_technician_automated_workforce_mult": [("automated", {"job": "technician"})],
    "planet_automated_jobs_upkeep_mult": [("automatedUpkeep", {})],
    # efficiency per 10 % of crime, and per 10 % of habitability below 100 %
    "crime_experiment_engineer_bonus_workforce_mult": [("crimeEfficiency", {"job": "experiment_engineer"})],
    "low_habitability_bureaucrat_bonus_workforce_mult": [("habitabilityEfficiency", {"job": "bureaucrat"})],
    "planet_stability_add": [("condition", {"stat": "stability"})],
    "pop_happiness": [("condition", {"stat": "happiness"})],
    "pop_citizen_happiness": [("condition", {"stat": "happiness"})],
    "citizen_pop_same_species_class_happiness": [("condition", {"stat": "happiness"})],
    "pop_cat_worker_happiness": [("condition", {"stat": "happiness", "stratum": "worker"})],
}
POINTS = {"pop_happiness", "pop_citizen_happiness", "citizen_pop_same_species_class_happiness", "pop_cat_worker_happiness"}

# Planet modifiers with nothing to change in the simulator.
NOT_APPLIED = {
    # costs and refunds; the build speed is applied by js/planet-sim-build-time.js
    "planet_building_build_speed_mult", "planet_structures_cost_mult", "planet_building_refund_mult",
    "planet_clear_blocker_speed_mult", "planet_branch_offices_cost_mult",
    # growth, resettlement, slaves, purges, other species, factions, ethics attraction, habitability, sensors
    "planet_pop_assembly_mult", "planet_resettlement_unemployed_mult", "planet_resettlement_unemployed_destination_mult",
    "pop_resettlement_cost_mult", "pop_slave_bonus_workforce_mult", "citizen_pop_different_species_class_happiness",
    "pop_factions_produces_mult", "pop_ethic_egalitarian_attraction_mult", "pop_ethic_spiritualist_attraction_mult",
    "pop_government_ethic_attraction", "pop_environment_tolerance", "planet_sensor_range_add",
}
PLANET = re.compile(r"^(planet_|pop_|citizen_|job_|country_unity_produces|\w+_bonus_workforce_mult$|\w+_jobs_)")

# swap_type triggers the simulator can tell: the condition of the effect ({} = always), or None = never.
TRIGGERS = {
    "is_species_class = MACHINE is_gestalt = no": {"species": "machine"},
    "is_wilderness_empire = no": {"wilderness": False},
    "is_wilderness_empire = yes": {"wilderness": True},
    "is_nomadic = no": {},
    "is_nomadic = yes": None,
}


def effects_of(modifier, when, civic):
    out = []
    for name, value in (modifier or {}).items():
        m = JOB_ADD.match(name)
        if m:
            category, resource, kind = m.groups()
            amount = -value if kind == "upkeep" else value
            kind = "jobStability" if resource == "stability" else "jobFlat"
            target = {} if resource == "stability" else {"resource": RESOURCES.get(resource, resource)}
            out += [{"type": kind, "job": job, **target, "value": amount, **when} for job in JOBS[category]]
        elif name in MODIFIERS:
            points = round(value * 100, 6) if name in POINTS else value
            out += [{"type": t, **target, "value": points, **when} for t, target in MODIFIERS[name]]
        elif PLANET.match(name) and name not in NOT_APPLIED:
            sys.exit(f"{civic}: modifier {name} is neither translated nor in NOT_APPLIED")
    return out


def build(data_dir):
    keys = json.load(open(KEYS_FILE, encoding="utf-8"))["keys"]
    raw = json.load(open(os.path.join(data_dir, "civics.json"), encoding="utf-8"))
    civics = {c["id"]: c for c in raw["items"]}
    result = {}
    for key in sorted(k for k in keys if k.startswith("civic")):
        variants = []
        for item in keys[key] if isinstance(keys[key], list) else [keys[key]]:
            civic = civics.get(item.split("/", 1)[1])
            if civic is None:  # a swapped name of another civic of the same key
                continue
            found = effects_of(civic["modifier"], {}, civic["id"])
            for swap in civic["swaps"]:
                trigger = " ".join((swap["trigger"] or "").split())
                when = TRIGGERS.get(trigger, "unknown")
                if when == "unknown":
                    if effects_of(swap["modifier"], {}, civic["id"]):
                        sys.exit(f"{civic['id']}: unknown swap trigger {trigger!r} with planet effects")
                elif when is not None:
                    found += effects_of(swap["modifier"], when, civic["id"])
            variants.append(found)
        common = [e for e in variants[0] if all(e in other for other in variants[1:])] if variants else []
        if common:
            result[key] = common
    return raw["rulesetId"], result


HEADER = """/**
 * Effects of the civics on the planet.
 *
 * GENERATED by tools/extract/build_civic_effects.py from the modifiers of the game civics
 * ({ruleset}, data/generated/{ruleset}/civics.json); do not edit by hand. The modifiers with no
 * equivalent in the simulator are listed in that script. Values per job are per 100 pops of the job.
 *
 * type: jobFlat / jobStability (per staffed job; "civilian" = Maintenance Drones), jobEfficiency, stratumEfficiency,
 * stratumOutput, jobUpkeep, jobResourcePct (% of what jobs produce), resourceMult (monthly %), popUpkeep,
 * structureUpkeep (buildings and districts), amenitiesUsage, crimeMult and condition (points); automated (share of the jobs with
 * no pops), automatedUpkeep, crimeEfficiency and habitabilityEfficiency (per 10 % of crime / of habitability below 100 %).
 * species / wilderness: only with that species type / with or without the Wilderness origin.
 */
export const CIVIC_EFFECTS = {{
"""

FOOTER = """
/** Effects of the chosen civics, each one with its civicKey, for a species type and an origin. */
export function civicEffects(civicIds, speciesType, originId) {
  return (civicIds || []).flatMap((civicKey) => (CIVIC_EFFECTS[civicKey] || [])
    .filter((effect) => (effect.species === undefined || effect.species === speciesType)
      && (effect.wilderness === undefined || effect.wilderness === (originId === "wilderness")))
    .map((effect) => ({ ...effect, civicKey })));
}
"""


def render(ruleset, effects):
    item = lambda e: "{ " + ", ".join(f"{k}: {json.dumps(v)}" for k, v in e.items()) + " }"
    body = ",\n".join(f"  {key}: [{', '.join(item(e) for e in effects[key])}]" for key in sorted(effects))
    return HEADER.format(ruleset=ruleset) + body + "\n};\n" + FOOTER


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="data/generated/<rulesetId>/ folder (default: the newest)")
    ap.add_argument("--out", default=OUT, help="output file (default: js/civic-effects-data.js)")
    ap.add_argument("--check", action="store_true", help="exit 1 if the file is not up to date")
    args = ap.parse_args()
    ruleset, effects = build(args.data or newest_data_dir())
    text = render(ruleset, effects)
    if args.check:
        current = open(args.out, encoding="utf-8").read() if os.path.exists(args.out) else ""
        print("up to date" if current == text else "stale")
        sys.exit(current != text)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"{len(effects)} civics with effects; wrote {args.out}")


if __name__ == "__main__":
    main()
