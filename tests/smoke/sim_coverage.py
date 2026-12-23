"""Planet simulator: every building and job of the game files is in it (section 51): coverage against data/generated/, the
generated data files are up to date, and jobs entered by hand."""
import json, os, subprocess, sys
from smoke.common import check, ROOT

DATA = os.path.join(ROOT, "data", "generated", "stellaris-pc-4.6.0")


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
    modules = ids.sim["modules"]
    pd = modules["planet-data.js"]
    # what the page shows: catalogue, capital lines and branch offices (legal and illegal)
    shown = {b["game"] for b in pd["BUILDINGS"]} | {b["game"] for line in pd["CAPITAL_SETS"].values() for b in line}
    branch = [b["id"] for b in items("buildings") if b["file"] == "common/buildings/14_branch_office_buildings.txt" and b["id"] in ids.game["buildings"]]
    missing = [b["id"] for b in items("buildings") if b["id"] not in shown and b["id"] not in branch]
    check("coverage (T5101): every building of the game files is in the simulator", not missing, missing)
    stale = [s for s in ("build_sim_jobs.py", "build_sim_buildings.py", "build_origin_data.py") if subprocess.run([sys.executable, os.path.join(ROOT, "tools", "extract", s), "--check"], cwd=ROOT, capture_output=True).returncode]
    check("coverage (T5101): the generated simulator data is up to date with the extracted files", not stale, stale)

    # T5103: jobs no building gives, entered by hand and saved with the planet
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await pg.evaluate("()=>{const s=document.querySelector('.planet-manual-jobs-select');s.value='livestock';s.dispatchEvent(new Event('change'))}")
    await pg.evaluate("()=>{const i=document.querySelector('[data-manual-job=livestock]');i.value='300';i.dispatchEvent(new Event('change'))}")
    text = await pg.inner_text("#planet-summary")
    saved = await pg.evaluate("async()=>(await import('./js/planet-sim-config.js')).capturePlanetConfig().manualJobs")
    check("other jobs (T5103): 300 Livestock added by hand, saved with the planet", "Livestock · created 300" in text and saved == {"livestock": 300}, (saved, text[:300]))
    kept = await pg.evaluate("async()=>{const r=(await import('./js/planet-library.js')).sanitizePlanetData({districts:{},built:{},manualJobs:{livestock:300,bad:-1},empireCapital:true,civicInputs:{rulerLevel:4,x:1}});return [r.manualJobs,r.empireCapital,r.civicInputs]}")
    check("saved planets (T5103, T5107, T5117): the Library keeps the jobs by hand, the empire capital and the values of the civics", kept == [{"livestock": 300}, True, {"rulerLevel": 4}], kept)
    names = await pg.evaluate("()=>[...document.querySelectorAll('.planet-manual-jobs-select option')].map(o=>o.textContent)")
    check("other jobs (T5103): every job has its official name", len(names) > 250 and not any("_" in n or "[" in n or "undefined" in n for n in names), [n for n in names if "_" in n or "[" in n][:10])
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)

    # T5107–T5115: what the buildings give on the planet (js/building-effects.js)
    r = await pg.evaluate("""async()=>{
      const S=await import('./js/planet-sim-state.js'),P=await import('./js/planet-sim.js'),E=await import('./js/planet-sim-economy.js'),D=await import('./js/planet-state.js');
      const out={}, put=(...ids)=>{S.builtMap.clear();ids.forEach((id,i)=>S.builtMap.set(`base-${i+1}`,id));P.refresh();return E.computeTotals()};
      S.sim.capitalTierIndex=1; S.districtState.generator.count=3; S.districtState.generator.optionId='energyGeneration';
      let t=put(); out.pops=t.conditions.pops; out.energy=t.breakdown.energy.jobsModifier;
      S.builtMap.set('generator-spec-1','building_automation_technician_1'); P.refresh(); t=E.computeTotals();
      out.automated=[out.pops-t.conditions.pops, t.conditions.automatedPops, t.jobCapacities.technician/100*0.25]; S.builtMap.clear();
      S.districtState.generator.count=0; S.districtState.generator.optionId=null;
      out.event=put('building_great_pyramid').breakdown.food.buildingFlat;
      out.fallen=put('building_ancient_palace').jobCapacities;
      S.overlordHoldings.present=true;S.overlordHoldings.limitTerm=1;S.overlordHoldings.slots[0]='holding_garrison';
      out.holding=put().conditions.crime.fromBuildings;S.overlordHoldings.present=false;S.overlordHoldings.slots[0]=null;
      put('paradise_domes');
      S.sim.capitalTierIndex=0; out.capital=[];
      for(const id of ['resortWorld','thrallWorld','']){S.sim.selectedDesignationId=id;P.refresh();out.capital.push(document.querySelector('#planet-capital-name').textContent)}
      const box=document.querySelector('#planet-empire-capital'); box.click(); out.saved=P.capturePlanetConfig().empireCapital; box.click();
      S.builtMap.clear(); P.refresh(); return out}""")
    check("buildings (T5108): an Automation Building staffs 25 % of the Technicians without pops", r["automated"][0] == r["automated"][1] == r["automated"][2] > 0, r["automated"])
    check("buildings (T5107): Planetary Administration gives +5 % efficiency to every job", r["energy"] > 0, r["energy"])
    check("buildings (T5110, T5111, T5112): event, fallen empire and overlord buildings can be placed and count", r["event"] == 2 and any(j.startswith("fe_") for j in r["fallen"]) and r["holding"] == -10, r)
    check("buildings (T5107): the designation gives the Resort and Thrall capitals, and back", r["capital"][0].startswith("Resort") and r["capital"][1].startswith("Governor") and "Administration" in r["capital"][2] or "Shelter" in r["capital"][2], r["capital"])
    check("buildings (T5107): 'Empire capital' is saved with the planet", r["saved"] is True, r["saved"])
    bad = await pg.evaluate("""async()=>{
      const S=await import('./js/planet-sim-state.js'),R=await import('./js/planet-sim-rules.js'),E=await import('./js/planet-sim-economy.js'),D=await import('./js/planet-state.js'),B=await import('./js/planet-data.js'),C=await import('./js/planet-sim-conditions-ui.js');
      const bad=[]; S.sim.capitalTierIndex=1;
      for(const empire of [{ethicIds:['egalitarian'],authorityId:'democratic',speciesType:'organic'},{ethicIds:['gestaltConsciousness'],authorityId:'machineIntelligence',speciesType:'machine'}]){
        D.updatePlanetState({...empire,civicIds:[],originId:null});
        for(const b of B.BUILDINGS){S.builtMap.clear();S.builtMap.set('base-1',b.id);const t=E.computeTotals();C.renderModifiers(t);
          if(t.inconsistencies.length||/undefined|NaN|@|_/.test(document.querySelector('#planet-modifiers').innerText)||Object.values(t.resourceTotals).some(Number.isNaN)||!Number.isFinite(t.conditions.stability.value))bad.push([b.id,t.inconsistencies[0]])}}
      S.builtMap.clear();D.updatePlanetState({ethicIds:[],authorityId:null});return bad}""")
    check("buildings (T5107–T5115): every building gives consistent totals and no raw text in the panels", bad == [], bad[:12])
    closed = await pg.evaluate("()=>[...document.querySelectorAll('.planet-catalog-category')].filter(d=>!d.open).map(d=>d.querySelector('summary').textContent)")
    notes = await pg.evaluate("()=>[...document.querySelectorAll('.planet-catalog-item')].find(x=>x.textContent.includes('Great Pyramid')).title")
    check("catalogue (T5101): buildings no player simply builds are in closed categories, with how they are obtained", {"Fallen empires", "Pre-FTL civilizations", "From events"} <= set(closed) and "Overlord holdings" not in closed and "obtained from an event" in notes, (closed, notes))
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)

    # T5602: what needs the empire is disabled with the reason (hover and tap); the Planet tab says to set up the empire first
    r = await pg.evaluate("""async()=>{const D=await import('./js/planet-state.js'),P=await import('./js/planet-sim.js');
      const notice=()=>!document.querySelector('#planet-empire-first').hidden;
      const out={first:notice()};
      const locked=()=>[...document.querySelectorAll('.planet-catalog-locked .planet-catalog-item')];
      const gestaltOnly=locked().find(b=>/gestalt/i.test(b.title));
      out.locked=[locked().length,!!gestaltOnly,gestaltOnly?.getAttribute('aria-disabled'),gestaltOnly?.title||''];
      gestaltOnly?.click(); out.tap=(document.querySelector('#planet-sim-notice')?.textContent||'')===gestaltOnly?.title;
      const opt=[...document.querySelectorAll('#planet-designation-select option')].find(o=>o.disabled&&/Empire tab/.test(o.textContent));
      out.designation=opt?opt.textContent:'';
      D.updatePlanetState({ethicIds:['gestaltConsciousness'],authorityId:'hiveMind',civicIds:[],originId:null}); P.refresh();
      out.after=notice(); out.unlocked=!locked().some(b=>b.dataset.buildingId===gestaltOnly?.dataset.buildingId);
      D.updatePlanetState({ethicIds:[],authorityId:null}); P.refresh(); return out}""")
    check("empire first (T5602): with no empire the Planet tab says to set it up first, and not after", r["first"] is True and r["after"] is False, r)
    check("empire first (T5602): a building that needs the empire is listed disabled with the reason and 'Empire tab' (hover and tap), and unlocked by the empire",
          r["locked"][0] > 0 and r["locked"][1] and r["locked"][2] == "true" and "Empire tab" in r["locked"][3] and r["tap"] and r["unlocked"], r)
    check("empire first (T5602): designations that need the empire say to set it in the Empire tab", "Empire tab" in r["designation"], r["designation"])
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
