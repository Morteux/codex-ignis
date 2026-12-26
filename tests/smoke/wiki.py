"""Wiki QA: navigation, hashes, search, easter eggs, block types, languages, images (P22.1)."""
import os, subprocess, sys
from smoke.common import check, ROOT, HTML_LANG


async def run(t):
    ctx = t.ctx
    # P22.1: wiki QA — navigation, hashes, search, easter eggs, block types, languages, images
    wiki = await ctx.new_page()
    wiki_errors, wiki_missing = [], []
    wiki.on("pageerror", lambda e: wiki_errors.append(str(e)))
    wiki.on("requestfailed", lambda r: r.url.startswith("file:") and wiki_missing.append(r.url))
    await wiki.goto("file://" + ROOT + "/index.html")
    await wiki.wait_for_timeout(400)
    await wiki.click(".lang-btn[data-lang=en]")
    title_js = "()=>document.querySelector('#reader-title')?.textContent||''"
    buttons_js = "()=>[...document.querySelectorAll('#index-empty .entry-button')].map(b=>b.textContent)"
    kb = await wiki.evaluate("async()=>(await import('./js/content.js')).knowledgeBase.map(e=>({slug:e.slug,hidden:!!e.hidden}))")
    listed = await wiki.evaluate(buttons_js)
    count = await wiki.evaluate("()=>document.querySelector('#entry-count').textContent")
    visible_n = len([e for e in kb if not e["hidden"]])
    check("wiki: index lists the home page and every non-hidden entry, and the count matches", len(listed) == visible_n + 1 and count == str(visible_n).zfill(2), (len(listed), count, visible_n))
    await wiki.click("#index-empty .entry-button >> nth=2")
    await wiki.wait_for_timeout(100)
    first = (await wiki.evaluate("()=>[location.hash,document.querySelector('#reader-title').textContent]"))
    check("wiki: clicking an entry opens it and sets #/slug", first[0] == "#/" + await wiki.evaluate("()=>encodeURIComponent('diseño-flotas-mecnicas')") and "Mechanical Fleet Design" in first[1], first)
    await wiki.click("#index-empty .entry-button >> nth=3")
    await wiki.wait_for_timeout(100)
    await wiki.go_back()
    await wiki.wait_for_timeout(150)
    check("wiki: browser back returns to the previous entry", "Mechanical Fleet Design" in await wiki.evaluate(title_js), await wiki.evaluate(title_js))
    await wiki.evaluate("()=>{location.hash='#archivo'}")
    await wiki.wait_for_timeout(100)
    check("wiki: the skip link anchor (#archivo) keeps the open entry", "Mechanical Fleet Design" in await wiki.evaluate(title_js), await wiki.evaluate(title_js))
    await wiki.evaluate("()=>{location.hash='#/no-such-entry'}")
    await wiki.wait_for_timeout(100)
    check("wiki: an unknown #/slug shows the empty reader", await wiki.evaluate("()=>!!document.querySelector('#reader-body .empty-state')"))
    # T4901: the home page is the first entry of the index
    current_js = "()=>[...document.querySelectorAll('#index-empty [aria-current=page]')].map(b=>b.textContent)"
    await wiki.click("#index-empty .entry-button >> nth=2")
    await wiki.wait_for_timeout(100)
    marked = await wiki.evaluate(current_js)
    check("wiki home (T4901): the open entry has the current mark", len(marked) == 1 and "Mechanical Fleet Design" in marked[0], marked)
    await wiki.focus("#index-empty .entry-button >> nth=0")
    await wiki.keyboard.press("Enter")
    await wiki.wait_for_timeout(100)
    home = await wiki.evaluate("()=>[location.hash,!!document.querySelector('#reader-body .empty-state')]")
    marked = await wiki.evaluate(current_js)
    check("wiki home (T4901): first entry; the keyboard opens it, sets #/ and marks it as current", listed[0] == "✦ Home" and home == ["#/", True] and marked == ["✦ Home"], (listed[0], home, marked))
    for lang, title in (("es", "Inicio"), ("jp", "ホーム"), ("en", "Home")):
        await wiki.click(".lang-btn[data-lang=" + lang + "]")
        names = []
        for q in ("", title.lower(), "zzzz"):
            await wiki.fill("#knowledge-search", q)
            names.append((await wiki.evaluate(buttons_js))[:1])
        await wiki.fill("#knowledge-search", "")
        check("wiki home (T4901, " + lang + "): translated, and searched by its title only", names == [["✦ " + title], ["✦ " + title], []], names)
    # T4902: summary of every section of the site, after the Discord line
    summaries = []
    for lang in ("es", "jp", "en"):
        await wiki.click(".lang-btn[data-lang=" + lang + "]")
        summaries.append(await wiki.evaluate("()=>{const l=[...document.querySelectorAll('#reader-body .empty-state a')];return l.slice(l.findIndex(a=>a.href.includes('discord'))+1).map(a=>[a.getAttribute('href'),a.parentElement.nextSibling.textContent.trim()])}"))
    # the ship designer is only a placeholder (T5011): its summary comes with T5010
    nav = await wiki.evaluate("()=>[...document.querySelectorAll('.primary-nav a')].map(a=>a.getAttribute('href')).filter(h=>h!=='shipyard.html')")
    check("wiki home (T4902): a summary with its link for the wiki and every page of the header",all([h for h, _ in s] == ["#archivo"] + nav and all(len(x) > 40 for _, x in s) for s in summaries), (nav, summaries))
    check("wiki home (T4902): the summaries are translated", all(len(set(x for _, x in row)) == 3 for row in zip(*summaries)), summaries)
    await wiki.goto("file://" + ROOT + "/index.html#/MUGANI")
    await wiki.wait_for_timeout(300)
    check("wiki: a hidden entry opens from its URL", "MUGANI?" in await wiki.evaluate(title_js), await wiki.evaluate(title_js))

    async def search(q):
        await wiki.fill("#knowledge-search", q)
        await wiki.wait_for_timeout(80)
        return await wiki.evaluate(buttons_js)
    eggs = ("Wishlist", "Lista de deseos", "MUGANI", "Singularity", "特異点")
    short = [b for q in ("a", "s", "3", "mu") for b in await search(q) if any(x in b for x in eggs)]
    check("wiki: one/two-letter searches reveal no easter egg", not short, short)
    found = [await search("mugan"), await search("wishlist"), await search("clase 30")]
    check("wiki: easter eggs found by (partial) trigger", any("MUGANI" in b for b in found[0]) and any("Lista de deseos" in b for b in found[1]) and any("Singularity" in b for b in found[2]), found)
    await wiki.click(".lang-btn[data-lang=jp]")
    jp_egg = await search("特異点")
    await wiki.click(".lang-btn[data-lang=en]")
    check("wiki: a trigger of a translation (JP 特異点) reveals its entry", any("特異点" in b for b in jp_egg), jp_egg)
    await search("")
    await wiki.goto("file://" + ROOT + "/index.html#/" + "enlaces-utiles")
    await wiki.wait_for_timeout(300)
    bad_markup_js = "()=>[...document.querySelectorAll('#reader-body [href],#reader-body [style]')].filter(e=>/[<>]|mark|hl-/.test((e.getAttribute('href')||'')+(e.getAttribute('style')||''))).map(e=>e.outerHTML.slice(0,120))"
    for lang in ("es", "en", "jp"):
        await wiki.click(".lang-btn[data-lang=" + lang + "]")
        for q in ("https", "stellaris", "color", "amp"):
            await search(q)
            bad = await wiki.evaluate(bad_markup_js)
            hrefs = await wiki.evaluate("()=>[...document.querySelectorAll('#reader-body a')].map(a=>a.getAttribute('href')).filter(h=>!/^https:\\/\\/[^\\s<>\\[\\]]+$/.test(h)&&!/^tech-tree\\.html(#tech_\\w+)?$/.test(h)&&h!=='architect.html')")
            check("wiki links (" + lang + ", search " + q + "): hrefs are clean URLs (or the tech tree page, T3402, or the simulator, T2607), no markup inside attributes", not bad and not hrefs, (bad, hrefs))
    await wiki.click(".lang-btn[data-lang=es]")
    await wiki.goto("file://" + ROOT + "/index.html#/" + "diseño-flotas-biologicas")
    await wiki.wait_for_timeout(300)
    await search("dano")
    marks = await wiki.evaluate("()=>[...document.querySelectorAll('#reader-body mark.hl-marker')].map(m=>m.textContent.toLowerCase())")
    check("wiki: search marker ignores accents (dano marks daño)", "daño" in marks, marks[:5])
    await search("")
    # every entry in every language: block types rendered, no raw markdown, no "undefined"
    seen, raw = set(), []
    for lang in ("es", "en", "jp"):
        await wiki.click(".lang-btn[data-lang=" + lang + "]")
        check("wiki: <html lang> follows the language (" + lang + ")", await wiki.evaluate("()=>document.documentElement.lang") == HTML_LANG[lang])
        for e in kb:
            await wiki.evaluate("(s)=>{location.hash='#/'+encodeURIComponent(s)}", e["slug"])
            await wiki.wait_for_timeout(40)
            r = await wiki.evaluate("""()=>{const b=document.querySelector('#reader-body');const sel={heading:'h3.entry-heading,h4,h5',list:'ul.entry-list',links:'ul.entry-links',image:'figure.entry-image',columns:'.entry-columns',note:'.entry-note',quote:'blockquote.entry-quote',divider:'hr',paragraph:'.entry-content > p'};
                return {types:Object.entries(sel).filter(([k,s])=>b.querySelector(s)).map(([k])=>k),title:document.querySelector('#reader-title').textContent,text:b.innerText}}""")
            seen.update(r["types"])
            if "undefined" in r["text"] or "**" in r["text"] or "](" in r["text"] or not r["title"].strip():
                raw.append(lang + "/" + e["slug"])
    check("wiki: every block type of content.js renders", seen >= {"heading", "list", "links", "image", "columns", "note", "quote", "divider", "paragraph"}, seen)
    check("wiki: no raw markdown, 'undefined' or empty titles in any entry/language", not raw, raw)
    local_imgs = await wiki.evaluate("""async()=>{const kb=(await import('./js/content.js')).knowledgeBase;const s=new Set();
        const walk=(bl)=>(bl||[]).forEach(x=>{if(x.src)s.add(x.src);if(x.portrait)s.add(x.portrait);if(x.columns)x.columns.forEach(walk)});
        kb.forEach(e=>{walk(e.blocks);Object.values(e.i18n||{}).forEach(t=>walk(t.blocks))});
        const missing=[];for(const src of s){if(/^https?:/.test(src))continue;try{const r=await fetch(src);if(!r.ok)missing.push(src)}catch(err){missing.push(src)}}return {n:s.size,missing}}""")
    known_missing = {"img/naves/Base estelar artillada.png", "img/naves/Base estelar portahangares.png"}  # T2210: screenshots pending
    check("wiki: every local image of content.js exists (except the pending T2210 ones)", local_imgs["n"] > 100 and set(local_imgs["missing"]) <= known_missing, local_imgs)
    await wiki.click(".lang-btn[data-lang=en]")
    await wiki.evaluate("()=>{location.hash='#/'+encodeURIComponent('diseño-naves-mecnicas')}")
    await wiki.wait_for_timeout(100)
    notice = await wiki.evaluate("()=>{const i=document.querySelector('#reader-body figure.entry-image img');const alt=i.alt,f=i.closest('figure');i.dispatchEvent(new Event('error'));const p=f.querySelector('.entry-image-missing');return [alt,p&&!f.querySelector('img')&&p.textContent]}")
    check("wiki: a missing image shows a notice with its alt text", notice[1] and notice[0] in notice[1] and "Image not available" in notice[1], notice)
    mug = await wiki.evaluate("async()=>{location.hash='#/MUGANI';await new Promise(r=>setTimeout(r,60));return !!document.querySelector('#reader-body .entry-quote-portrait')}")
    check("wiki: translated quotes keep their portrait", mug)
    # T4804: the planet economy glossary is gone; its old link shows the same state as any unknown entry
    await wiki.evaluate("()=>{location.hash='#/conceptos-economia-planetaria'}")
    await wiki.wait_for_timeout(100)
    check("wiki (T4804): the link of the removed planet economy glossary shows the empty reader", await wiki.evaluate("()=>!!document.querySelector('#reader-body .empty-state')"))
    # T2607: [[icon:…]] tokens show the game concept icons (ICONS.md) with the word as tooltip / alt text
    for lang, housing in (("es", "Vivienda"), ("en", "Housing"), ("jp", "住宅")):
        eco = await wiki.evaluate("""async(l)=>{const m=await import('./js/wiki-icons.js');const d=document.createElement('div');
            d.innerHTML=['[[icon+:housing]]','[[icon:housing]]','[[icon+:upkeep:energy]]','[[icon+:production:minerals]]','[[icon+:efficiency:minerals]]','[[icon+:upkeepChange:energy]]'].map(x=>'<p>'+m.formatWikiIcons(x,l)+'</p>').join('');
            return [...d.children].map(p=>{const i=p.querySelector('img');return i&&{alt:i.alt,title:i.title,src:i.getAttribute('src'),text:p.textContent}})}""", lang)
        check("wiki icons (" + lang + "): the economy concepts and the resource tokens still give their icon and translated word",
              all(i and i["title"] and not i["title"].startswith("wikiIcon") and i["src"].endswith(".png") for i in eco), eco)
        check("wiki icons (" + lang + "): [[icon+:…]] keeps the word visible next to a decorative icon, [[icon:…]] uses the word as alt",
              eco[0] and eco[1] and (eco[0]["alt"], eco[0]["text"], eco[1]["alt"], eco[1]["text"]) == ("", housing, housing, ""), eco[:2])
    await wiki.click(".lang-btn[data-lang=es]")
    found = await search("lanza de taquiones")
    leak = await search("icon+")
    await search("")
    check("wiki icons: search matches the words next to the icons, not the token syntax", any("Flotas contra las crisis" in b for b in found) and not leak, (found, leak))
    unit = await wiki.evaluate("""async()=>{const m=await import('./js/wiki-icons.js');return [m.formatWikiIcons('[[icon:stability]] y [[icon:nope|Algo]] [[icon:upkeep:unknown_res]]','es'),m.wikiIconText('[[icon+:buildTime]] 360','en')]}""")
    check("wiki icons: an unknown concept or resource falls back to its plain word", 'alt="Estabilidad"' in unit[0] and "Algo" in unit[0] and unit[0].count("<img") == 1 and unit[1] == "Build time 360", unit)
    # T4802: military and diplomacy concepts
    military = await wiki.evaluate("""async()=>{const [w,c,fs]=await Promise.all([import('./js/wiki-icons.js'),import('./js/concept-icons.js'),fetch('js/wiki-icons.js').then(r=>r.text())]);
        const keys=fs.match(/LABEL_KEYS = \\{([^}]*)\\}/)[1].match(/\\w+(?=: "wikiIcon)/g).filter(k=>!['upkeep','production','efficiency','upkeepChange'].includes(k));
        const bad=[];for(const l of ['es','en','jp'])for(const k of keys){const h=w.formatWikiIcons('[[icon+:'+k+']]',l);if(!h.startsWith('<img')||/title="(wikiIcon|")/.test(h)||h.endsWith('>'+k))bad.push(l+':'+k)}
        return {n:keys.length,bad,armor:['es','en','jp'].map(l=>w.formatWikiIcons('[[icon+:armor]]',l)),lance:w.formatWikiIcons('[[icon+:energyWeapon|lanza de taquiones]]','es'),slot:c.conceptIconPath('slotX')}}""")
    check("wiki icons (T4802): every concept has its icon and its tooltip word in es, en and jp", military["n"] >= 70 and not military["bad"], military)
    check("wiki icons (T4802): [[icon+:armor]] shows the armor icon with the official game name",
          all("ship_stats_armor.png" in h and 'title="' + w + '"' in h and h.endswith(">" + w) for h, w in zip(military["armor"], ("Blindaje", "Armor", "装甲"))), military["armor"])
    check("wiki icons (T4802): a word with its own text keeps the concept name as tooltip",
          'title="Armas de energía"' in military["lance"] and military["lance"].endswith(">lanza de taquiones") and military["slot"].endswith("text_ship_xl_slot.png"), military["lance"])
    # T4803: the combat articles show their icons (ICONS.md section 3), once per concept and line, never in headings
    stations = {"ionCannon", "spaceCitadel"}
    weapons = {"energyWeapon", "kineticWeapon"}
    article_icons = {
        "flotas-contra-crisis": weapons | {"hull", "armor", "shield", "explosiveWeapon", "strikeCraft", "pointDefense", "flak", "slotX", "slotT", "combatComputer", "corvette", "destroyer", "cruiser", "battleship"},
        "diseño-flotas-mecnicas": weapons | stations | {"explosiveWeapon", "strikeCraft", "pointDefense", "cloaking", "slotX", "combatComputer", "cruiser", "battleship", "titan"},
        "diseño-flotas-biologicas": weapons | stations | {"armor", "evasion", "speed", "cloaking", "slotG", "slotX", "slotT", "titan", "weaver", "harbinger"},
        "diseño-flotas-fauna-espacial": weapons | {"explosiveWeapon", "strikeCraft", "hull", "armor", "shield", "speed", "navalCapacity", "food", "technology", "corvette", "cruiser", "battleship", "titan", "spaceFauna"},
        "mecanica-crecimiento-naves-biologicas": {"mauler", "harbinger", "weaver", "starbase", "food", "alloys"},
        "titanes-aura": {"titan", "battleship"},
        "simulacion-combate": {"technology", "edict", "fleet"},
    }
    no_icons = ("diseño-naves-mecnicas", "diseño-naves-biologicas", "diseño-naves-fauna-espacial", "diseño-naves-ambicion-especiales")
    article_js = """async(s)=>{location.hash='#/'+encodeURIComponent(s);await new Promise(r=>setTimeout(r,80));const b=document.querySelector('#reader-body');
        const icons=[...b.querySelectorAll('img.wiki-concept-icon')];const repeated=[];
        b.querySelectorAll('p,li').forEach(l=>{const c=[...l.querySelectorAll('img.wiki-concept-icon')].map(i=>i.dataset.concept);if(new Set(c).size!==c.length)repeated.push(l.textContent.slice(0,60))});
        return {concepts:[...new Set(icons.map(i=>i.dataset.concept))].sort(),repeated,heading:b.querySelectorAll('h1 img,h2 img,h3 img,h4 img,h5 img,figcaption img').length,
          bad:icons.filter(i=>i.alt!==''||!i.title||i.title.startsWith('wikiIcon')||!i.src.endsWith('.png')||!(i.nextSibling&&i.nextSibling.textContent.trim())).length,
          raw:b.innerText.includes('[[')||b.innerText.includes(']]')}}"""
    for lang in ("es", "en", "jp"):
        await wiki.click(".lang-btn[data-lang=" + lang + "]")
        wrong = {}
        for slug, expected in article_icons.items():
            r = await wiki.evaluate(article_js, slug)
            # T5911: no limit per line any more (owner, 2026-12-24), so the articles may show more concepts
            if not expected <= set(r["concepts"]) or r["heading"] or r["bad"] or r["raw"]:
                wrong[slug] = (r, sorted(expected - set(r["concepts"])))
        check("wiki icons (T4803, T5911, " + lang + "): each combat article shows its icons with their words, not in headings", not wrong, wrong)
        designs = [s for s in no_icons if (await wiki.evaluate(article_js, s))["concepts"]]
        check("wiki icons (T4803, " + lang + "): the ship design articles have no icons", not designs, designs)
    marks = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "wiki_icon_marks.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    check("wiki icons (T5911): every mention of a word that carries an icon carries it in every article (tools/wiki_icon_marks.py)", marks.returncode == 0, marks.stdout[-600:])
    await wiki.click(".lang-btn[data-lang=es]")
    await wiki.evaluate(article_js, "flotas-contra-crisis")
    colour = await wiki.evaluate("()=>{const n=document.querySelector('#reader-body img[data-concept=armor]').nextSibling;return [n.className,n.textContent,n.style&&n.style.color]}")
    check("wiki icons (T4803): the word next to an icon keeps its highlight colour", colour[0] == "hl-word" and colour[1].startswith("blindaje") and colour[2] == "rgb(255, 174, 44)", colour)
    check("wiki: no page errors", not wiki_errors, wiki_errors)
    check("wiki: no local resource failed to load", not [u for u in wiki_missing if "Base%20estelar" not in u], wiki_missing)
    await wiki.close()
