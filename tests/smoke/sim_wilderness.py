"""Planet simulator: Wilderness origin (P10.6, T1011): origin card, Mutualistic Intelligence, districts, specializations, capitals,
buildings, symbiont swaps, designation effects, Pliable Biomass and Biomass."""
from smoke.common import check


async def run(t):
    pg, tab, ethic, body = t.pg, t.tab, t.ethic, t.body
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await tab("empire")
    card = "#empire-origin-list [data-origin-id=wilderness]"
    locked = await pg.evaluate(f"()=>{{const c=document.querySelector('{card}');return [c.disabled,c.innerText]}}")
    check("Wilderness origin: locked without the Hive Mind authority", locked[0] is True and "Requires the authority: Hive Mind" in locked[1], locked)
    await ethic("Gestalt Consciousness")
    await pg.evaluate("()=>document.querySelector('#empire-authority-list [data-authority-id=hiveMind]').click()")
    # civic_hive_catalytic_processing is named Organic Reprocessing in the game files
    await pg.evaluate("()=>[...document.querySelectorAll('#empire-civics-list button')].find(b=>b.innerText.trim()==='Organic Reprocessing').click()")
    blocked = await pg.evaluate(f"()=>{{const c=document.querySelector('{card}');return [c.disabled,c.innerText]}}")
    check("Wilderness origin: blocked by Organic Reprocessing", blocked[0] is True and "Blocked by: Organic Reprocessing" in blocked[1], blocked)
    await pg.evaluate("()=>[...document.querySelectorAll('#empire-civics-list button')].find(b=>b.innerText.trim()==='Organic Reprocessing').click()")
    await pg.evaluate(f"()=>document.querySelector('{card}').click()")
    auth = await pg.evaluate("()=>document.querySelector('#empire-authority-list [data-authority-id=hiveMind]').innerText")
    check("Hive Mind + Wilderness shows the Mutualistic Intelligence and its effects", "Mutualistic Intelligence" in auth and "+200% Empire size from districts" in auth, auth)
    civics = await pg.evaluate("()=>[...document.querySelectorAll('#empire-civics-list button')].map(b=>b.innerText.trim())")
    check("Wilderness: excluded civics are not offered", "Organic Reprocessing" not in civics and any(c.startswith("Devouring Swarm") for c in civics), civics[:5])

    await tab("planet")
    await pg.click("#planet-tab-districts")
    names = await pg.evaluate("()=>[...document.querySelectorAll('.planet-district-card-header span')].map(e=>e.innerText)")
    check("Wilderness district cards", names[0].startswith("Communal Biome") and names[1:] == ["Photosynthesis Field", "Hollow Mountain", "Orchard Forest"], names)
    cost = await pg.evaluate("()=>document.querySelectorAll('.planet-district-card-header')[2].title")
    check("Hollow Mountain cost with Biomass", cost == "Cost: 300 Minerals, 50 Biomass", cost)
    opts = await pg.evaluate("()=>[...document.querySelectorAll('.planet-district-card')[1].querySelectorAll('option')].map(o=>o.value)")
    check("Photosynthesis Field: Solar Mycolungs, no Energy Generation", "solarMycolungs" in opts and "energyGeneration" not in opts, opts)
    urban = await pg.evaluate("async()=>(await import('./js/planet-sim-rules.js')).primaryDistrictDef().specializationOptions.map(o=>o.id)")
    check("Communal Biome specializations", urban == ["heartgrove", "moltgut", "thinkstem", "singingCliffs", "harmonicCore", "threadway", "commandBulb"], urban)
    await pg.evaluate("()=>document.querySelector('#planet-capital-downgrade').click()")  # a hive starts with the Hive Core (tier II)
    cap = await pg.evaluate("()=>document.querySelector('#planet-capital-name').innerText")
    check("Wilderness capital tier I: Planetary Tendrils", "Planetary Tendrils" in cap, cap)
    await pg.evaluate("()=>document.querySelector('#planet-capital-upgrade').click()")
    cap = await pg.evaluate("()=>[document.querySelector('#planet-capital-name').innerText,document.querySelector('#planet-capital-name').title]")
    check("Wilderness capital tier II: Planetary Root Bundle, food and Biomass cost", "Planetary Root Bundle" in cap[0] and "400 Food, 100 Biomass" in cap[1], cap)
    await pg.evaluate("""()=>{const c=document.querySelectorAll('.planet-district-card')[1];[...c.querySelectorAll('.planet-count-btn')].find(b=>b.textContent==='+').click()}""")
    await pg.evaluate("""()=>{const c=document.querySelectorAll('.planet-district-card')[1];const s=c.querySelector('select');s.value='solarMycolungs';s.dispatchEvent(new Event('change'))}""")
    jobs = await pg.inner_text("body")
    check("Photosynthesis Field + Solar Mycolungs: Tech-Drones become Photosymbionts", "Photosymbiont" in jobs and "Replaces Tech-Drone" in jobs, "")
    housing = await pg.evaluate("()=>document.querySelector('#planet-stat-housing').closest('.planet-header-stat').title")
    check("housing: Communal Biome +100, Photosynthesis Field +100", "Communal Biome ×2 +2" in housing and "Photosynthesis Field ×1 +1" in housing, housing)
    req = await pg.evaluate("""async()=>{const r=await import('./js/building-requirements.js');const d=await import('./js/planet-data.js');
        const b=(id)=>d.BUILDINGS.find(x=>x.id===id);const w={ethicIds:['gestaltConsciousness'],authorityId:'hiveMind',originId:'wilderness',civicIds:[]};
        return [r.buildingRequirementsMet(b('alloy_foundries'),w),r.buildingRequirementsMet(b('alloy_foundries'),{...w,originId:null}),r.buildingRequirementsMet(b('synaptic_nodes'),w)]}""")
    check("Wilderness: buildings the game forbids (Alloy Foundries, Synaptic Nodes) are unavailable", req == [False, True, False], req)
    des = dict(await pg.evaluate("()=>[...document.querySelectorAll('#planet-designation-select option')].map(o=>[o.value,o.disabled])"))
    check("Wilderness designations available, not-Wilderness ones locked", des.get("photosynthesisWorld") is False and des.get("nestWorld") is True, des)

    # T1011: Wilderness buildings, the other symbiont swaps, designation effects, Pliable Biomass and Biomass.
    await pg.click("#planet-tab-buildings")
    catalog = await pg.evaluate("()=>[...document.querySelectorAll('.planet-catalog-item .planet-catalog-name')].map(e=>e.innerText)")
    check("Wilderness buildings in the catalog", any(n.startswith("Research Growth") for n in catalog) and any(n.startswith("Commensal Clearing") for n in catalog)
          and not any(n.startswith("Research Labs") for n in catalog), catalog[:12])
    built = await pg.evaluate("()=>{const b=[...document.querySelectorAll('.planet-catalog-item')].find(x=>x.querySelector('.planet-catalog-name').innerText.startsWith('Research Growth'));if(!b||b.disabled)return false;b.click();return true}")
    check("build Research Growth", built)
    text = await pg.inner_text("body")
    check("Research Growth: Physicists become Physics Evosymbionts", "Physics Evosymbiont" in text and "Engineering Evosymbiont" in text, "")
    n0 = await t.net()
    phys = lambda n: next((v for k, v in n.items() if k.startswith("Physics Research")), 0)
    await pg.evaluate("()=>{const s=document.querySelector('#planet-designation-select');s.value='cogitationWorld';s.dispatchEvent(new Event('change'))}")
    n1 = await t.net()
    check("Cogitation World: +10 % research job efficiency", phys(n1) > phys(n0) > 0, (phys(n0), phys(n1)))
    swaps = await pg.evaluate("""async()=>{const s=await import('./js/job-swaps.js');s.registerSwapJobs();
        const w={ethicIds:['gestaltConsciousness'],authorityId:'hiveMind',originId:'wilderness',civicIds:[],gestalt:true};
        const m=s.swapMap(s.resolveJobSwaps(w));const h=s.swapMap(s.resolveJobSwaps({...w,originId:null}));
        return [m.coordinator,m.logistic_drone,m.warrior_drone,m.fabricator,m.spawning_drone,m.chemist_drone,h.coordinator||null]}""")
    check("symbiont swaps: Choirsymbiont, Spindlesymbiont, Tamersymbiont, Forgesymbiont, Broodsymbiont, Motesymbiont (a Synapse Drone without the origin)",
          swaps == ["choirsymbiont", "spindlesymbiont", "tamersymbiont", "forgesymbiont", "broodsymbiont", "motesymbiote", "synapse_drone"], swaps)
    civ = await pg.evaluate("""async()=>{const d=await import('./js/planet-data.js');return [d.civilianOutputKind(true,'wilderness'),d.civilianOutputKind(true,null),Object.keys((await import('./js/job-swaps.js')).jobGives(d.CIVILIAN_OUTPUTS.wilderness.job,{}).out).length]}""")
    check("Pliable Biomass replaces the Maintenance Drone and produces nothing", civ == ["wilderness", "gestalt", 0], civ)
    biomass = await pg.evaluate("()=>document.body.textContent.includes('Biomass to the empire stock')")
    check("conditions info: Biomass stock from the pops", biomass)

    await tab("empire")
    await pg.evaluate(f"()=>document.querySelector('{card}').click()")
    await tab("planet")
    await pg.click("#planet-tab-districts")
    names = await pg.evaluate("()=>[...document.querySelectorAll('.planet-district-card-header span')].map(e=>e.innerText)")
    cap = await pg.evaluate("()=>document.querySelector('#planet-capital-name').innerText")
    notice = await pg.evaluate("()=>document.querySelector('#planet-sim-notice')?.innerText||''")
    check("origin removed: regular districts and Hive capital back, Solar Mycolungs reset", names[1] == "Generator District" and "Hive Core" in cap and "Solar Mycolungs" in notice, (names, cap, notice))
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)

    # T5604: every origin of the 4.6.0 game files, with its ethics / authority / civics requirements and its has_origin rules.
    await tab("empire")
    cards = await pg.evaluate("()=>document.querySelectorAll('#empire-origin-list [data-origin-id]').length")
    # T5609: 57 with a name key + 7 without one (4 machine versions, Separatists, Liberated, Planetary Purgers).
    check("origins: every origin with an official name is offered, and the unnamed ones that are playable or act on a planet", cards == 64, cards)
    creed = "#empire-origin-list [data-origin-id=cyberneticCreed]"
    locked = await pg.evaluate(f"()=>{{const c=document.querySelector('{creed}');return [c.disabled,c.innerText]}}")
    check("Cybernetic Creed: locked without a Spiritualist ethic", locked[0] is True and "Requires one of: " in locked[1] and "Spiritualist" in locked[1], locked)
    rules = await pg.evaluate("""async()=>{const r=await import('./js/building-requirements.js');const d=await import('./js/planet-data.js');
        const e=await import('./js/empire-data.js');const s=await import('./js/job-swaps.js');s.registerSwapJobs();
        const b=(id)=>d.BUILDINGS.find(x=>x.id===id);const c={ethicIds:['spiritualist','militarist','xenophobe'],authorityId:'imperial',civicIds:[],capitalTierNumber:3};
        const creed=e.ORIGINS.find(o=>o.id==='cyberneticCreed');
        return [e.originAvailable(creed,c.ethicIds,'imperial',[]),e.originAvailable(creed,c.ethicIds,'imperial',['civicNaturalDesign']),e.civicExcludedByOrigin('civicNaturalDesign','cyberneticCreed'),
          r.buildingRequirementsMet(b('building_grand_cathedral_of_toil'),{...c,originId:'cyberneticCreed'}),r.buildingRequirementsMet(b('building_grand_cathedral_of_toil'),{...c,originId:null}),
          r.buildingRequirementsMet(b('building_storm_resistant_production'),{...c,originId:'stormChasers'}),r.buildingRequirementsMet(b('building_storm_resistant_production'),{...c,originId:null}),
          s.swapMap(s.resolveJobSwaps({...c,originId:'cyberneticCreed'})).politician||null,s.swapMap(s.resolveJobSwaps({...c,originId:null})).politician||null]}""")
    check("Cybernetic Creed: Spiritualist ok, Natural Design excluded both ways", rules[:3] == [True, False, True], rules[:3])
    check("has_origin rules: Cathedral of Toil needs Cybernetic Creed, Storm Chasers forbid Storm-Resistant Production", rules[3:7] == [True, False, False, True], rules[3:7])
    check("has_origin swaps: Technophants replace Politicians only with Cybernetic Creed", rules[7] == "technophant" and rules[8] != "technophant", rules[7:])
    # T5604: the origin's own planet modifier (Subterranean: +10 % building and district upkeep), named after the origin.
    sub = await pg.evaluate("""async()=>{const {updatePlanetState}=await import('./js/planet-state.js');const {computeTotals}=await import('./js/planet-sim-economy.js');
        const {modifierSourceName}=await import('./js/planet-sim-conditions-ui.js');
        const run=(originId)=>{updatePlanetState({ethicIds:[],authorityId:null,civicIds:[],speciesType:'organic',originId});return computeTotals().modifiers.filter(m=>m.source.kind==='origin')};
        const a=run(null),b=run('subterranean');updatePlanetState({originId:null});
        return [a.length,b.map(m=>[m.category,m.value]),b[0]?modifierSourceName(b[0].source):'']}""")
    check("Subterranean: +10 % building and district upkeep from its origin", sub[0] == 0 and sub[1] == [["upkeepMult", 0.1], ["upkeepMult", 0.1]] and sub[2] == "Subterranean", sub)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)

    # T5609: unnamed origins get the official game name; a nomadic origin needs a nomadic empire, a settled one forbids it.
    await tab("empire")
    void = await pg.evaluate("()=>document.querySelector('#empire-origin-list [data-origin-id=voidMachines] strong')?.innerText||''")
    check("unnamed origins: Voidforged offered with its official name", void == "Voidforged", void)
    card = lambda oid: f"()=>{{const c=document.querySelector('#empire-origin-list [data-origin-id={oid}]');return [c.disabled,c.innerText]}}"
    settled = [await pg.evaluate(card("defaultNomads")), await pg.evaluate(card("subterranean"))]
    check("nomadic: Voidfarers locked in a settled empire, Subterranean free", settled[0][0] is True and "Requires a nomadic empire" in settled[0][1] and settled[1][0] is False, settled)
    await pg.click("#empire-nomadic")
    nomadic = [await pg.evaluate(card("defaultNomads")), await pg.evaluate(card("subterranean"))]
    check("nomadic: Voidfarers free in a nomadic empire, Subterranean locked", nomadic[0][0] is False and nomadic[1][0] is True and "Requires a non-nomadic empire" in nomadic[1][1], nomadic)
    await pg.evaluate("()=>document.querySelector('#empire-origin-list [data-origin-id=defaultNomads]').click()")
    await pg.click("#empire-nomadic")
    dropped = await pg.evaluate("async()=>{const {getPlanetState}=await import('./js/planet-state.js');const s=getPlanetState();return [s.nomadic,s.originId]}")
    check("nomadic: unticking it drops the nomadic origin", dropped == [False, None], dropped)
    sub = await pg.evaluate("()=>document.querySelector('#empire-origin-list [data-origin-id=subterranean]').innerText")
    check("Subterranean card lists its district and housing modifiers", "+2 max districts on non-artificial planets" in sub and "+2 housing per mining district and zone" in sub, sub)

    # T5609: district, housing, job and upkeep modifiers of the origins.
    mech = await pg.evaluate("""async()=>{const {updatePlanetState}=await import('./js/planet-state.js');const {computeTotals}=await import('./js/planet-sim-economy.js');
        const r=await import('./js/planet-sim-rules.js');const {districtState}=await import('./js/planet-sim-state.js');
        const set=(o)=>updatePlanetState({ethicIds:[],authorityId:null,civicIds:[],speciesType:'organic',...o});
        const minesHousing=()=>(computeTotals().housingSources.find(s=>s.kind==='district'&&s.district==='mining')||{}).amount||0;
        set({celestialTypeId:'continental',originId:null});districtState.mining.count=2;const h0=minesHousing();
        set({originId:'subterranean'});const h1=minesHousing();const natural=r.fixedPlanetSize();
        districtState.mining.count=0;
        set({celestialTypeId:'habitat',originId:null});const s0=r.fixedPlanetSize();districtState.generator.count=1;const j0=computeTotals().jobCapacities.technician||0;
        set({originId:'voidDwellers'});const s1=r.fixedPlanetSize();const j1=computeTotals().jobCapacities.technician||0;
        set({originId:'subterranean'});const s2=r.fixedPlanetSize();districtState.generator.count=0;
        set({celestialTypeId:'continental',originId:'nomadicPurger'});const m=computeTotals().modifiers.filter(x=>x.source.kind==='origin').map(x=>[x.category,x.stat||x.job||x.resource,x.value]);
        set({celestialTypeId:'continental',originId:null});
        return [h0,h1,natural,s0,s1,s2,j0,j1,m]}""")
    check("Subterranean: +2 housing per Mining District (2 districts: +4)", round(mech[1] - mech[0], 6) == 4, mech[:2])
    check("max districts: an editable planet keeps the user's size; habitat 6, 8 with Void Dwellers, Subterranean nothing there", mech[2] is None and mech[3:6] == [6, 8, 6], mech[2:6])
    check("Void Dwellers: habitat district jobs x1.5 (Reactor District 100 -> 150 Technicians)", mech[6] > 0 and round(mech[7] / mech[6], 6) == 1.5, mech[6:8])
    check("Planetary Purgers: -90 % job, building and pop upkeep", ["jobUpkeep", "all", -0.9] in mech[8] and ["upkeepMult", "buildingUpkeep", -0.9] in mech[8], mech[8])
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)

    # T5611: origin deposits placed on the planet, with their origin requirement and their effects (4.6.0 common/deposits).
    dep = await pg.evaluate("""async()=>{const {updatePlanetState}=await import('./js/planet-state.js');const {computeTotals}=await import('./js/planet-sim-economy.js');
        const r=await import('./js/planet-sim-rules.js');const {selectedBlockers}=await import('./js/planet-sim-state.js');
        const req=await import('./js/building-requirements.js');const d=await import('./js/planet-data.js');
        const set=(originId,ids)=>{updatePlanetState({ethicIds:[],authorityId:null,civicIds:[],speciesType:'organic',celestialTypeId:'continental',originId});selectedBlockers.clear();ids.forEach(i=>selectedBlockers.add(i))};
        const tree=()=>{const t=computeTotals();return [(t.housingSources.find(s=>s.kind==='blocker'&&s.id==='treeOfLife')||{}).amount||0,
          t.modifiers.filter(m=>m.source.kind==='blocker'&&m.resource==='food').map(m=>m.value),r.requiredDepositFeatures().modifierCaps.agriculture||0]};
        set(null,['treeOfLife']);const noOrigin=tree();set('treeOfLife',['treeOfLife']);const withOrigin=tree();
        set('lithoid',['massiveCrater']);const crater=r.requiredDepositFeatures().modifierCaps;
        set('shroudForged',['shroudTouchedRegion']);const zro=computeTotals().modifiers.filter(m=>m.source.kind==='blocker').map(m=>[m.resource,m.value]);
        const obs=d.BUILDINGS.find(x=>x.id==='building_shroud_observatory_1');const ctx={ethicIds:[],authorityId:null,civicIds:[],originId:'shroudForged'};
        const rules=[req.buildingRequirementsMet(obs,{...ctx,blockerIds:['shroudTouchedRegion']}),req.buildingRequirementsMet(obs,{...ctx,blockerIds:[]}),req.unmodelledRequirements(obs).length];
        set(null,[]);
        return [noOrigin,withOrigin,crater.mining||0,crater.agriculture||0,zro,rules]}""")
    check("Tree of Life: no effect without its origin", dep[0] == [0, [], 0], dep[0])
    check("Tree of Life: housing, -4 food upkeep and +4 max agriculture districts with its origin", dep[1][0] > 0 and dep[1][1] == [-4] and dep[1][2] == 4, dep[1])
    check("Massive Crater (Calamitous Birth): +6 mining, -6 agriculture max districts", dep[2:4] == [6, -6], dep[2:4])
    check("Shroud-Touched Region (Shroud-Forged): +2 Zro", dep[4] == [["zro", 2]], dep[4])
    check("Shroud observatory needs the Shroud-Touched Region placed on the planet (has_deposit, no longer unmodelled)", dep[5] == [True, False, 0], dep[5])
    await tab("body")
    ui = await pg.evaluate("""()=>{const el=document.querySelector('#celestial-blockers');const h=[...el.querySelectorAll('h4')].map(e=>e.innerText);
        const tree=el.querySelector('[data-blocker=treeOfLife]');return [h,tree?tree.innerText:'']}""")
    # T5612: the nomadic empire box changes is_nomadic rules, nomadic building prices and the extra zone jobs.
    nom = await pg.evaluate("""async()=>{const {updatePlanetState}=await import('./js/planet-state.js');const {computeTotals}=await import('./js/planet-sim-economy.js');
        const {districtState}=await import('./js/planet-sim-state.js');const req=await import('./js/building-requirements.js');const d=await import('./js/planet-data.js');
        const {formatBuildingCost}=await import('./js/planet-sim-text.js');const b=(id)=>d.BUILDINGS.find(x=>x.id===id);
        const ctx={ethicIds:['militarist'],authorityId:'imperial',civicIds:['civicGalvanicSymbiosis'],originId:null};
        const rules=[req.buildingRequirementsMet(b('building_offworld_expedition_hub'),{...ctx,nomadic:true}),req.buildingRequirementsMet(b('building_offworld_expedition_hub'),{...ctx,nomadic:false}),
          req.buildingRequirementsMet(b('building_planetary_shield_generator'),{...ctx,nomadic:true,capitalTierNumber:2}),req.buildingRequirementsMet(b('building_planetary_shield_generator'),{...ctx,nomadic:false,capitalTierNumber:2})];
        const set=(nomadic)=>updatePlanetState({ethicIds:['militarist','xenophile'],authorityId:'imperial',civicIds:[],speciesType:'organic',celestialTypeId:'continental',originId:null,nomadic});
        set(false);const settledCost=formatBuildingCost(b('building_resource_silo'));
        districtState.urban.count=1;districtState.urban.slots=['heavyIndustry',null];const m0=computeTotals().jobCapacities.metallurgist||0;
        set(true);const nomadicCost=formatBuildingCost(b('building_resource_silo'));const m1=computeTotals().jobCapacities.metallurgist||0;
        districtState.urban.count=0;districtState.urban.slots=[null,null];set(false);
        return [rules,settledCost,nomadicCost,m0,m1]}""")
    check("is_nomadic rules: Offworld Expedition Hub only nomadic, Planetary Shield Generator only settled", nom[0] == [True, False, False, True], nom[0])
    check("nomadic prices: a nomadic empire pays the nomadic amount, the settled one goes in brackets", "Volatile Motes" in nom[2].split("(")[0] and "settled" in nom[2] and "nomadic" in nom[1], nom[1:3])
    check("nomadic zone jobs: Heavy Industry +100 Metallurgists per copy for a nomadic empire", nom[3] > 0 and round(nom[4] - nom[3], 6) == round(nom[3], 6), nom[3:])
    # T5613: a nomadic empire gets the arkship designations instead of the settled ones with is_nomadic = no.
    arks = await pg.evaluate("""async()=>{const {updatePlanetState}=await import('./js/planet-state.js');const {computeTotals}=await import('./js/planet-sim-economy.js');
        const sel=document.querySelector('#planet-designation-select');const opts=()=>[...sel.options].map(o=>o.value).filter(Boolean);
        const set=(nomadic,celestialTypeId)=>updatePlanetState({ethicIds:['militarist','xenophile'],authorityId:'imperial',civicIds:[],speciesType:'organic',celestialTypeId,originId:null,nomadic});
        set(false,'continental');const settled=opts();sel.value='miningWorld';sel.dispatchEvent(new Event('change'));
        set(true,'continental');const nomadic=opts();const kept=sel.value;const locked=[...sel.options].filter(o=>['nomadHive','nomadNexus','nomadCity'].includes(o.value)).map(o=>o.disabled);
        sel.value='nomadResearch';sel.dispatchEvent(new Event('change'));
        const eff=computeTotals().modifiers.filter(m=>m.source.kind==='designation'&&m.category==='jobEfficiency').map(m=>[m.job,m.value]);
        set(true,'habitat');const habitat=opts();
        set(false,'continental');const back=[sel.value,opts().includes('nomadResearch')];sel.value='';sel.dispatchEvent(new Event('change'));
        return {settled,nomadic,kept,locked,eff,habitat,back}}""")
    check("nomadic designations: settled empire gets Mining World, no arkships", "miningWorld" in arks["settled"] and not any(i.startswith("nomad") for i in arks["settled"]), arks["settled"])
    check("nomadic designations: Mining/Agri/Forge/Tech World and the Unification Center leave, the arkships come",
          not set(arks["nomadic"]) & {"miningWorld", "agriWorld", "forgeWorld", "techWorld", "urbanWorld", "unificationCenter", "fortressWorld"}
          and {"nomadCity", "nomadFarming", "nomadGenerator", "nomadFoundry", "nomadFactory", "nomadIndustrial", "nomadResearch", "nomadFortress", "nomadBureau"} <= set(arks["nomadic"])
          and "penalColony" in arks["nomadic"], arks["nomadic"])
    check("Hive / Nexus Arkship locked for an imperial empire, Urban Arkship free", arks["locked"] == [False, True, True], arks["locked"])
    check("nomadic designations: ticking the box drops the chosen Mining World", arks["kept"] == "", arks["kept"])
    check("Research Arkship: +15 % researcher job efficiency", sorted(arks["eff"]) == [["biologist", 0.15], ["engineer", 0.15], ["experiment_engineer", 0.15], ["physicist", 0.15]], arks["eff"])
    check("arkship designations also on a habitat, next to the station ones", "nomadResearch" in arks["habitat"] and "researchStation" in arks["habitat"], arks["habitat"])
    check("unticking the box drops the arkship designation and hides them", arks["back"] == ["", False], arks["back"])
    check("Cuerpo celeste: origin deposits under their own heading, with the official name and the origin requirement", [h.lower() for h in ui[0]] == ["origin deposits"] and ui[1].startswith("Tree of Life (") and "Requires origin: Tree of Life" in ui[1], ui)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
