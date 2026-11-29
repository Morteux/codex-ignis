"""Simulator data switched to the 4.6.0 game files (T2523): the collections are tagged with 4.6.0 and the values
changed in T2523 equal the extractor output of data/generated/stellaris-pc-4.6.0/."""
import json, os, subprocess, sys
from smoke.common import check, ROOT

RULESET = "stellaris-pc-4.6.0"
SWITCHED = ["buildings", "capitalBuildings", "districts", "jobs", "ethics", "edicts", "branchOffices", "jobSwaps", "bodyTypeRules"]


def game(set_name):
    with open(os.path.join(ROOT, "data", "generated", RULESET, set_name + ".json"), encoding="utf-8") as f:
        items = json.load(f)["items"]
    out = {}
    for item in items:
        out[item["id"]] = item
        for swap in item.get("swaps") or []:
            out.setdefault(swap["id"], swap)
    return out


def flat(entries):
    """Unconditional resources of a game `resources` list ({resource: amount})."""
    out = {}
    for e in entries or []:
        if not e.get("trigger") and "mult" not in e:
            for k, v in e.items():
                out[{"physics_research": "physics", "society_research": "society", "engineering_research": "engineering"}.get(k, k)] = v
    return out


async def run(t):
    sys.path.insert(0, os.path.join(ROOT, "tools", "extract"))
    import report_differences as rd
    sim = rd.load_simulator()
    m = sim["modules"]
    buildings = {b["id"]: b for b in m["planet-data.js"]["BUILDINGS"]}
    capitals = {b["id"]: b for chain in m["planet-data.js"]["CAPITAL_SETS"].values() for b in chain}
    districts = m["body-type-data.js"]["SPECIAL_DISTRICTS"]
    swaps = {s["id"]: s for s in m["job-swap-data.js"]["JOB_SWAPS"]}
    gb, gd, gj, ge = game("buildings"), game("districts"), game("jobs"), game("ethics")

    script = "import {DATA_COLLECTIONS as c} from './js/data-version.js'; console.log(JSON.stringify(c));"
    collections = json.loads(subprocess.run(["node", "--input-type=module", "-e", script], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    wrong = [c for c in SWITCHED if collections[c].get("rulesetId") != RULESET or not any(s.startswith("game files 4.6.0") for s in collections[c]["sources"])]
    check("data switch (T2523): the switched collections are tagged stellaris-pc-4.6.0 with their game folders as sources", not wrong, wrong)

    def cost(b):
        return {i["resource"]: i["amount"] for i in b["cost"]["items"] if i.get("when") != "nomadic"}

    pairs = {"lathe_validator": "building_lathe_validator", "lathe_cogitator": "building_lathe_cogitator", "lathe_reactor": "building_lathe_reactor",
             "chemical_plants": "building_chemical_plant", "synthetic_crystal_plants": "building_crystal_plant",
             "research_supply_depot": "building_research_upkeep_1", "data_driven_theorem_facility": "building_research_efficiency_1",
             "vultaum_reality_computer": "building_vultaum_reality_computer",
             "ministry_of_production": "building_ministry_production", "alloy_nano_plants": "building_foundry_3", "life_systems_complex": "building_biolab_3"}
    bad = []
    for sid, gid in pairs.items():
        b, g = buildings[sid], gb[gid]
        gcost = {k: v for k, v in flat(g["resources"]["cost"]).items()}
        gcost.update({k: v for e in g["resources"]["cost"] if e.get("trigger") and "is_nomadic = no" in e["trigger"] and "ringworld_output_boost = yes" not in e["trigger"] for k, v in e.items() if k not in ("trigger", "mult")})
        gup = {k: -v for k, v in flat(g["resources"]["upkeep"]).items()}
        if cost(b) != gcost or b["upkeep"] != gup or b["cost"]["time"] != g["base_buildtime"]:
            bad.append((sid, cost(b), gcost, b["upkeep"], gup, b["cost"]["time"], g["base_buildtime"]))
    check("data switch (T2523): building costs, upkeep and build time equal the 4.6.0 game files (Lathe, chemical plants, research and foundry buildings)", not bad, bad)
    # Efficiency buildings: every cost line has a ring world trigger; the simulator keeps the one without the boost.
    eff = [(sid, cost(buildings[sid])) for sid, gid, res in (("metallurgical_research_lab", "building_foundry_efficiency_1", "volatile_motes"), ("distributed_design_center", "building_factory_efficiency_1", "rare_crystals"))
           if cost(buildings[sid]) != {"minerals": next(e["minerals"] for e in gb[gid]["resources"]["cost"] if "is_nomadic = no" in e.get("trigger", "") and "boost = no" in e["trigger"]),
                                       res: next(e[res] for e in gb[gid]["resources"]["cost"] if e.get("trigger") == "has_ringworld_output_boost = no")}]
    check("data switch (T2523): Metallurgical Research Lab and Distributed Design Center cost minerals (not energy), as in the 4.6.0 game files", not eff, eff)
    cap = [(sid, capitals[sid]["upkeep"], gb[gid]["upkeep"]) for sid, gid in (("administrative_array", "building_machine_capital"), ("planetary_processor", "building_machine_major_capital"))
           if capitals[sid]["upkeep"] != {k: -v for k, v in gb[gid]["upkeep"].items()}]
    check("data switch (T2523): machine capital upkeep equals the 4.6.0 game files", not cap, cap)

    dpairs = {"residentialArcology": "district_arcology_housing", "unspecializedArcology": "district_arcology_urban_1", "habitationDistrict": "district_hab_housing",
              "researchDistrict": "district_hab_science", "unspecializedNexus": "district_nexus_1", "neuralGate": "district_cosmogenesis_world_science"}
    dbad = []
    for sid, gid in dpairs.items():
        d, g = districts[sid], gd[gid]
        gcost = flat(g["resources"]["cost"]) or {k: v for e in g["resources"]["cost"] if e.get("trigger", "").startswith("NOT") for k, v in e.items() if k != "trigger"}
        gup = flat(g["resources"]["upkeep"]) or {k: v for e in g["resources"]["upkeep"] if e.get("trigger", "").startswith("NOT") for k, v in e.items() if k != "trigger"}
        if d["cost"] != gcost or d["upkeep"] != {k: -v for k, v in gup.items()} or d["time"] != g["base_buildtime"] or d["housing"] != g["planet_modifier"]["planet_housing_add"]:
            dbad.append((sid, d["cost"], gcost, d["upkeep"], gup, d["time"], g["base_buildtime"], d["housing"]))
    check("data switch (T2523): special district cost, upkeep, build time and housing equal the 4.6.0 game files", not dbad, dbad)
    cluster = districts["unspecializedCluster"]["housing"] == gd["district_hive_1"]["planet_modifier"]["planet_housing_add"] + 600
    check("data switch (T2523): the Unspecialized Cluster keeps 1200 + 600 on a Hive World (triggered modifier of district_hive_1)",
          cluster and any(x.get("modifier", {}).get("planet_housing_add") == 600 for x in gd["district_hive_1"]["triggered_planet_modifier"]), districts["unspecializedCluster"]["housing"])

    jbad = []
    for sid in ("astral_researcher", "nanotech_researcher", "munitions_decommissioner", "dimensional_portal_researcher", "technophant", "haruspex", "culture_worker"):
        out = {k: v for k, v in swaps[sid]["output"].items() if v > 0 and k != "amenities"}
        produced = {k: v for k, v in flat(gj[sid]["resources"]["produces"]).items() if k != "sr_dark_matter"}
        upkeep = flat(gj[sid]["resources"]["upkeep"])
        if out != produced or any(swaps[sid]["output"].get(k) != -v for k, v in upkeep.items()):
            jbad.append((sid, swaps[sid]["output"], produced, upkeep))
    check("data switch (T2523): job swap outputs and upkeep equal the 4.6.0 game files (research swaps, Technophant, Haruspex, Culture Worker)", not jbad, jbad)

    # T2528: building sets of the game files (simulator names: generator = "energy", farming = "food").
    set_names = {"generator": "energy", "farming": "food"}
    sets = {sid: (buildings[sid]["sets"], [set_names.get(x, x) for x in gb[gid]["building_sets"]]) for sid, gid in
            (("waste_reprocessing_center", "building_waste_reprocessing_center"), ("baol_organic_plant", "building_baol_organic_plant"))}
    commercial = next(o for o in m["planet-data.js"]["DISTRICTS"]["urban"]["specializationOptions"] if o["id"] == "commercialNexus")
    check("data switch (T2528): Waste Reprocessing Center in the urban and generator sets, Baol Organic Plant in farming and factory, and the Commercial Nexus allows the urban set",
          all(a == b for a, b in sets.values()) and "urban" in commercial["permittedSets"], (sets, commercial["permittedSets"]))
    icons = {e["id"]: (e.get("icon") or {}).get("asset") for e in ge.values()}
    ebad = [k for k, v in m["empire-data.js"]["ETHIC_ICONS"].items() if not k.startswith("fanatic") and k != "gestaltConsciousness"
            and v != icons.get("ethic_" + "".join("_" + c.lower() if c.isupper() else c for c in k))]
    check("data switch (T2523): the moderate ethic icons are the ones of the 4.6.0 game files", not ebad, ebad)

    # T2530: effects of designations, policies, authorities, planet modifiers and planetary features compared with the
    # 4.6.0 modifiers (report_differences.py) and switched; collections tagged and the save stamp moved to 4.6.0.
    switched_effects = ["designations", "authorities", "policies", "planetModifiers", "planetaryFeatures"]
    wrong = [c for c in switched_effects if collections.get(c, {}).get("rulesetId") != RULESET or not any(s.startswith("game files 4.6.0") for s in collections[c]["sources"])]
    check("data switch (T2530): designations, authorities, policies, planet modifiers and planetary features are tagged stellaris-pc-4.6.0", not wrong, wrong)
    data_dir = os.path.join(ROOT, "data", "generated", RULESET)
    sets = {}
    for f in os.listdir(data_dir):
        if f.endswith(".json") and f != "manifest.json":
            with open(os.path.join(data_dir, f), encoding="utf-8") as fh:
                d = json.load(fh)
            sets[d["set"]] = d
    rd.set_context(sim, sets)
    items = rd.sim_items(sim)
    left = {}
    for set_name in rd.EFFECT_SETS:
        pairs, _ = rd.match(set_name, items[set_name], rd.game_items(set_name, sets[set_name], sets))
        for s, g, _how in pairs:
            if g:
                diffs = [d[0] for d in rd.compare(set_name, s, g) if d[0].startswith("modifiers.")]
                if diffs:
                    left[s.id] = diffs
    # documented in DECISIONS_TO_REVIEW.md (T2530): not switched
    known = {"tranquilWorld": ["modifiers.job_efficiency:synapse_drone"], "nanotechWorld": ["modifiers.planet_jobs_worker_produces_mult"]}
    check("data switch (T2530): no modelled effect differs from the 4.6.0 game modifiers (except the two documented ones)", left == known, left)
    des = {x["id"]: x["jobEfficiency"] for x in m["designation-data.js"]["DESIGNATIONS"]}
    check("data switch (T2530): switched values, e.g. Nest World +15 % traders, Resort World +15 % entertainers, Tech-World +15 % Experiment Engineers",
          des["nestWorld"].get("trader") == 0.15 and des["resortWorld"] == {"entertainer": 0.15} and des["techWorld"].get("experiment_engineer") == 0.15,
          (des["nestWorld"], des["resortWorld"], des["techWorld"]))
    script = ("import {CURRENT_RULESET_ID as c, checkRuleset, stampRuleset} from './js/data-version.js';"
              "console.log(JSON.stringify([c, stampRuleset({}).rulesetId, checkRuleset({rulesetId:'stellaris-pc-4.5.2'}).status]));")
    stamp = json.loads(subprocess.run(["node", "--input-type=module", "-e", script], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    check("data switch (T2530): saved planets are stamped stellaris-pc-4.6.0 and files saved with 4.5.2 still import", stamp == [RULESET, RULESET, "ok"], stamp)

    # T1402: final review against the 4.6.0 game files.
    zones = {z["id"]: z for z in sets["zones"]["items"]}
    outputs = m["planet-data.js"]["JOB_OUTPUTS"]
    zbad = []
    for sid, base, zid, res, base_res in (("crystal_miner", "miner", "zone_rare_crystals", "rare_crystals", "minerals"),
                                          ("mote_harvester", "technician", "zone_volatile_motes", "volatile_motes", "energy"),
                                          ("gas_extractor", "farmer", "zone_exotic_gases", "exotic_gases", "food")):
        pm = zones[zid]["planet_modifier"]
        add = next(v for k, v in pm.items() if k.endswith(res + "_produces_add"))
        loss = next(v for k, v in pm.items() if k.endswith(base_res + "_produces_add"))
        want = {base_res: flat(gj[base]["resources"]["produces"])[base_res] + loss, res: add}
        if outputs[sid] != want or swaps[sid]["output"] != want:
            zbad.append((sid, outputs[sid], swaps[sid]["output"], want))
    check("final review (T1402): Crystal Miner, Mote Harvester and Gas Extractor = base job + the planet modifier of their 4.6.0 zone (+0.75)", not zbad, zbad)
    sim_job = {"coordinator": "synapse_drone", "technician_drone": "technician"}
    def game_jobs(g):
        jobs = {sim_job.get(k, k): v for k, v in (g.get("jobs") or {}).items()}
        for c in g.get("jobs_conditional") or []:
            if c.get("potential", "").strip() == "exists = owner" or ("is_regular_empire = yes" in c.get("potential", "") and "NOT = {\n\t\thas_valid_civic = civic_dystopian_society" in c["potential"]) \
                    or ("is_regular_empire = yes" in c.get("potential", "") and "is_tankbound_empire = no" in c["potential"] and "tr_virtuality_4" not in c["potential"]):
                for k, v in c["jobs"].items():
                    jobs[sim_job.get(k, k)] = jobs.get(sim_job.get(k, k), 0) + v
        return jobs
    seg = {sid: (districts[sid].get("jobs"), game_jobs(gd[gid]), districts[sid].get("technologyJobs")) for sid, gid in
           (("citySegment", "district_rw_city"), ("hiveSegment", "district_rw_hive"), ("nexusSegment", "district_rw_nexus"), ("residentialArcology", "district_arcology_housing"))}
    check("final review (T1402): ring world segment and Residential Arcology jobs equal the 4.6.0 districts (no Logistics Drones, 1 Enforcer / Coordinator / Tech-Drone)",
          all(s == g and not tj for s, g, tj in seg.values()), seg)
    lathe = {b["id"]: b for b in m["body-type-data.js"]["SPECIAL_CAPITAL_SETS"]["synapticLathe"]}
    costs = {"administrative_park": cost(buildings["administrative_park"]), "administrative_complex": cost(buildings["administrative_complex"]),
             "civilian_fabricators_nomadic": {i["resource"]: i["amount"] for i in buildings["civilian_fabricators"]["cost"]["items"] if i.get("when") == "nomadic"},
             "processing_unit_parallelized": lathe["processing_unit_parallelized"]["cost"], "processing_unit_vectorial": lathe["processing_unit_vectorial"]["cost"],
             "colony_shelter": capitals["colony_shelter"]["upkeep"]}
    want = {"administrative_park": {"minerals": 600, "rare_crystals": 50}, "administrative_complex": {"minerals": 800, "rare_crystals": 100},
            "civilian_fabricators_nomadic": {"rare_crystals": 100, "volatile_motes": 60},
            "processing_unit_parallelized": gb["building_lathe_major_capital"]["cost"], "processing_unit_vectorial": gb["building_lathe_super_capital"]["cost"],
            "colony_shelter": {k: -v for k, v in gb["building_colony_shelter"]["upkeep"].items()}}
    check("final review (T1402): Administrative Park / Complex rare crystals, Civilian Fabricators nomadic motes, Synaptic Lathe capital costs and Colony Shelter upkeep from 4.6.0",
          costs == want and want["processing_unit_parallelized"] == {"alloys": 2500}, (costs, want))
    hab = {b["id"]: b["jobsByEmpire"] for b in m["body-type-data.js"]["SPECIAL_CAPITAL_SETS"]["habitat"]}
    hbad = []
    for sid, gid in (("habitat_administration", "building_hab_capital"), ("habitat_central_control", "building_hab_major_capital"), ("habitat_system_control", "building_hab_system_capital")):
        tpm = gb[gid]["triggered_planet_modifier"]
        gestalt = next(x["modifier"] for x in tpm if (x.get("potential") or "").replace("\t", "").replace("\n", " ").strip() == "exists = owner owner = { is_gestalt = yes }")
        machine = next(x["modifier"] for x in tpm if "is_machine_empire = yes" in (x.get("potential") or "") and "job_replicator_add" in x["modifier"] and "job_coordinator_add" in x["modifier"])
        hive = {"synapse_drone": gestalt["job_coordinator_add"], "hunter_seeker_drone": gestalt["job_patrol_drone_add"]}
        mach = {"coordinator": gestalt["job_coordinator_add"] + machine["job_coordinator_add"], "replicator": machine["job_replicator_add"], "hunter_seeker_drone": gestalt["job_patrol_drone_add"]}
        if hab[sid]["hiveMind"] != hive or hab[sid]["machineIntelligence"] != mach:
            hbad.append((sid, hab[sid], hive, mach))
    check("final review (T1402): habitat capitals give gestalt empires their 4.6.0 Synapse Drones / Coordinators, Replicators and Hunter-Seeker Drones", not hbad, hbad)

    # T1402: civic icons are the game textures, designation names the game ones, and the trade designations include
    # the Logistics Drone (4.6.0 trader job group); only the two documented T2530 effects differ.
    civ_left, des_left = {}, {}
    for set_name, out in (("civics", civ_left), ("designations", des_left)):
        pairs, _ = rd.match(set_name, items[set_name], rd.game_items(set_name, sets[set_name], sets))
        for s, g, _how in pairs:
            if g:
                diffs = [d[0] for d in rd.compare(set_name, s, g)]
                if diffs:
                    out[s.id] = diffs
    check("final review (T1402): civics (names, icons) and designations (names, effects) equal the 4.6.0 game files, but for the two T2530 ones",
          civ_left == {} and des_left == known, (civ_left, des_left))
    jobs_left = {}
    pairs, _ = rd.match("jobs", items["jobs"], rd.game_items("jobs", sets["jobs"], sets))
    for s, g, _how in pairs:
        if g and s.id in ("logistic_drone", "noble_researcher"):
            jobs_left[s.id] = [d[0] for d in rd.compare("jobs", s, g) if d[0] == "name"]
    check("final review (T1402): Logistic Drone and Noble Scientist carry their 4.6.0 English names",
          jobs_left == {"logistic_drone": [], "noble_researcher": []}, jobs_left)

    # T1407: the edict effects equal the 4.6.0 edict modifiers (only the English spelling "Unraveling" differs).
    pairs, _ = rd.match("edicts", items["edicts"], rd.game_items("edicts", sets["edicts"], sets))
    edicts_left = {s.id: [d[0] for d in rd.compare("edicts", s, g)] for s, g, _how in pairs if g and rd.compare("edicts", s, g)}
    check("edicts (T1407): every edict effect, cost and upkeep equals the 4.6.0 game files (Thought Pre-Emption +5 stability, "
          "Veneration of Saints on Bureaucrats, Experiment Engineers in the research edicts)",
          edicts_left == {"darkMatterUnraveling": ["name"]} and all(s.values.get("modifiers") for s, g, _how in pairs), edicts_left)

    # T1403 / T1407: after the final review every simulator collection is verified against the 4.6.0 game files, but
    # the stacking rules (engine behaviour, not in the game files).
    st = json.loads(subprocess.run(["node", "--input-type=module", "-e",
        "import * as v from './js/data-version.js'; console.log(JSON.stringify(Object.fromEntries(Object.entries(v.DATA_COLLECTIONS).map(([k,c])=>[k,[c.verification,c.rulesetId]]))))"],
        cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    odd = {k: v for k, v in st.items() if v != ["game-data-verified", RULESET]}
    check("verification (T1403, T1407): every collection is game-data-verified on 4.6.0 but the stacking rules (unverified)",
          odd == {"stackingRules": ["unverified", "stellaris-pc-4.5.2"]}, odd)

    # T1405: the final data delivery (data/final/<rulesetId>/) is a fresh build of the current data files.
    deliver = subprocess.run(["node", os.path.join(ROOT, "tools", "extract", "deliver_final_data.mjs"), "--check"], cwd=ROOT, capture_output=True, text=True)
    with open(os.path.join(ROOT, "data", "final", RULESET, "manifest.json"), encoding="utf-8") as fh:
        fm = json.load(fh)
    check("final data (T1405): data/final/stellaris-pc-4.6.0/ is up to date (manifest hashes, collections, simulator data) and names the 4.6.0 game version",
          deliver.returncode == 0 and fm["gameVersion"].startswith("Corona Borealis v4.6.0") and fm["collections"]["buildings"]["verification"] == "game-data-verified"
          and "js/planet-data.js" in fm["files"], deliver.stdout + deliver.stderr)
