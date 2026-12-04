"""Planet simulator: every building and job of the game files is in it (section 51): coverage against data/generated/, the
generated data files are up to date, and jobs entered by hand."""
import json, os, subprocess, sys
from smoke.common import check, ROOT

DATA = os.path.join(ROOT, "data", "generated", "stellaris-pc-4.6.0")
# Buildings not in the simulator yet, by game file (T5107–T5115 empty it).
PENDING_FILES = {
    "common/buildings/00_capital_buildings.txt", "common/buildings/01_pop_assembly_buildings.txt", "common/buildings/02_government_buildings.txt",
    "common/buildings/03_resource_buildings.txt", "common/buildings/04_manufacturing_buildings.txt", "common/buildings/05_research_buildings.txt",
    "common/buildings/06_trade_buildings.txt", "common/buildings/07_amenity_buildings.txt", "common/buildings/08_unity_buildings.txt",
    "common/buildings/09_army_buildings.txt", "common/buildings/10_deposit_buildings.txt", "common/buildings/11_primitive_buildings.txt",
    "common/buildings/12_event_buildings.txt", "common/buildings/13_fallen_empire_buildings.txt", "common/buildings/15_overlord_holdings.txt",
    "common/buildings/16_first_contact_buildings.txt", "common/buildings/17_paragon_buildings.txt", "common/buildings/19_cosmic_storm_buildings.txt",
    "common/buildings/20_machine_age_buildings.txt", "common/buildings/21_grand_archive_buildings.txt", "common/buildings/21_wilderness_buildings.txt",
    "common/buildings/22_biogenesis_buildings.txt", "common/buildings/22_extreme_frontiers_buildings.txt", "common/buildings/23_shroud_buildings.txt",
    "common/buildings/24_nomads_buildings.txt", "common/buildings/25_forceofwill_buildings.txt",
}


def items(name):
    with open(os.path.join(DATA, name + ".json"), encoding="utf-8") as f:
        return json.load(f)["items"]


async def run(t):
    pg = t.pg
    sys.path.insert(0, os.path.join(ROOT, "tools", "extract"))
    import sim_ids
    ids = sim_ids.Ids(DATA)
    jobs = {j["game"] for j in ids.sim["modules"]["game-job-data.js"]["GAME_JOBS"].values()}
    missing = [i for j in items("jobs") for i in [j["id"]] + [s["id"] for s in j["swaps"] if s["id"]] if i not in jobs]
    check("coverage (T5101): every job and job swap of the game files is in the simulator", not missing, missing)
    missing = [b["id"] for b in items("buildings") if b["id"] not in ids.game["buildings"] and b["file"] not in PENDING_FILES]
    check("coverage (T5101): every building of the game files is in the simulator (but the pending files)", not missing, missing)
    stale = [s for s in ("build_sim_jobs.py",) if subprocess.run([sys.executable, os.path.join(ROOT, "tools", "extract", s), "--check"], cwd=ROOT, capture_output=True).returncode]
    check("coverage (T5101): the generated simulator data is up to date with the extracted files", not stale, stale)

    # T5103: jobs no building gives, entered by hand and saved with the planet
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await pg.evaluate("()=>{const s=document.querySelector('.planet-manual-jobs-select');s.value='livestock';s.dispatchEvent(new Event('change'))}")
    await pg.evaluate("()=>{const i=document.querySelector('[data-manual-job=livestock]');i.value='300';i.dispatchEvent(new Event('change'))}")
    text = await pg.inner_text("#planet-summary")
    saved = await pg.evaluate("async()=>(await import('./js/planet-sim-config.js')).capturePlanetConfig().manualJobs")
    check("other jobs (T5103): 300 Livestock added by hand, saved with the planet", "Livestock · created 300" in text and saved == {"livestock": 300}, (saved, text[:300]))
    names = await pg.evaluate("()=>[...document.querySelectorAll('.planet-manual-jobs-select option')].map(o=>o.textContent)")
    check("other jobs (T5103): every job has its official name", len(names) > 250 and not any("_" in n or "[" in n or "undefined" in n for n in names), [n for n in names if "_" in n or "[" in n][:10])
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
