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
    all_ok = await pg.evaluate("""async ()=>{const {CIVIC_EFFECTS}=await import('./js/civic-effects-data.js');const {updatePlanetState}=await import('./js/planet-state.js');
      const {computeTotals}=await import('./js/planet-sim-economy.js');const {renderModifiers,renderConditions}=await import('./js/planet-sim-conditions-ui.js');const bad=[];
      for(const gestalt of [false,true]) for(const key of Object.keys(CIVIC_EFFECTS)){updatePlanetState({ethicIds:gestalt?['gestaltConsciousness']:[],authorityId:gestalt?'hiveMind':null,civicIds:[key]});
        const r=computeTotals();renderModifiers(r);renderConditions(r);const text=document.querySelector('#planet-modifiers').innerText+document.querySelector('#planet-conditions').innerText;
        if(r.inconsistencies.length||/undefined|NaN/.test(text)||Object.values(r.resourceTotals).some(Number.isNaN))bad.push(key)}
      updatePlanetState({ethicIds:[],authorityId:null,civicIds:[]});return bad}""")
    check("every civic with effects: consistent totals, no raw text in the panels", all_ok == [], all_ok)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
