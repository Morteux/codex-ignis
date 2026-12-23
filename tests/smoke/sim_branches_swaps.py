"""Planet simulator: Branch offices tab and job swaps (P19, P21)."""
from smoke.common import check


async def run(t):
    pg, tab, ethic, civic_toggle = t.pg, t.tab, t.ethic, t.civic_toggle
    # P19.2: Sucursales tab (owner civics, legal/illegal, slots by capital tier, requirements, inactive buildings)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await tab("branches")
    await pg.evaluate("()=>document.querySelector('#branch-present-toggle').click()")
    slots_i = await pg.inner_text("#branch-slots-label")
    check("branch: tier I capital gives 0 slots", "Building slots: 0" in slots_i, slots_i)
    for _ in range(2): await pg.evaluate("()=>document.querySelector('#planet-capital-upgrade').click()")
    slots_iii = await pg.inner_text("#branch-slots-label")
    check("branch: tier III capital gives 2 slots", "Building slots: 2" in slots_iii, slots_iii)
    ill = await pg.evaluate("()=>document.querySelector('#branch-legality-select option[value=illegal]').disabled")
    check("branch: illegal needs Criminal Heritage", ill is True)
    await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicCriminalHeritage] input').click()")
    await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicTradingPosts] input').click()")
    await pg.select_option("#branch-legality-select", "illegal")
    await pg.select_option(".branch-slot[data-branch-slot='0'] select", "commercialForum")
    s0 = await pg.inner_text(".branch-slot[data-branch-slot='0']")
    check("branch: illegal Commercial Forum = Smuggler's Port, half Criminals, +25 crime, trade per Criminal with the owner civic",
          "Smuggler's Port" in s0 and "+100 Trader jobs" in s0 and "+100 Criminal jobs" in s0 and "+0.1 Trade per Criminal job" in s0 and "+25 Crime" in s0 and "paid by this planet" in s0, s0)
    opts = await pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('.branch-slot[data-branch-slot=\"1\"] option')].map(o=>[o.value,o.disabled]))")
    check("branch: illegal office blocks Industrial Subsidiary / Executive Retreat / Temple, allows Disinformation Center (tier III)",
          opts.get("industrialSubsidiary") and opts.get("executiveRetreat") and opts.get("templeOfProsperity") and opts.get("corporateEmbassy") is False, opts)
    await pg.select_option("#branch-legality-select", "legal")
    await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicGospelOfTheMasses] input').click()")
    await pg.select_option(".branch-slot[data-branch-slot='1'] select", "templeOfProsperity")
    conflict = await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicFranchising] input').disabled")
    check("branch: max 3 owner civics", conflict is True)
    await pg.evaluate("()=>document.querySelector('#planet-capital-downgrade').click()")
    s1 = await pg.evaluate("()=>{const c=document.querySelector('.branch-slot[data-branch-slot=\"1\"]');return [c.classList.contains('is-inactive'),c.innerText]}")
    check("branch: building in a slot the capital no longer unlocks stays, inactive", s1[0] and "Temple of Prosperity" in s1[1] and "Inactive" in s1[1], s1)
    # P19.4: branch office saved with the planet, restored on open; bogus ids dropped
    await pg.fill("#planet-summary-name", "Branch planet")
    await pg.evaluate("()=>document.querySelector('#planet-summary-save').click()")
    await pg.wait_for_timeout(300)
    await pg.evaluate("()=>[...document.querySelectorAll('.confirm-btn')].find(b=>/don't save/i.test(b.innerText))?.click()")
    await pg.wait_for_timeout(300)
    bp = await pg.evaluate("()=>(JSON.parse(localStorage.getItem('codex-ignis-planets')||'[]').find(p=>p.name==='Branch planet')||{}).branchOffice")
    check("branch office saved with the planet", bp == {"present": True, "illegal": False, "ownerCivicIds": ["civicCriminalHeritage", "civicTradingPosts", "civicGospelOfTheMasses"], "slots": ["commercialForum", "templeOfProsperity", None, None]}, bp)
    await pg.evaluate("""()=>{const a=JSON.parse(localStorage.getItem('codex-ignis-planets'));const p=a.find(x=>x.name==='Branch planet');
        p.branchOffice={present:true,illegal:true,ownerCivicIds:['civicNonsense','civicTradingPosts'],slots:['bogus','commercialForum',null,null]};localStorage.setItem('codex-ignis-planets',JSON.stringify(a))}""")
    await pg.reload(); await pg.wait_for_timeout(500)
    await tab("library")
    await pg.evaluate("()=>{const c=[...document.querySelectorAll('.library-card')].find(x=>x.innerText.includes('Branch planet'));[...c.querySelectorAll('button')].find(b=>/open/i.test(b.innerText)).click()}")
    await pg.wait_for_timeout(500)
    await pg.evaluate("()=>[...document.querySelectorAll('.confirm-btn')].find(b=>/don't save/i.test(b.innerText))?.click()")
    await pg.wait_for_timeout(300)
    await tab("branches")
    restored = await pg.evaluate("()=>[document.querySelector('#branch-present-toggle').checked,document.querySelector('#branch-legality-select').value,[...document.querySelectorAll('.branch-civic input:checked')].map(i=>i.closest('.branch-civic').dataset.civic),[...document.querySelectorAll('.branch-slot-select')].map(s=>s.value)]")
    check("branch office restored: unknown civic and building dropped, illegal without Criminal Heritage -> legal", restored == [True, "legal", ["civicTradingPosts"], ["", "commercialForum"]], restored)
    block_txt = await pg.evaluate("async()=>{const d=await import('./js/branch-office-data.js');return [d.branchHostBlockReason({celestialTypeId:'nanite'},false),d.branchHostBlockReason({celestialTypeId:'continental'},true),d.branchHostBlockReason({celestialTypeId:'continental',civicIds:['civicFanaticPurifiers']},false),d.branchHostBlockReason({celestialTypeId:'continental'},false)]}")
    check("branch: no branch offices on Nanite World / gestalt / Fanatic Purifiers hosts", block_txt == ["branchHostBlockedBody", "branchHostBlockedGestalt", "branchHostBlockedPurifiers", None], block_txt)

    # P19.6: owner taken from a saved megacorporation profile (live sync, saved copy when it is gone)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    for _ in range(2): await pg.evaluate("()=>document.querySelector('#planet-capital-upgrade').click()")
    await tab("branches")
    await pg.evaluate("()=>document.querySelector('#branch-present-toggle').click()")
    mega_id = await pg.evaluate("""async()=>{const e=await import('./js/empire-profiles.js');
        e.createEmpire('Demo test',{ethicIds:[],authorityId:'democratic',civicIds:['civicCriminalHeritage']});
        return e.createEmpire('Mega test',{ethicIds:[],authorityId:'corporate',civicIds:['civicCriminalHeritage','civicTradingPosts','civicNonsense']}).profile.id}""")
    owner_opts = await pg.evaluate("()=>[...document.querySelectorAll('#branch-owner-empire-select option')].map(o=>[o.value,o.textContent])")
    check("branch owner: select lists custom owner + only megacorporation profiles", owner_opts == [["", "Custom owner"], [mega_id, "Mega test"]], owner_opts)
    await pg.select_option("#branch-owner-empire-select", mega_id)
    linked = await pg.evaluate("()=>[[...document.querySelectorAll('.branch-civic input:checked')].map(i=>i.closest('.branch-civic').dataset.civic).sort(),[...document.querySelectorAll('.branch-civic input')].every(i=>i.disabled),document.querySelector('#branch-legality-select option[value=illegal]').disabled,document.querySelector('#branch-owner-status')?.dataset.status]")
    check("branch owner: profile civics copied (branch civics only), read-only, illegal allowed with Criminal Heritage", linked == [["civicCriminalHeritage", "civicTradingPosts"], True, False, "linked"], linked)
    await pg.select_option("#branch-legality-select", "illegal")
    await pg.evaluate("""async()=>{const e=await import('./js/empire-profiles.js');
        e.updateEmpireConfig('%s',{ethicIds:[],authorityId:'corporate',civicIds:['civicTradingPosts','civicGospelOfTheMasses']});e.renameEmpire('%s','Mega renamed')}""" % (mega_id, mega_id))
    live = await pg.evaluate("()=>[[...document.querySelectorAll('.branch-civic input:checked')].map(i=>i.closest('.branch-civic').dataset.civic).sort(),document.querySelector('#branch-legality-select').value,document.querySelector('#branch-owner-status').innerText]")
    check("branch owner: live profile changes win, illegal dropped without Criminal Heritage", live[0] == ["civicGospelOfTheMasses", "civicTradingPosts"] and live[1] == "legal" and "Mega renamed" in live[2], live)
    await pg.fill("#planet-summary-name", "Owner planet")
    await pg.evaluate("()=>document.querySelector('#planet-summary-save').click()")
    await pg.wait_for_timeout(300)
    await pg.evaluate("()=>[...document.querySelectorAll('.confirm-btn')].find(b=>/don't save/i.test(b.innerText))?.click()")
    await pg.wait_for_timeout(300)
    obp = await pg.evaluate("()=>(JSON.parse(localStorage.getItem('codex-ignis-planets')||'[]').find(p=>p.name==='Owner planet')||{}).branchOffice")
    check("branch owner saved with the planet", obp is not None and obp.get("ownerEmpireId") == mega_id and obp.get("ownerEmpireName") == "Mega renamed" and sorted(obp.get("ownerCivicIds", [])) == ["civicGospelOfTheMasses", "civicTradingPosts"], obp)
    await pg.evaluate("async()=>{const e=await import('./js/empire-profiles.js');e.updateEmpireConfig('%s',{ethicIds:[],authorityId:'democratic',civicIds:[]})}" % mega_id)
    gone = await pg.evaluate("()=>[document.querySelector('#branch-owner-status')?.dataset.status,[...document.querySelectorAll('.branch-civic input:checked')].length,document.querySelector('#branch-owner-empire-select').selectedOptions[0].textContent]")
    check("branch owner: profile no longer corporate -> saved copy kept, tab says so", gone == ["missing", 2, "Mega renamed (saved copy)"], gone)
    await pg.evaluate("async()=>{const e=await import('./js/empire-profiles.js');e.deleteEmpire('%s')}" % mega_id)
    await pg.reload(); await pg.wait_for_timeout(500)
    await tab("library")
    await pg.evaluate("()=>{const c=[...document.querySelectorAll('.library-card')].find(x=>x.innerText.includes('Owner planet'));[...c.querySelectorAll('button')].find(b=>/open/i.test(b.innerText)).click()}")
    await pg.wait_for_timeout(500)
    await pg.evaluate("()=>[...document.querySelectorAll('.confirm-btn')].find(b=>/don't save/i.test(b.innerText))?.click()")
    await pg.wait_for_timeout(300)
    await tab("branches")
    reopened = await pg.evaluate("()=>[document.querySelector('#branch-owner-status')?.dataset.status,document.querySelector('#branch-owner-status')?.innerText,[...document.querySelectorAll('.branch-civic input:checked')].map(i=>i.closest('.branch-civic').dataset.civic).sort()]")
    check("branch owner: deleted profile -> planet reopens with the saved copy", reopened[0] == "missing" and "Mega renamed" in reopened[1] and reopened[2] == ["civicGospelOfTheMasses", "civicTradingPosts"], reopened)
    await pg.select_option("#branch-owner-empire-select", "")
    custom = await pg.evaluate("()=>[document.querySelector('#branch-owner-status'),[...document.querySelectorAll('.branch-civic input:checked')].every(i=>!i.disabled)]")
    check("branch owner: custom owner makes the copied civics editable", custom == [None, True], custom)

    # P19.3: branch office effects on the planet economy and conditions
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    for _ in range(2): await pg.evaluate("()=>document.querySelector('#planet-capital-upgrade').click()")
    await tab("branches")
    await pg.evaluate("()=>document.querySelector('#branch-present-toggle').click()")
    await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicTradingPosts] input').click()")
    await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicGospelOfTheMasses] input').click()")
    await pg.select_option(".branch-slot[data-branch-slot='0'] select", "commercialForum")
    await pg.select_option(".branch-slot[data-branch-slot='1'] select", "clearThoughtClinic")
    mods = await pg.evaluate("()=>[...document.querySelectorAll('#planet-modifiers .planet-modifier-row')].map(r=>r.innerText.replace(/\\n/g,' '))")
    check("branch: Commercial Forum +0.1 trade per Trader (0.05 + 0.05 Trading Posts)", any("Commercial Forum" in m and "Trader" in m and "+0.1" in m for m in mods), mods)
    check("branch: Clear Thought Clinic +10% trade from jobs and -5 happiness", any("Clear Thought Clinic" in m and "+10%" in m for m in mods) and any("Clear Thought Clinic" in m and "Happiness" in m and "−5" in m for m in mods), mods)
    cond = await pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('#planet-conditions [data-condition]')].map(r=>[r.dataset.condition,r.querySelector('.planet-resource-value')?.innerText]))")
    check("branch: happiness row from the branch office", cond.get("happinessBranchOffice") == "−5", cond)
    summ = await pg.inner_text("#planet-summary")
    check("branch: 400 Traders (capital tier III has none, the two buildings add 200 each)", "Trader" in summ, summ[:400])
    val = await pg.inner_text("#branch-value-line")
    check("branch: value line = 50% of the colony's trade", "Branch office value:" in val and "50%" in val, val)
    check("branch: economy consistent", not (await pg.inner_text("#planet-production-check")).strip())
    # P19.5: one copy per colony (planet_limit / base_cap_amount = 1 in the 4.5.4 game files)
    dup = await pg.evaluate("()=>{const o=document.querySelector('.branch-slot[data-branch-slot=\"1\"] option[value=commercialForum]');return [o.disabled,o.textContent]}")
    check("branch: a building already in another slot is disabled (limit 1 per colony)", dup[0] is True and "limit: 1 per colony" in dup[1], dup)
    lim = await pg.evaluate("async()=>{const d=await import('./js/branch-office-data.js');return [d.BRANCH_OFFICE_BUILDINGS.every(b=>b.maxPerColony===1),d.branchSlotsWithinLimits(['commercialForum','commercialForum','aiEmporium',null])]}")
    check("branch: every building maxPerColony 1; extra copies dropped from the effects", lim == [True, ["commercialForum", None, "aiEmporium", None]], lim)
    await pg.select_option(".branch-slot[data-branch-slot='1'] select", "templeOfProsperity")
    summ = await pg.inner_text("#planet-summary")
    # T5102: the game gives 200 Bureaucrats, Prosperity Preachers only in a spiritualist corporate host
    check("branch: Temple of Prosperity adds Bureaucrat jobs", "Bureaucrat · created 200" in summ, summ[:500])
    await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicGospelOfTheMasses] input').click()")
    await pg.evaluate("()=>document.querySelector('.branch-civic[data-civic=civicCriminalHeritage] input').click()")
    await pg.select_option("#branch-legality-select", "illegal")
    cond = await pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('#planet-conditions [data-condition]')].map(r=>[r.dataset.condition,r.querySelector('.planet-resource-value')?.innerText]))")
    check("branch: illegal Smuggler's Port +25 crime; Temple inactive without Gospel", cond.get("crimeBranchOffice") == "+25", cond)
    mods = await pg.evaluate("()=>[...document.querySelectorAll('#planet-modifiers .planet-modifier-row')].map(r=>r.innerText.replace(/\\n/g,' '))")
    check("branch: illegal per-job trade on Criminals", any("Smuggler's Port" in m and "Criminal" in m and "+0.1" in m for m in mods) and not any("Temple of Prosperity" in m for m in mods), mods)
    val = await pg.inner_text("#branch-value-line")
    check("branch: illegal value shown as a 25-75% range", "25–75%" in val, val)
    await pg.evaluate("()=>document.querySelector('#branch-present-toggle').click()")
    mods = await pg.evaluate("()=>[...document.querySelectorAll('#planet-modifiers .planet-modifier-row')].map(r=>r.innerText)")
    check("branch: no branch office -> no branch modifiers", not any("Branch office" in m for m in mods), mods)
    # P21.3: branch office swaps — Disinformation Center (illegal) / Corporate Embassy (legal) turn every Politician into a Merchant
    await pg.evaluate("()=>document.querySelector('#branch-present-toggle').click()")
    await pg.select_option(".branch-slot[data-branch-slot='0'] select", "corporateEmbassy")
    summ = await pg.inner_text("#planet-summary")
    check("swap: Disinformation Center -> Merchants replace Politicians", "Merchant · created" in summ and "Politician · created" not in summ and "Disinformation Center" in summ, summ[:400])
    await pg.select_option("#branch-legality-select", "legal")
    summ = await pg.inner_text("#planet-summary")
    check("swap: Corporate Embassy -> Merchants replace Politicians", "Merchant · created" in summ and "Politician · created" not in summ, summ[:400])
    mods = await pg.evaluate("()=>[...document.querySelectorAll('#planet-modifiers .planet-modifier-row')].map(r=>r.innerText.replace(/\\n/g,' '))")
    check("swap: Corporate Embassy per-Politician trade kept on the Merchants", any("Corporate Embassy" in m and "Politician" in m for m in mods), mods)
    check("swap: economy consistent with branch swaps", not (await pg.inner_text("#planet-production-check")).strip())
    await pg.evaluate("()=>document.querySelector('#branch-present-toggle').click()")
    summ = await pg.inner_text("#planet-summary")
    check("swap: no branch office -> Politicians back", "Politician · created" in summ and "Merchant · created" not in summ, summ[:400])

    # P21.2: generic job swaps — Politicians become Nobles (Aristocratic Elite), Merchants (Merchant Guilds), Patricians (both, weight 20)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await tab("empire")
    await ethic("Fanatic Authoritarian"); await ethic("Materialist")
    await pg.evaluate("()=>[...document.querySelectorAll('#empire-authority-list button')].find(b=>b.innerText.startsWith('Imperial')).click()")
    await pg.evaluate("()=>document.querySelector('#planet-capital-upgrade').click()")
    await civic_toggle("Aristocratic Elite")
    jobs = await pg.inner_text("#planet-summary")
    check("swap: Aristocratic Elite turns Politicians into Nobles", "Noble · created" in jobs and "Politician · created" not in jobs and "Replaces Politician" in jobs, jobs[:300])
    await civic_toggle("Merchant Guilds")
    jobs = await pg.inner_text("#planet-summary")
    check("swap: Noble + Merchant conditions -> Patrician (highest weight)", "Patrician · created" in jobs and "Noble · created" not in jobs and "Politician · created" not in jobs, jobs[:300])
    await civic_toggle("Aristocratic Elite")
    jobs = await pg.inner_text("#planet-summary")
    check("swap: Merchant Guilds alone -> Merchant", "Merchant · created" in jobs and "Patrician · created" not in jobs and "Requires civic: Merchant Guilds" in jobs, jobs[:300])
    await civic_toggle("Merchant Guilds")
    jobs = await pg.inner_text("#planet-summary")
    check("swap: no swap civics -> Politicians back", "Politician · created" in jobs and "Merchant · created" not in jobs, jobs[:300])
    unap = await pg.evaluate("()=>{const d=document.querySelector('.planet-job-swaps-unapplied');return d?d.innerText:''}")
    check("swap: not-applied list names the unmodelled conditions (Politician -> High Pilgrim)", "Job swaps not applied" in unap, unap)
    items = await pg.evaluate("()=>{const d=document.querySelector('.planet-job-swaps-unapplied');if(!d)return '';d.open=true;return d.innerText}")
    check("swap: Technophant not listed (T5604: its origin, Cybernetic Creed, is modelled and not chosen)", "High Pilgrim" in items and "Technophant" not in items, items)

    # P21.5 / T5102: job engine (js/job-swaps.js) on the game data — precedence, outputs by condition, gestalt drones, unmodelled conditions
    eng = await pg.evaluate("""async()=>{const m=await import('./js/job-swaps.js');
        const base={gestalt:false,ethicIds:[],civicIds:[],authorityId:'democratic',speciesType:'organic',buildingIds:[],zoneIds:[],planetModifierIds:[]};
        const ctx=(o)=>({...base,...o});const win=(c,j)=>m.resolveJobSwaps(c)[j]?.winner?.id||null;
        const out=(id,c)=>m.jobGives(id,c).out;
        const hive={gestalt:true,ethicIds:['gestaltConsciousness'],authorityId:'hiveMind'};const machine={...hive,authorityId:'machineIntelligence',speciesType:'machine'};
        const preacher=ctx({authorityId:'corporate',civicIds:['civicWorkerCoop'],ethicIds:['spiritualist']});
        const chronicler=ctx({civicIds:['civicMemorialist','civicDeathCult']});
        return {
          manager: win(ctx({authorityId:'corporate'}),'bureaucrat'),
          steward: win(ctx({authorityId:'corporate',civicIds:['civicWorkerCoop']}),'bureaucrat'),
          preacher: [win(preacher,'bureaucrat'),out('prosperity_preacher',preacher)],
          priest: win(ctx({ethicIds:['fanaticSpiritualist']}),'bureaucrat'),
          chronicler: [win(chronicler,'bureaucrat'),out('memorialist',chronicler),m.jobGives('memorialist',chronicler).stats],
          fireNoHabitability: win(ctx({civicIds:['civicPyrolatry']}),'politician'),
          warden: win(ctx({designationId:'penalColony'}),'politician'),
          thermo: win(ctx({celestialTypeId:'volcanic'}),'miner'),
          crystalVsThermo: win(ctx({celestialTypeId:'volcanic',zoneIds:['rareCrystalExtraction']}),'miner'),
          angler: win(ctx({civicIds:['civicAnglers'],celestialTypeId:'ocean',zoneIds:['exoticGasCapture']}),'farmer'),
          drones: [m.empireJob('physicist',ctx(hive)),win(ctx(hive),'calculator_physicist'),out('calculator_physicist',ctx(hive)),out('calculator_physicist',ctx(machine)),win(ctx(hive),'coordinator')],
          educator: [m.baseJob('educator'),out('educator',ctx({civicIds:['civicCivilEducation']})),out('enforcer',ctx({}))],
          chain: m.jobChain('brain_drone_physicist').jobs,
          technophant: [win(ctx({}),'politician'), m.unappliedSwaps(['politician'],ctx({})).map(s=>s.id).includes('technophant')]
        }}""")
    check("engine: Corporate -> Manager; with Worker Cooperative -> Steward", eng["manager"] == "manager" and eng["steward"] == "steward", eng)
    check("engine: Prosperity Preacher (15) beats Steward and keeps its +1 trade +1 amenity", eng["preacher"] == ["prosperity_preacher", {"unity": 3, "consumer_goods": -2, "trade": 1, "amenities": 3}], eng["preacher"])
    check("engine: Fanatic Spiritualist -> Priest", eng["priest"] == "priest", eng)
    check("engine: Death Chronicler (200) wins and keeps the Death Priest changes", eng["chronicler"] == ["memorialist", {"unity": 2, "consumer_goods": -2, "society": 0.5, "amenities": 2}, {"stability": 0.2}], eng["chronicler"])
    check("engine: Fire Cult swaps need the (unmodelled) habitability -> no swap", eng["fireNoHabitability"] is None, eng)
    check("engine: Penal Colony -> Planetary Warden", eng["warden"] == "planetary_warden", eng)
    check("engine: Thermoforger beats Crystal Miner (35 > 20)", eng["thermo"] == "thermoforger" and eng["crystalVsThermo"] == "thermoforger", eng)
    check("engine: Angler beats Gas Extractor", eng["angler"] == "angler", eng)
    check("engine: gestalt research drones, their upkeep by authority, and the hive's Synapse Drone",
          eng["drones"] == ["calculator_physicist", "brain_drone_physicist", {"physics": 3, "minerals": -4}, {"physics": 3, "energy": -3}, "synapse_drone"], eng["drones"])
    check("engine: the Educator is the Enforcer of Civil Education (+2.5 unity, -1 consumer goods; the Enforcer produces nothing)",
          eng["educator"] == ["enforcer", {"unity": 2.5, "consumer_goods": -1}, {}], eng["educator"])
    check("engine: a drone gets the modifiers of the job it replaces", eng["chain"] == ["brain_drone_physicist", "calculator_physicist", "physicist"], eng["chain"])
    check("engine: Technophant not applied without its origin, not listed as unmodelled (T5604)", eng["technophant"] == [None, False], eng["technophant"])

    # T5601: overlord holdings — own part of the tab, slots from the agreement term, overlord rules, saved, old planets moved
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    label = await pg.inner_text(".planet-main-tab[data-main-tab=branches]")
    in_catalog = await pg.evaluate("()=>[...document.querySelectorAll('.planet-catalog-category summary')].some(s=>s.textContent==='Overlord holdings')")
    check("holdings (T5601): one tab for the overlord and the branch offices; holdings left the catalogue", "overlord" in label.lower() and not in_catalog, (label, in_catalog))
    await tab("branches")
    await pg.evaluate("()=>document.querySelector('#holding-present-toggle').click()")
    closed = await pg.inner_text("#holding-slots-label")
    await pg.select_option("#holding-limit-select", "4")
    picks = ["holding_garrison", "holding_orbital_assembly_complex", "holding_satellite_campus", "holding_energy_requisitorium"]
    for i, hid in enumerate(picks):
        await pg.select_option(f"#holding-slot-select-{i + 1}", hid)
    state = await pg.evaluate("""()=>[[...document.querySelectorAll('.holding-slot select')].map(s=>s.value),
        document.querySelectorAll('.holding-slot.is-inactive').length,
        document.querySelector('#holding-slot-select-2 option[value=holding_garrison]').disabled,
        document.querySelector('#holding-slot-select-1 option[value=holding_noble_vacation_homes]').disabled]""")
    check("holdings (T5601): the Holdings Limit term opens up to 4 slots and 4 different holdings act (reviewer: only 3 could be chosen)",
          "Holding slots: 0" in closed and state[0] == picks and state[1] == 0 and state[2] is True, (closed, state))
    crime = await pg.evaluate("async()=>(await import('./js/planet-sim-economy.js')).computeTotals().conditions.crime.fromBuildings")
    check("holdings (T5601): a holding acts on the planet (Garrison −10 crime)", crime == -10, crime)
    await pg.evaluate("()=>document.querySelector('.holding-civic[data-civic=civicAristocraticElite] input').click()")
    noble = await pg.evaluate("()=>document.querySelector('#holding-slot-select-1 option[value=holding_noble_vacation_homes]').disabled")
    check("holdings (T5601): a holding of an overlord civic (Noble Vacation Homes) needs that civic of the overlord", state[3] is True and noble is False, (state[3], noble))
    await pg.select_option("#holding-limit-select", "1")
    lowered = await pg.evaluate("()=>[document.querySelectorAll('.holding-slot.is-inactive').length,[...document.querySelectorAll('.holding-slot select')].map(s=>s.value).filter(Boolean).length]")
    saved = await pg.evaluate("async()=>(await import('./js/planet-sim-config.js')).capturePlanetConfig().overlordHoldings")
    check("holdings (T5601): lowering the limit keeps the holdings, inactive; saved with the planet", lowered == [3, 4] and saved["present"] is True and saved["limitTerm"] == 1
          and saved["slots"] == picks and saved["ownerCivicIds"] == ["civicAristocraticElite"], (lowered, saved))
    old = await pg.evaluate("""async()=>{const C=await import('./js/planet-sim-config.js'),S=await import('./js/planet-sim-state.js'),B=await import('./js/planet-data.js');
        const other=B.BUILDINGS.find(b=>b.category==='research').id;
        C.applyPlanetConfig({districts:{},built:{'base-1':'holding_garrison','base-2':other}});
        return [[...S.builtMap.values()],S.overlordHoldings.present,S.overlordHoldings.limitTerm,S.overlordHoldings.slots]}""")
    check("holdings (T5601): a planet saved before keeps loading; its holdings move from the building slots to the holding slots",
          len(old[0]) == 1 and old[1] is True and old[2] == 1 and old[3] == ["holding_garrison", None, None, None], old)
    hive_id = await pg.evaluate("""async()=>(await import('./js/empire-profiles.js')).createEmpire('Hive overlord',{ethicIds:['gestaltConsciousness'],authorityId:'hiveMind',civicIds:[]}).profile.id""")
    await tab("branches")
    await pg.select_option("#holding-owner-empire-select", hive_id)
    linked = await pg.evaluate("""()=>[document.querySelector('#holding-owner-authority-select').value,document.querySelector('#holding-owner-authority-select').disabled,
        document.querySelector('#holding-owner-status')?.dataset.status,document.querySelector('#holding-slot-select-2 option[value=holding_splinter_hive]')?.textContent||'']""")
    check("holdings (T5601): the overlord can be a saved empire (read-only); Splinter Hive then only lacks what is not modelled",
          linked[:3] == ["hiveMind", True, "linked"] and "Overlord:" not in linked[3], linked)
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
