"""Architect: completed tradition trees and researched technologies (T5614)."""
from smoke.common import check


async def run(t):
    pg, tab, ethic = t.pg, t.tab, t.ethic
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)

    # Rules of js/tradition-rules.js: limit of 7, one ascension path, game potentials, trees that exclude each other.
    r = await pg.evaluate("""async()=>{
      const R=await import('./js/tradition-rules.js');const B=await import('./js/building-requirements.js');
      const tree=(id)=>R.getTraditionTree(id);const block=(id,ctx,chosen)=>R.traditionTreeBlock(tree(id),ctx,chosen);
      const one={ethicIds:['militarist','xenophile','egalitarian'],authorityId:'democratic',civicIds:[],speciesType:'organic',originId:null};
      const machine={ethicIds:['gestaltConsciousness'],authorityId:'machineIntelligence',civicIds:[],speciesType:'machine',originId:null};
      const eight=['discovery','expansion','prosperity','supremacy','domination','harmony','politics','statecraft'];
      return {
        max:R.MAX_TRADITION_TREES, count:R.TRADITION_TREES.length, ids:R.TRADITION_TREES.map(x=>x.id),
        limit:block('statecraft',one,eight)?.reason,
        resolved:R.resolveTraditions(eight,one),
        ascension:block('cybernetics',one,['synthetics','cybernetics'])?.reason,
        harmonyGestalt:block('harmony',machine,['harmony'])?.reason,
        logisticsGestalt:block('logistics',machine,['logistics']),
        logisticsOne:block('logistics',one,['logistics'])?.reason,
        modularityNanotech:block('modularity',machine,['nanotech','modularity'])?.reason,
        modularityAlone:block('modularity',machine,['modularity']),
        gestaltDrop:R.resolveTraditions(['harmony','discovery'],machine),
        unknown:R.resolveTraditions(['nope','discovery','discovery'],one).traditionIds,
        ruleOff:B.buildingRequirementsMet({requires:[{type:'tradition',ids:['discovery']}]},{...one,traditionIds:[]}),
        ruleOn:B.buildingRequirementsMet({requires:[{type:'tradition',ids:['discovery']}]},{...one,traditionIds:['discovery']}),
      }}""")
    check("7 tradition trees at most (@max_tradition_trees)", r["max"] == 7, r["max"])
    check("tradition trees from the 4.6.2 files, without the dummy one", r["count"] >= 25 and "dummy" not in r["ids"] and "discovery" in r["ids"], r["ids"])
    check("an 8th tree is over the limit", r["limit"] == "limit", r["limit"])
    check("resolving 8 trees keeps 7 and drops the last", len(r["resolved"]["traditionIds"]) == 7 and r["resolved"]["removed"] == ["statecraft"], r["resolved"])
    check("only one ascension path", r["ascension"] == "ascension", r["ascension"])
    check("Harmony needs a non-gestalt empire", r["harmonyGestalt"] == "requirements", r["harmonyGestalt"])
    check("Logistics is for gestalt empires", r["logisticsGestalt"] is None and r["logisticsOne"] == "requirements", r)
    check("Modularity and Nanotech exclude each other", r["modularityNanotech"] in ("requirements", "ascension") and r["modularityAlone"] is None, r)
    check("a tree the empire cannot have is dropped", r["gestaltDrop"]["traditionIds"] == ["discovery"] and r["gestaltDrop"]["removed"] == ["harmony"], r["gestaltDrop"])
    check("unknown and repeated trees are ignored", r["unknown"] == ["discovery"], r["unknown"])
    check("a tradition rule is met only with its tree marked", not r["ruleOff"] and r["ruleOn"], r)

    # Generated data: tradition conditions are rules; event and repeatable technologies are not researched.
    r = await pg.evaluate("""async()=>{
      const {GAME_JOBS}=await import('./js/game-job-data.js');const {GAME_BUILDINGS}=await import('./js/game-building-data.js');
      const text=JSON.stringify(GAME_JOBS)+JSON.stringify(GAME_BUILDINGS);
      return {tradition:(text.match(/"type":"tradition"/g)||[]).length, namedTradition:text.includes('gn:traditions/'),
        eventTech:text.includes('gn:technologies/tech_secrets_league'),
        physicist:JSON.stringify(GAME_JOBS.physicist.gives)}}""")
    check("generated data has tradition rules", r["tradition"] > 20, r["tradition"])
    check("no tradition is left as an unmodelled requirement", not r["namedTradition"])
    check("an event technology is shown as not modelled", r["eventTech"])
    check("Physicists: +2 amenities with Discovery (game files)", '{"when":{"type":"tradition","ids":["discovery"]},"out":{"amenities":2}}' in r["physicist"], r["physicist"])

    # Empire tab: boxes, counter, saved with the profile, locked trees, edicts that need a tree.
    await tab("empire")
    await ethic("Militarist"); await ethic("Xenophile"); await ethic("Egalitarian")
    box = lambda tid: f".empire-tradition-card[data-tradition={tid}] input"
    check("traditions panel lists the trees", await pg.evaluate("()=>document.querySelectorAll('.empire-tradition-card').length") >= 25)
    check("counter starts at 0 / 7", await pg.inner_text("#empire-traditions-label") == "Completed trees: 0 / 7")
    check("Logistics locked for a non-gestalt empire", await pg.evaluate(f"()=>document.querySelector('{box('logistics')}').disabled"))
    await tab("edicts")
    check("Research Subsidies locked without Discovery", await pg.evaluate("()=>document.querySelector('.edict-card[data-edict-id=researchSubsidies]').disabled"))
    await tab("empire")
    await pg.check(box("discovery"))
    check("counter counts the marked tree", await pg.inner_text("#empire-traditions-label") == "Completed trees: 1 / 7")
    await tab("edicts")
    check("Research Subsidies available with Discovery", not await pg.evaluate("()=>document.querySelector('.edict-card[data-edict-id=researchSubsidies]').disabled"))
    await tab("empire")
    await pg.check(box("synthetics"))
    check("a second ascension tree is locked", await pg.evaluate(f"()=>document.querySelector('{box('cybernetics')}').disabled"))
    await pg.fill("#empire-profile-name", "Tradition empire")
    await pg.click("#empire-profile-save-new")
    saved = await pg.evaluate("()=>JSON.parse(localStorage.getItem('codex-ignis-empires'))")
    check("saved empire has traditionIds", saved[0].get("traditionIds") == ["discovery", "synthetics"], saved[0].get("traditionIds"))
    await pg.reload(); await pg.wait_for_timeout(500)
    await tab("empire")
    check("marked trees restored on reload", await pg.is_checked(box("discovery")) and await pg.is_checked(box("synthetics")))
    state = await pg.evaluate("async()=>(await import('./js/planet-state.js')).getPlanetState().traditionIds")
    check("marked trees published to the planet", state == ["discovery", "synthetics"], state)
    await ethic("Militarist"); await ethic("Xenophile"); await ethic("Egalitarian")  # unselect them: gestalt takes every point
    await ethic("Gestalt Consciousness")
    notice = await pg.inner_text("#planet-sim-notice")
    checked = await pg.is_checked(box("synthetics"))
    check("gestalt unmarks Synthetics with a notice", not checked and "Synthetics" in notice, (checked, notice))
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
