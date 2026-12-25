"""Architect: import a saved game, phase 1, the empire (T5615). Fixtures: tests/fixtures/save-import/ (build_fixture.py)."""
import os
from smoke.common import ROOT, check

FIXTURES = os.path.join(ROOT, "tests", "fixtures", "save-import")
STATE = "async()=>{const s=(await import('./js/planet-state.js')).getPlanetState();return {ethicIds:s.ethicIds,authorityId:s.authorityId,originId:s.originId,civicIds:s.civicIds,speciesType:s.speciesType,policyIds:s.policyIds,edictIds:s.edictIds,livingStandardId:s.livingStandardId,traditionIds:s.traditionIds,empireId:s.empireId}}"


async def run(t):
    pg, tab = t.pg, t.tab
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await tab("empire")
    check("save import panel shows the current game version", "4.6.2" in await pg.inner_text("#save-import-note"))

    # Shared file reading: zip, top-level and child blocks, parser.
    r = await pg.evaluate("""async()=>{
      const F=await import('./js/save-file.js');
      const text='version="X v1.2.3"\\nplayer=\\n{\\n\\t{\\n\\t\\tname="A {b}"\\n\\t\\tcountry=7\\n\\t}\\n}\\ncountry=\\n{\\n\\t3=\\n\\t{\\n\\t\\tx=1\\n\\t}\\n\\t7=\\n\\t{\\n\\t\\tlist=\\n\\t\\t{\\n\\t\\t\\t"a" "b"\\n\\t\\t}\\n\\t\\tk="v"\\n\\t\\tk="w"\\n\\t}\\n}\\n';
      const country=F.topLevelBlock(text,'country');const seven=F.parseBlock(text,F.childBlock(text,country,7));
      const players=F.parseBlock(text,F.topLevelBlock(text,'player'));
      let notZip=null;try{await F.readSaveArchive(new Uint8Array([1,2,3,4]))}catch(e){notZip=e.code}
      return {list:F.values(F.node(seven,'list')),k:F.get(seven,'k'),all:F.getAll(seven,'k'),missing:F.childBlock(text,country,9),
        player:F.get(players[0][1],'name'),notZip}}""")
    check("parser reads lists, repeated keys and quoted braces", r["list"] == ["a", "b"] and r["k"] == "v" and r["all"] == ["v", "w"] and r["player"] == "A {b}", r)
    check("a missing child block is null", r["missing"] is None, r["missing"])
    check("a file that is not a zip is rejected", r["notZip"] == "notZip", r["notZip"])

    # Import the 4.6.2 fixture: the Empire tab is filled as a draft with the save's name.
    await pg.set_input_files("#save-import-file", os.path.join(FIXTURES, "empire-4.6.2.sav"))
    await pg.wait_for_function("()=>document.querySelector('#save-import-message').textContent.includes('Deviluke')", timeout=10000)
    s = await pg.evaluate(STATE)
    check("ethics from the save", sorted(s["ethicIds"]) == ["materialist", "militarist", "xenophile"], s["ethicIds"])
    check("authority from the save", s["authorityId"] == "imperial", s["authorityId"])
    check("origin from the save", s["originId"] == "lifeSeeded", s["originId"])
    check("civics from the save", sorted(s["civicIds"]) == ["civicPhilosopherKing", "civicPleasureSeekers"], s["civicIds"])
    check("species type from the founder species traits", s["speciesType"] == "organic", s["speciesType"])
    check("policies from the save", s["policyIds"].get("stance") == "expansionist" and s["policyIds"].get("economic") == "mixedEconomy", s["policyIds"])
    check("living standard of the primary species", s["livingStandardId"] == "decadentLifestyle", s["livingStandardId"])
    check("a completed tradition tree is marked, a partial one is not", s["traditionIds"] == ["discovery"], s["traditionIds"])
    check("an edict that needs the imported tree is kept", s["edictIds"] == ["researchSubsidies"], s["edictIds"])
    check("the import is an unsaved draft", s["empireId"] is None, s["empireId"])
    check("the profile name is the save's empire name", await pg.input_value("#empire-profile-name") == "Imperio de Deviluke")
    report = await pg.inner_text("#save-import-report")
    check("report: technologies are not imported", "31 researched" in report, report[:300])
    check("report: tradition tree not completed", "Expansion" in report, report[:600])
    check("report: edict not in Architect", "fleet_supremacy" in report, report[:600])
    check("report: ascension perks not modelled", "ap_technological_ascendancy" in report, report[:600])

    # T5616: pick a colony of the imported empire and load it.
    check("planet picker shown after the empire import", await pg.evaluate("()=>!document.querySelector('#save-import-planet-block').hidden"))
    options = await pg.evaluate("()=>[...document.querySelectorAll('#save-import-planet option')].map(o=>o.textContent)")
    check("the player's colony is listed with its body and capital mark", options == ["Deviluke — Gaia World (capital)"], options)
    await pg.click("#save-import-planet-load")
    await pg.wait_for_function("()=>document.querySelector('#save-import-planet-message').textContent.includes('Deviluke')", timeout=10000)
    p = await pg.evaluate("""async()=>{const S=await import('./js/planet-sim-state.js');const st=(await import('./js/planet-state.js')).getPlanetState();
      return {body:st.celestialTypeId,name:st.planetName,planetId:st.planetId,size:S.sim.planetSize,designation:S.sim.selectedDesignationId,capital:S.sim.empireCapital,
        districts:JSON.parse(JSON.stringify(S.districtState)),built:Object.fromEntries(S.builtMap),civilians:S.sim.civiliansRaw,
        jobs:{...S.jobAssignments},tier:S.sim.lastCapitalSet[S.sim.capitalTierIndex]?.id}}""")
    check("celestial body from the planet class", p["body"] == "gaia", p["body"])
    check("planet name and size from the save, as a draft", p["name"] == "Deviluke" and p["size"] == 30 and p["planetId"] is None, p)
    check("districts: levels of the city and resource districts", [p["districts"][c]["count"] for c in ("urban", "generator", "mining", "agriculture")] == [3, 2, 2, 3], p["districts"])
    check("zones: the city specializations", p["districts"]["urban"]["slots"] == ["archives", "mixedIndustry"], p["districts"]["urban"])
    check("buildings: government zone by position, specialization zones in their slots", p["built"] == {
        "base-1": "stronghold", "base-2": "holo_theatres", "base-3": "commercial_zones", "urban-spec-0-1": "research_labs",
        "urban-spec-1-1": "civilian_industries", "urban-spec-1-2": "civilian_industries"}, p["built"])
    check("capital building tier and empire capital", p["tier"] == "planetary_administration" and p["capital"] is True, p)
    check("civilians from the save", p["civilians"] == 1320, p["civilians"])
    check("staffing from the save, within Architect's capacity", 0 < p["jobs"].get("artisan", 0) <= 550 and p["jobs"].get("farmer", 0) <= 600, p["jobs"])
    check("capital designation is not in Architect: none chosen", p["designation"] == "", p["designation"])
    preport = await pg.inner_text("#save-import-planet-report")
    check("planet report: capital designation not in Architect", "col_capital" in preport, preport)
    check("planet report: deposits and blockers are not imported", "Deposits, blockers" in preport, preport)

    # Placement rules of js/save-planet.js on a made-up planet (resource zone, unknown district, building and job).
    r = await pg.evaluate("""async()=>{const {planetConfigFromSave}=await import('./js/save-planet.js');
      const b=(game,id,position)=>({game,id,position});
      const out=planetConfigFromSave({celestialTypeId:'gaia',planetClass:'pc_gaia',size:12,capital:false,designation:{game:'col_mining',id:'miningWorld'},
        districts:[{game:'district_city',i18nKey:'districtUrban',level:2,zones:[{slot:'slot_city_government',game:'zone_default',id:null,buildings:[b('building_capital','planetary_administration',0),b('building_nope',null,1)]}]},
          {game:'district_mining',i18nKey:'districtMining',level:4,zones:[{slot:'slot_minerals',game:'zone_minerals',id:'mineralExtraction',buildings:[b('building_mineral_purification_plant','mineral_purification_plants',0)]}]},
          {game:'district_odd',i18nKey:null,level:1,zones:[{slot:'slot_odd',game:'zone_odd',id:null,buildings:[]}]}],
        jobs:[{game:'miner',id:'miner',amount:300},{game:'odd_job',id:'odd_job',amount:100}]});
      return out}""")
    c = r["config"]
    check("resource district level and specialization", c["districts"]["mining"] == {"count": 4, "optionId": "mineralExtraction"}, c["districts"]["mining"])
    check("building of a resource specialization in its slot", c["built"].get("mining-spec-1") == "mineral_purification_plants", c["built"])
    check("designation of the save kept when Architect has it", c["designationId"] == "miningWorld", c["designationId"])
    notes = {n["field"]: n["keys"] for n in r["notes"]}
    check("unknown district, building and job are listed, not guessed", notes.get("districts") == ["district_odd"] and notes.get("buildings") == ["building_nope"] and notes.get("jobs") == ["odd_job"], notes)

    # The draft can be saved as a new empire like any other.
    await pg.click("#empire-profile-save-new")
    saved = await pg.evaluate("()=>JSON.parse(localStorage.getItem('codex-ignis-empires')||'[]')")
    check("imported empire saved as a profile", len(saved) == 1 and saved[0]["name"] == "Imperio de Deviluke" and saved[0]["traditionIds"] == ["discovery"], saved)

    # Saves of a game version without a reader are refused and change nothing.
    await pg.set_input_files("#save-import-file", os.path.join(FIXTURES, "empire-4.4.6.sav"))
    await pg.wait_for_function("()=>document.querySelector('#save-import-message').textContent.includes('4.4.6')", timeout=10000)
    msg = await pg.inner_text("#save-import-message")
    check("other game version refused with both versions named", "4.4.6" in msg and "4.6.2" in msg, msg)
    check("refused save leaves the report empty", await pg.inner_text("#save-import-report") == "")
    s2 = await pg.evaluate(STATE)
    check("refused save changes nothing", s2["empireId"] == saved[0]["id"] and s2["traditionIds"] == ["discovery"], s2)
    check("refused save hides the planet picker", await pg.evaluate("()=>document.querySelector('#save-import-planet-block').hidden"))
    check("no page errors while importing", not t.errors, t.errors[-3:])

    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
