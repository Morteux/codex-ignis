"""Planet simulator: the Absolute ethics of 4.6.0 in the Empire tab (T2537): outer ring of the wheel,
cost, effects, authorities, civics, living standards and older profiles. Leaves the page as it found it."""
from smoke.common import check, approx


async def run(t):
    pg, tab, ethic = t.pg, t.tab, t.ethic
    snapshot = await pg.evaluate("()=>JSON.stringify(Object.assign({},localStorage))")
    await pg.evaluate("()=>localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(500)
    await tab("empire")

    # Wheel: 25 ethics in a 7×7 grid; the 17 of ETHIC_WHEEL keep their places one cell inwards and each
    # Absolute ethic sits one step beyond its fanatic ethic.
    wheel = await pg.evaluate("""async()=>{const w=await import('./js/ethic-wheel.js');
      const cells=Object.fromEntries([...document.querySelectorAll('#empire-ethics-wheel button')].map(b=>[b.title,[+b.style.gridRow,+b.style.gridColumn,b.classList.contains('is-absolute')]]));
      const shifted=Object.entries(w.ETHIC_WHEEL).every(([id,[r,c]])=>w.ETHIC_WHEEL_WITH_ABSOLUTES[id][0]===r+1&&w.ETHIC_WHEEL_WITH_ABSOLUTES[id][1]===c+1);
      return {count:Object.keys(cells).length,cells,shifted}}""")
    cells = wheel["cells"]
    check("absolute ethics: the wheel has 25 ethics, the 17 others shifted one cell inwards", wheel["count"] == 25 and wheel["shifted"], wheel["count"])
    check("absolute ethics: Absolute Xenophobe on the outer ring beyond Fanatic Xenophobe (3 points)",
          cells.get("Absolute Xenophobe (3)") == [1, 7, True] and cells.get("Fanatic Xenophobe (2)") == [2, 6, False], cells)
    check("absolute ethics: Absolute Egalitarian in the middle of the right side", cells.get("Absolute Egalitarian (3)") == [4, 7, True], cells)

    # Cost 3: the whole budget
    await ethic("Spiritualist")
    blocked = await pg.evaluate("()=>document.querySelector(`#empire-ethics-wheel button[title='Absolute Militarist (3)']`).disabled")
    check("absolute ethics: an Absolute ethic needs the whole budget (blocked by an ethic of another axis)", blocked)
    await ethic("Spiritualist")
    await ethic("Absolute Authoritarian")
    state = await pg.evaluate("""()=>{const b=[...document.querySelectorAll('#empire-ethics-wheel button')];
      return {selected:b.filter(x=>x.classList.contains('is-selected')).map(x=>x.title),enabled:b.filter(x=>!x.disabled).map(x=>x.title),
              effects:document.querySelector('#empire-ethics-effects')?.innerText||''}}""")
    check("absolute ethics: Absolute Authoritarian takes the 3 points (only its own axis can still be switched, no gestalt)",
          state["selected"] == ["Absolute Authoritarian (3)"]
          and sorted(state["enabled"]) == sorted(f"{p}{e} ({c})" for e in ("Authoritarian", "Egalitarian") for p, c in (("", 1), ("Fanatic ", 2), ("Absolute ", 3))), state)
    check("absolute ethics: Absolute Authoritarian effects (+1.5 influence, +15% worker job efficiency)",
          "+1.5" in state["effects"] and "+15%" in state["effects"], state["effects"])

    # Authorities, civics (game conditions) and requirements of the fanatic / base ethic
    rules = await pg.evaluate("""async()=>{const m=await import('./js/empire-data.js');
      const auth=(e)=>m.AUTHORITIES.filter(a=>m.authorityAvailable(a,[e])).map(a=>a.id);
      return {authoritarian:auth('absoluteAuthoritarian'),egalitarian:auth('absoluteEgalitarian'),militarist:auth('absoluteMilitarist'),
        warmongers:m.civicAvailable('civicWarmongers',['absoluteMilitarist'],'dictatorial'),
        slaver:m.civicAvailable('civicSlaverGuilds',['absoluteAuthoritarian'],'imperial'),
        police:m.civicAvailable('civicPoliceState',['absoluteEgalitarian'],'democratic'),
        satisfies:m.ethicsSatisfy(['absoluteXenophile'],'fanaticXenophile')&&m.ethicsSatisfy(['absoluteXenophile'],'xenophile')&&!m.ethicsSatisfy(['fanaticXenophile'],'absoluteXenophile')}}""")
    check("absolute ethics: authorities (Absolute Authoritarian: Dictatorial / Imperial; Absolute Egalitarian: Democratic; Corporate excludes both)",
          rules["authoritarian"] == ["dictatorial", "imperial"] and rules["egalitarian"] == ["democratic"] and "corporate" in rules["militarist"], rules)
    check("absolute ethics: civics of the game conditions (Warmongers and Slaver Guilds allowed, Police State excluded)",
          rules["warmongers"] and rules["slaver"] and not rules["police"], rules)
    check("absolute ethics: an Absolute ethic meets the requirements of its fanatic and base ethics", rules["satisfies"], rules)

    # Living standards: Crushing (Absolute Authoritarian) and Native Supremacy (Absolute Xenophobe)
    card = lambda sid: pg.evaluate("(s)=>{const c=document.querySelector(`.living-standard-card[data-living-standard=${s}]`);return c&&{disabled:c.disabled,text:c.innerText}}", sid)
    crushing, native = await card("crushing"), await card("nativeSupremacy")
    check("absolute ethics: Crushing available with Absolute Authoritarian, Native Supremacy locked",
          crushing and not crushing["disabled"] and "Workers +25%" in crushing["text"] and native and native["disabled"], [crushing, native])
    await pg.click(".living-standard-card[data-living-standard=crushing]")
    mods = await pg.evaluate("async()=>{const m=await import('./js/planet-sim-economy.js');return m.computeTotals().modifiers}")
    worker = [x for x in mods if x.get("source", {}).get("id") == "crushing" and x.get("stratum") == "worker"]
    check("absolute ethics: Crushing adds +25% worker job efficiency", any(approx(x.get("value"), 0.25) for x in worker), worker)
    await ethic("Absolute Authoritarian")
    await ethic("Absolute Xenophobe")
    native = await card("nativeSupremacy")
    check("absolute ethics: Native Supremacy available with Absolute Xenophobe", native and not native["disabled"] and "+10%" in native["text"], native)
    selected = await pg.evaluate("()=>document.querySelector('.living-standard-card.is-selected')?.dataset.livingStandard")
    check("absolute ethics: losing Absolute Authoritarian drops Crushing for the default", selected == "decentConditions", selected)

    # Absolute Egalitarian: +1 unity per civilian on the planet (own breakdown line)
    await ethic("Absolute Xenophobe")
    await ethic("Absolute Egalitarian")
    await tab("planet")
    await pg.evaluate("""()=>{const i=document.querySelector('[data-condition=civilians] input');i.value='300';i.dispatchEvent(new Event('change'))}""")
    r = await pg.evaluate("async()=>{const m=await import('./js/planet-sim-economy.js');const t=m.computeTotals();return {civ:t.conditions.civilians,bd:t.breakdown.unity||{}}}")
    check("absolute ethics: Absolute Egalitarian gives +1 unity per civilian", r["civ"] > 0 and approx(r["bd"].get("ethicCivilianFlat", 0), r["civ"]), r)

    # Saved profiles: an Absolute ethic is saved and restored; older profiles still load
    await tab("empire")
    await pg.fill("#empire-profile-name", "Absolute empire")
    await pg.click("#empire-profile-save-new")
    saved = await pg.evaluate("()=>JSON.parse(localStorage.getItem('codex-ignis-empires'))")
    check("absolute ethics: the profile saves the Absolute ethic", saved and saved[0].get("ethicIds") == ["absoluteEgalitarian"], saved)
    await pg.reload(); await pg.wait_for_timeout(500)
    await tab("empire")
    restored = await pg.evaluate("()=>[...document.querySelectorAll('#empire-ethics-wheel button.is-selected')].map(b=>b.title)")
    check("absolute ethics: the saved Absolute ethic is restored on reload", restored == ["Absolute Egalitarian (3)"], restored)
    await pg.evaluate("()=>{const e=JSON.parse(localStorage.getItem('codex-ignis-empires'));e[0].ethicIds=['fanaticMilitarist','xenophile'];e[0].authorityId='oligarchic';localStorage.setItem('codex-ignis-empires',JSON.stringify(e))}")
    await pg.reload(); await pg.wait_for_timeout(500)
    await tab("empire")
    restored = await pg.evaluate("()=>[...document.querySelectorAll('#empire-ethics-wheel button.is-selected')].map(b=>b.title).sort()")
    check("absolute ethics: a profile without Absolute ethics still loads", restored == ["Fanatic Militarist (2)", "Xenophile (1)"], restored)

    await pg.evaluate("(s)=>{localStorage.clear();Object.entries(JSON.parse(s)).forEach(([k,v])=>localStorage.setItem(k,v))}", snapshot)
    await pg.reload(); await pg.wait_for_timeout(500)
