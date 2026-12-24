"""Planet simulator: effects of the civics on the planet (js/civic-effects-data.js)."""
import os, subprocess, sys
from smoke.common import check, approx, ROOT

ECONOMY = """async (config)=>{
  const {updatePlanetState}=await import('./js/planet-state.js');const {computeTotals}=await import('./js/planet-sim-economy.js');
  updatePlanetState({ethicIds:[],authorityId:null,originId:null,speciesType:'organic',...config,civicIds:[]});
  const run=()=>{const r=computeTotals();return {net:r.resourceTotals,produced:r.producedTotals,c:r.conditions,bad:r.inconsistencies.length,b:r.breakdown,kinds:r.modifiers.filter(m=>m.source.kind==='civic').length}};
  const a=run();updatePlanetState({civicIds:config.civicIds});const b=run();updatePlanetState({civicIds:[]});return [a,b]}"""


async def run(t):
    pg, tab = t.pg, t.tab
    script = os.path.join(ROOT, "tools", "extract", "build_civic_effects.py")
    current = subprocess.run([sys.executable, script, "--check"], capture_output=True, text=True)
    check("civic effects: js/civic-effects-data.js equals the game files", current.returncode == 0, current.stdout + current.stderr)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await tab("planet")
    await pg.evaluate("()=>{document.querySelectorAll('#planet-catalog details').forEach(d=>d.open=true);const f=(re)=>[...document.querySelectorAll('#planet-catalog button')].find(b=>re.test(b.innerText));f(/Commercial Zones/).click();f(/Alloy Foundries/).click()}")
    a, b = await pg.evaluate(ECONOMY, {"civicIds": ["civicSharedBurdens"]})
    check("Shared Burdens: +5 stability", (lambda s: s["civics"] == 5 and approx(s["value"], s["base"] + s["approvalBonus"] + s["jobs"] + 5 - s["housingPenalty"]))(b["c"]["stability"]) and b["kinds"] == 1 and a["kinds"] == 0, (a["c"]["stability"], b["c"]["stability"]))
    a, b = await pg.evaluate(ECONOMY, {"civicIds": ["civicMeritocracy"]})
    alloys = a["b"]["alloys"]["jobsBase"]
    check("Meritocracy: +10 % output of the specialist jobs", approx(b["b"]["alloys"].get("stratumJobMult", 0) - a["b"]["alloys"].get("stratumJobMult", 0), alloys * 0.1), (a["b"]["alloys"], b["b"]["alloys"]))
    a, b = await pg.evaluate(ECONOMY, {"civicIds": ["civicFreeTraders"]})
    check("Free Traders: +2 trade per Trader, own breakdown line", b["b"]["trade"].get("civicJobFlat", 0) > 0 and b["net"]["trade"] > a["net"]["trade"], b["b"]["trade"])
    a, b = await pg.evaluate(ECONOMY, {"civicIds": ["civicPlanetscapers"]})
    upkeep = -a["b"]["food"]["popUpkeepSpecies"]
    check("Planetscapers: +10 % resources from jobs and -15 % pop upkeep", approx(b["b"]["alloys"]["civicJobMult"], alloys * 0.1) and approx(b["b"]["food"]["popUpkeepCivics"], upkeep * 0.15) and "popUpkeepEdicts" not in b["b"]["food"], (b["b"]["alloys"], b["b"]["food"]))
    a, b = await pg.evaluate(ECONOMY, {"civicIds": ["civicGeneticIdentification", "civicIdealisticFoundation"]})
    check("Idealistic Foundation +10 happiness; Genetic Identification -15 % crime of the pops", approx(b["c"]["happiness"]["civics"], 10) and approx(b["c"]["crime"]["fromCivics"], -0.15 * b["c"]["crime"]["fromHappiness"]), b["c"]["crime"])
    a, b = await pg.evaluate(ECONOMY, {"ethicIds": ["gestaltConsciousness"], "authorityId": "machineIntelligence", "speciesType": "machine", "civicIds": ["civicMachineBuiltToLast", "civicMachineZeroWasteProtocols"]})
    check("Built to Last and Zero-Waste Protocols: less amenities usage, pop and building upkeep", b["c"]["amenitiesUsage"] <= a["c"]["amenitiesUsage"] and b["net"]["energy"] > a["net"]["energy"], (a["net"], b["net"]))
    # T5117: jobs of the civics, automated jobs and the bonuses that scale with something of the planet
    r = await pg.evaluate("""async()=>{
      const {updatePlanetState}=await import('./js/planet-state.js');const {computeTotals}=await import('./js/planet-sim-economy.js');const S=await import('./js/planet-sim-state.js');const P=await import('./js/planet-sim.js');
      const set=(config)=>{updatePlanetState({ethicIds:[],authorityId:null,originId:null,speciesType:'organic',civicIds:[],...config});return computeTotals()};
      const eff=(t,job)=>(t.modifiers.find(m=>m.category==='jobEfficiency'&&m.job===job&&m.source.kind==='civic')||{}).value||0;const out={};
      S.districtState.mining.count=2;let t=set({civicIds:['civicTankbound']});out.tank=[t.jobCapacities.production_overseer,t.conditions.automatedPops,t.breakdown.energy.automation];S.districtState.mining.count=0;
      S.manualJobs.experiment_engineer=200;t=set({civicIds:['civicTwistedExperimenters']});out.crime=[eff(t,'experiment_engineer'),t.conditions.crime.total];delete S.manualJobs.experiment_engineer;
      S.sim.civicInputs.habitability=60;t=set({civicIds:['civicPyrolatry']});out.fire=[eff(t,'bureaucrat'),t.conditions.civicInputs];P.refresh();out.row=!!document.querySelector('#planet-conditions [data-condition=habitability] input');S.sim.civicInputs.habitability=100;
      S.sim.empireCapital=true;S.sim.civicInputs.rulerLevel=3;t=set({civicIds:['civicImperialCult'],authorityId:'imperial',ethicIds:['authoritarian','fanaticSpiritualist']});out.cult=t.jobCapacities.priest||t.jobCapacities.bureaucrat;S.sim.empireCapital=false;S.sim.civicInputs.rulerLevel=1;
      S.districtState.urban.slots[0]='sanctuaryEnclave';t=set({civicIds:['civicMachineServitor'],authorityId:'machineIntelligence',ethicIds:['gestaltConsciousness'],speciesType:'machine'});out.trophies=[t.jobCapacities.bio_trophy,S.districtState.urban.count*500];S.districtState.urban.slots[0]=null;
      set({});P.refresh();return out}""")
    check("Tankbound (T5117): Production Overseers in the urban districts; Miners automated, with their energy upkeep", r["tank"][0] == 200 and r["tank"][1] >= 4 and r["tank"][2] < 0, r["tank"])
    check("Twisted Experimenters (T5117): +10 % Experiment Engineer efficiency per 10 % crime", r["crime"][1] > 0 and approx(r["crime"][0], r["crime"][1] / 100), r["crime"])
    check("Pyrolatry (T5117): +25 % Bureaucrat efficiency per 10 % habitability below 100, entered in Conditions", approx(r["fire"][0], 1) and r["fire"][1] == ["habitability"] and r["row"], (r["fire"], r["row"]))
    check("Imperial Cult (T5117): +100 Priests per ruler level on the empire capital", r["cult"] == 300, r["cult"])
    check("Rogue Servitor (T5117): the Sanctuary Enclave gives 500 Bio-Trophies per district", r["trophies"][0] == r["trophies"][1] > 0, r["trophies"])
    all_ok = await pg.evaluate("""async ()=>{const {CIVIC_EFFECTS}=await import('./js/civic-effects-data.js');const {updatePlanetState}=await import('./js/planet-state.js');
      const {computeTotals}=await import('./js/planet-sim-economy.js');const {renderModifiers,renderConditions}=await import('./js/planet-sim-conditions-ui.js');const bad=[];
      for(const gestalt of [false,true]) for(const key of Object.keys(CIVIC_EFFECTS)){updatePlanetState({ethicIds:gestalt?['gestaltConsciousness']:[],authorityId:gestalt?'hiveMind':null,civicIds:[key]});
        const r=computeTotals();renderModifiers(r);renderConditions(r);const text=document.querySelector('#planet-modifiers').innerText+document.querySelector('#planet-conditions').innerText;
        if(r.inconsistencies.length||/undefined|NaN/.test(text)||Object.values(r.resourceTotals).some(Number.isNaN))bad.push(key)}
      updatePlanetState({ethicIds:[],authorityId:null,civicIds:[]});return bad}""")
    check("every civic with effects: consistent totals, no raw text in the panels", all_ok == [], all_ok)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)

    # T5909: the civics that shared a card have their own key; a branch office counts either version of one civic.
    split = await pg.evaluate("""async()=>{const b=await import('./js/branch-office-data.js');const {PRINCIPLE_BINGO}=await import('./js/bingo-items.js');
      const clinic=b.BRANCH_OFFICE_BUILDINGS.find(x=>x.id==='corporateClinic');const food=b.BRANCH_OFFICE_BUILDINGS.find(x=>x.id==='fastFoodChain');
      const keys=PRINCIPLE_BINGO.map(x=>x.i18nKey);
      return [b.branchJobTrade(clinic,false,['civicPrivateHealthcareCorporate','civicCorporateToxicBathsIndividualMachine'])[0].total,
        b.branchJobTrade(clinic,false,['civicPrivateHealthcareCorporate'])[0].total,
        b.branchJobTrade(food,false,['civicCorporateMachineAnglers'])[0].total,
        ['civicMachineAnglers','civicCorporateMachineAnglers','civicToxicBathsIndividualMachine','civicCorporateToxicBathsIndividualMachine','civicGalacticSovereignMegacorp','civicGreatKhansVision'].every(k=>keys.includes(k)),
        b.BRANCH_OWNER_CIVICS.includes('civicCorporateToxicBathsIndividualMachine')]}""")
    check("split civics (T5909): Corporate Clinic +1 with Pharma State and Luxury Lubrication Pools, Fast Food Chain counts Maritime Robotics, bingo cards of the new keys",
          split == [3, 2, 0.2, True, True], split)
