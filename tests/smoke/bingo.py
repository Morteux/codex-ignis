"""Bingo QA: every bingo of BINGOS, layouts, marking, languages, missing icons, PNG download (P22.2, P24.1)."""
import json, os, re, subprocess, sys, tempfile
from playwright.async_api import TimeoutError as PlaywrightTimeout
from smoke.common import check, ROOT

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# Diagnostics of a download that never came: icons still loading, button state, status text.
DOWNLOAD_STATE_JS = "()=>({pending:[...document.querySelectorAll('#bingo-grid img')].filter(i=>!i.complete).map(i=>i.src.split('/').pop()),disabled:document.querySelector('#bingo-download').disabled,status:document.querySelector('#bingo-download-status').textContent})"


def built_from(module):
    """data/generated/<rulesetId>/ folder named in the header of a generated module (T2526: the
    newest folder is not always the one a module was built from)."""
    with open(module, encoding="utf-8") as f:
        ruleset = re.search(r"data/generated/([^/]+)/", f.readline()).group(1)
    return os.path.join(ROOT, "data", "generated", ruleset)


async def download_png(page, name, timeout=30000):
    """Clicks #bingo-download and returns (first 24 bytes, file name, status text), or None after a
    FAIL check with diagnostics if no download comes (P22.13: never stop the whole suite)."""
    try:
        async with page.expect_download(timeout=timeout) as dl_info:
            await page.click("#bingo-download")
        dl = await dl_info.value
    except PlaywrightTimeout:
        check("bingo: " + name + " (no download within %d s)" % (timeout // 1000), False, await page.evaluate(DOWNLOAD_STATE_JS))
        return None
    path = os.path.join(tempfile.gettempdir(), dl.suggested_filename)
    await dl.save_as(path)
    with open(path, "rb") as f:
        head = f.read(24)
    os.remove(path)
    return head, dl.suggested_filename, await page.evaluate("()=>document.querySelector('#bingo-download-status').textContent")


def png_width(head):
    return int.from_bytes(head[16:20], "big")


async def run(t):
    ctx = t.ctx
    # P22.2: bingo QA — both bingos, marking, languages, missing icons, PNG download
    bingo = await ctx.new_page()
    bingo_errors, bingo_missing = [], []
    bingo.on("pageerror", lambda e: bingo_errors.append(str(e)))
    bingo.on("requestfailed", lambda r: r.url.startswith("file:") and bingo_missing.append(r.url))
    icon_png = open(os.path.join(ROOT, "img", "ui", "Icon_pop.png"), "rb").read()

    async def fake_assets(route):  # remote icons served with CORS (like GitHub Pages); one of them missing
        if route.request.url.endswith("GFX_origin_default.png"):
            await route.fulfill(status=404, body="")
        else:
            await route.fulfill(status=200, body=icon_png, headers={"Content-Type": "image/png", "Access-Control-Allow-Origin": "*"})
    await bingo.route("https://morteux.github.io/**", fake_assets)
    await bingo.goto("file://" + ROOT + "/bingo.html")
    await bingo.wait_for_timeout(400)
    # T5401: start without marks saved by an earlier run
    await bingo.evaluate("()=>Object.keys(localStorage).filter(k=>k.startsWith('codex-ignis-bingo-')).forEach(k=>localStorage.removeItem(k))")
    await bingo.reload()
    await bingo.wait_for_timeout(400)
    await bingo.click(".lang-btn[data-lang=en]")
    sizes = await bingo.evaluate("async()=>{const m=await import('./js/bingo-items.js');return [m.ORIGIN_BINGO.length,m.PRINCIPLE_BINGO.length,m.ORIGIN_BINGO.map(e=>e.i18nKey).concat(m.PRINCIPLE_BINGO.map(e=>e.i18nKey))]}")
    # P24.1: generic engine — the selector lists every bingo of BINGOS, each one with its data
    bingos = await bingo.evaluate("async()=>(await import('./js/bingo-data.js')).BINGOS.map(b=>({id:b.id,layout:b.layout.type,n:b.items.length,size:b.iconSize,keys:b.items.every(i=>i.i18nKey&&(i.img===null||typeof i.img==='string'))}))")
    options = await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-type option')].map(o=>[o.value,o.textContent])")
    check("bingo: the selector lists every bingo of BINGOS, named", [o[0] for o in options] == [b["id"] for b in bingos] and all(o[1] and not o[1].startswith("bingoType") for o in options) and all(b["keys"] and b["size"] > 0 and b["layout"] in ("grid", "ordered", "shape") for b in bingos), (options, bingos))
    first = await bingo.evaluate("()=>[getComputedStyle(document.querySelector('#bingo-grid')).getPropertyValue('--bingo-cell'),document.querySelector('#bingo-grid .bingo-card').getBoundingClientRect().width,document.querySelector('#bingo-description').textContent]")
    check("bingo: origins keep their cell size (iconSize 110) and show a description", first[0].strip() == "110px" and 110 <= first[1] < 200 and first[2], first)
    cards_js = "()=>[...document.querySelectorAll('#bingo-grid .bingo-card')].map(c=>[c.getAttribute('aria-label'),c.getAttribute('aria-pressed'),c.classList.contains('is-marked'),c.querySelector('img').crossOrigin])"
    origins = await bingo.evaluate(cards_js)
    check("bingo: origins grid has one card per origin, named, CORS icons", len(origins) == sizes[0] and all(c[0] and c[0] not in sizes[2] and c[3] == "anonymous" for c in origins), (len(origins), origins[:3]))
    # T2402: origins in the in-game order, generated from the extractor's origins.json (T2511)
    order_file = os.path.join(ROOT, "js", "bingo-origin-order.js")
    fresh = os.path.join(tempfile.gettempdir(), "bingo-origin-order-smoke.js")
    build = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "extract", "build_origin_order.py"), "--out", fresh, "--data", built_from(order_file)], capture_output=True, text=True)
    same = build.returncode == 0 and open(fresh, encoding="utf-8").read() == open(order_file, encoding="utf-8").read()
    if os.path.exists(fresh):
        os.remove(fresh)
    check("bingo: js/bingo-origin-order.js equals a fresh build from origins.json", same, build.stderr[-500:])
    game_order = await bingo.evaluate("""async()=>{const o=(await import('./js/bingo-origin-order.js')).ORIGIN_GAME_ORDER,items=(await import('./js/bingo-items.js')).ORIGIN_BINGO,
        b=(await import('./js/bingo-data.js')).BINGOS.find(x=>x.id==='origins');
        const sorted=[...items].sort((x,y)=>o.indexOf(x.origin)-o.indexOf(y.origin));
        const shown=[...document.querySelectorAll('#bingo-grid .bingo-card img')].map(i=>i.getAttribute('src').split('/').pop());
        return {missing:items.filter(i=>!o.includes(i.origin)).map(i=>i.i18nKey),dupes:items.length-new Set(items.map(i=>i.origin)).size,
          layout:b.layout.type,order:JSON.stringify(b.layout.order)===JSON.stringify(sorted.map(i=>i.i18nKey)),
          dom:JSON.stringify(shown)===JSON.stringify(sorted.map(i=>i.img.split('/').pop())),first:o.slice(0,3),n:o.length}}""")
    check("bingo: every origin cell names a game origin of origins.json, once", not game_order["missing"] and game_order["dupes"] == 0, game_order)
    check("bingo: origins use the ordered layout and are shown in the in-game order", game_order["layout"] == "ordered" and game_order["order"] and game_order["dom"] and game_order["first"] == ["origin_default", "origin_great_mosaic", "origin_default_nomads"], game_order)
    # T2529: the bingos follow the current version (4.6.0): the generated cells and the origin order come from its data,
    # the three Willpower origins have their cell with the official names, and the Willpower DLC has its cell.
    v460 = await bingo.evaluate("""async()=>{const g=await import('./js/bingo-game-items.js'),o=await import('./js/bingo-origin-order.js'),
        items=(await import('./js/bingo-items.js')).ORIGIN_BINGO,{t}=await import('./js/i18n.js');
        const keys=['originGreatMosaic','originGoldenGeneration','originLostMakers'];
        return {game:g.BINGO_GAME_VERSION,order:o.ORIGIN_ORDER_VERSION,origins:items.filter(i=>keys.includes(i.i18nKey)).map(i=>i.origin),
          names:['es','en','jp'].map(l=>keys.map(k=>t(l,k))),dlc:g.DLC_BINGO.filter(d=>d.dlc==='Willpower').map(d=>d.img)}}""")
    check("bingo (T2529): game cells and origin order generated from stellaris-pc-4.6.2 (T6202), Willpower origins and DLC have their cells",
          v460["game"] == v460["order"] == "stellaris-pc-4.6.2" and v460["origins"] == ["origin_great_mosaic", "origin_golden_generation", "origin_lost_makers"]
          and v460["names"][1] == ["Great Mosaic", "Golden Generation", "Lost Makers"] and v460["names"][0][0] == "Gran mosaico"
          and v460["dlc"] == ["dlc/willpower_big.png"], v460)
    await bingo.click("#bingo-grid .bingo-card >> nth=1")
    await bingo.click("#bingo-grid .bingo-card >> nth=3")
    await bingo.click("#bingo-grid .bingo-card >> nth=3")
    marked = [i for i, c in enumerate(await bingo.evaluate(cards_js)) if c[2]]
    check("bingo: clicking marks a card, clicking again unmarks it (aria-pressed follows)", marked == [1] and (await bingo.evaluate(cards_js))[1][1] == "true", marked)
    await bingo.select_option("#bingo-type", "principles")
    principles = await bingo.evaluate(cards_js)
    check("bingo: principles grid has one card per principle, named", len(principles) == sizes[1] and all(c[0] and c[0] not in sizes[2] for c in principles) and not any(c[2] for c in principles), len(principles))
    small = await bingo.evaluate("()=>[document.querySelector('#bingo-grid').classList.contains('bingo-grid--compact'),document.querySelector('#bingo-grid .bingo-card').getBoundingClientRect().width,!!document.querySelector('#bingo-grid .bingo-card-title--visible'),document.querySelectorAll('#bingo-grid .bingo-card[data-tags~=hive]').length]")
    check("bingo: principles keep their small cells, names as tooltip only, tags on the cards", small[0] and 58 <= small[1] < 110 and not small[2] and small[3] > 10, small)
    await bingo.click("#bingo-grid .bingo-card >> nth=0")
    await bingo.select_option("#bingo-type", "origins")
    await bingo.click(".lang-btn[data-lang=jp]")
    jp_cards = await bingo.evaluate(cards_js)
    check("bingo: marks survive type and language switches", [i for i, c in enumerate(jp_cards) if c[2]] == [1] and jp_cards[1][1] == "true", [i for i, c in enumerate(jp_cards) if c[2]])
    check("bingo: names and <html lang> follow the language", await bingo.evaluate("()=>document.documentElement.lang") == "ja" and jp_cards[1][0] != origins[1][0] and await bingo.evaluate("()=>document.querySelector('#bingo-download').textContent") == "画像としてダウンロード", (jp_cards[1][0], origins[1][0]))
    await bingo.click(".lang-btn[data-lang=en]")
    await bingo.wait_for_timeout(300)
    missing_icon = await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-grid .bingo-card.is-image-missing')].map(c=>c.getAttribute('aria-label'))")
    check("bingo: a missing icon is flagged on its card (only that one)", len(missing_icon) == 1, missing_icon)
    for kind in ("origins", "principles"):
        await bingo.select_option("#bingo-type", kind)
        name = "PNG download of " + kind + " (valid PNG, 9 columns, no error)"
        got = await download_png(bingo, name)
        if got:
            head, filename, status = got
            width, height = png_width(head), int.from_bytes(head[20:24], "big")
            check("bingo: " + name, head[:8] == PNG_SIGNATURE and width == (24 * 2 + 9 * 150) * 2 and height > 0 and not status and filename == "bingo-" + ("origenes" if kind == "origins" else "principios") + "-stellaris.png", (filename, width, height, status))
    # P24.3: ethics bingo on the in-game wheel (fanatic ethics around the moderate ones, gestalt in the centre);
    # T2532: the eight Absolute ethics of 4.6.0 on an outer ring of a 7×7 grid, on the axis of their fanatic ethic
    await bingo.select_option("#bingo-type", "ethics")
    ethics = await bingo.evaluate("()=>{const g=document.querySelector('#bingo-grid').getBoundingClientRect();return [...document.querySelectorAll('#bingo-grid .bingo-card')].map(c=>{const r=c.getBoundingClientRect();return {name:c.getAttribute('aria-label'),row:+c.style.gridRow,col:+c.style.gridColumn,fanatic:(c.dataset.tags||'').includes('fanatic'),absolute:(c.dataset.tags||'').includes('absolute'),gestalt:(c.dataset.tags||'')==='gestalt',img:c.querySelector('img').src,cx:Math.round(r.left+r.width/2-g.left-g.width/2),visible:!!c.querySelector('.bingo-card-title--visible')}})}")
    centre = [e for e in ethics if e["gestalt"]]
    check("bingo: ethics bingo has the 25 ethics (8 Absolute), named, with their ethics/ icons", len(ethics) == 25 and sum(e["absolute"] for e in ethics) == 8 and all(e["name"] and not e["name"].startswith("ethic") and "/ethics/" in e["img"] for e in ethics), ethics[:2])
    ring = lambda e: max(abs(e["row"] - 4), abs(e["col"] - 4))
    check("bingo: ethics wheel — Absolute ethics on the outer ring, then fanatic, moderate inside, gestalt centred", len(centre) == 1 and (centre[0]["row"], centre[0]["col"]) == (4, 4) and abs(centre[0]["cx"]) <= 2
          and all((ring(e) == 3) == e["absolute"] and (ring(e) == 2) == e["fanatic"] for e in ethics) and len({(e["row"], e["col"]) for e in ethics}) == 25, centre)
    fanatic_at = {(e["row"], e["col"]) for e in ethics if e["fanatic"]}
    check("bingo (T2532): every Absolute ethic is on the axis of a fanatic ethic, one cell further out",
          all((4 + (e["row"] - 4) * 2 // 3, 4 + (e["col"] - 4) * 2 // 3) in fanatic_at for e in ethics if e["absolute"]), [e["name"] for e in ethics if e["absolute"]])
    # T4601: small cells, no names under the icons (tooltip and accessible name only), on screen, mobile and PNG
    size_js = """()=>{const g=document.querySelector('#bingo-grid'),c=[...g.querySelectorAll('.bingo-card')];
        return {cell:getComputedStyle(g).getPropertyValue('--bingo-cell').trim(),width:Math.max(...c.map(x=>x.getBoundingClientRect().width)),
          height:Math.max(...c.map(x=>x.getBoundingClientRect().height)),grid:g.scrollWidth-g.clientWidth,page:document.documentElement.scrollWidth-innerWidth,
          hidden:c.every(x=>{const s=x.querySelector('.bingo-card-title');return !s.classList.contains('bingo-card-title--visible')&&s.getBoundingClientRect().width<=1}),
          named:c.every(x=>x.title&&x.title===x.getAttribute('aria-label')&&x.title===x.querySelector('.bingo-card-title').textContent)}}"""
    desktop = await bingo.evaluate(size_js)
    check("bingo (T4601): ethics cells are small, names only as tooltip and accessible name", desktop["cell"] == "64px" and desktop["width"] <= 66 and desktop["height"] <= 70 and desktop["hidden"] and desktop["named"], desktop)
    viewport = bingo.viewport_size
    await bingo.set_viewport_size({"width": 360, "height": 780})
    mobile = await bingo.evaluate(size_js)
    check("bingo (T4601): on mobile the ethics wheel fits, with smaller cells and no names", mobile["width"] <= 52 and mobile["height"] <= 56 and mobile["hidden"] and mobile["named"] and mobile["grid"] <= 0 and mobile["page"] <= 0, mobile)
    await bingo.set_viewport_size(viewport)
    await bingo.click("#bingo-grid .bingo-card[data-tags=gestalt]")
    await bingo.evaluate("()=>{window.smokeTexts=[];const p=CanvasRenderingContext2D.prototype;window.smokeFillText=p.fillText;p.fillText=function(s,...a){window.smokeTexts.push(String(s));return window.smokeFillText.call(this,s,...a)}}")
    got = await download_png(bingo, "PNG download of the ethics wheel (7 columns)")
    texts = await bingo.evaluate("()=>{CanvasRenderingContext2D.prototype.fillText=window.smokeFillText;return window.smokeTexts}")
    if got:
        check("bingo: PNG download of the ethics wheel (7 columns)", got[0][:8] == PNG_SIGNATURE and png_width(got[0]) == (24 * 2 + 7 * 100) * 2 and got[1] == "bingo-eticas-stellaris.png", (got[1], png_width(got[0])))
        height = int.from_bytes(got[0][20:24], "big")  # the icons are served by fake_assets, so no cell needs its name
        check("bingo (T4601): the ethics PNG has square cells and only its heading as text", height == (24 * 2 + 78 + 7 * 100) * 2 and len(texts) == 2, (height, texts))
    # P24.4: authorities bingo, one cell per icon of authorities/, base authorities first
    await bingo.select_option("#bingo-type", "authorities")
    auths = await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-grid .bingo-card')].map(c=>[c.getAttribute('aria-label'),c.querySelector('img').src.split('/').pop(),c.dataset.tags||''])")
    tree_icons = sorted(set(l.strip(" │├└─\n") for l in open(os.path.join(ROOT, "StellarisAssetsFileTree.txt"), encoding="utf-8") if "Auth_" in l and not re.search(r"_\d+x\d+\.png", l)))  # T2703: the game's small _35x35 copies are not cells
    names = [a[0] for a in auths]
    check("bingo: authorities bingo has one cell per icon of authorities/ (79), each with its own name", len(auths) == 79 and sorted(a[1] for a in auths) == tree_icons and len(set(names)) == 79
          and not any("undefined" in n or n.startswith("authority") for n in names), (len(auths), names[:3]))
    check("bingo: authorities start with the 10 base ones, then the ascension variants named '<variant> (<base authority>)'",
          auths[0][1] == "Auth_democratic.png" and all("(" not in n for n in names[:10]) and all(n.endswith(")") and a[2] for n, a in zip(names[10:], auths[10:])) and names[10].endswith(" (" + names[0] + ")"), names[:12])
    # T2405: each icon is the game authority "auth_<cell id>", and the names are the official ones
    generated = built_from(os.path.join(ROOT, "js", "bingo-game-items.js"))  # T2529: the current version (4.6.0)
    game_auths = {}  # game id -> (icon file, base authority id)
    with open(os.path.join(generated, "authorities.json"), encoding="utf-8") as f:
        for item in json.load(f)["items"]:
            for entry in [item] + item["swaps"]:
                if item["id"] != "auth_ancient_machine_intelligence":
                    game_auths[entry["id"]] = (entry["icon"]["asset"], item["id"])
    cells = await bingo.evaluate("""async()=>{const b=(await import('./js/bingo-data.js')).BINGOS.find(x=>x.id==='authorities'),s=(await import('./js/i18n-bingo.js')).strings,n=(await import('./js/i18n-empire-names.js')).strings;
        return b.items.map(i=>({id:i.id,img:i.img,base:i.variantKey?n.en[i.variantKey]:null,
          names:Object.fromEntries(['es','en','jp'].map(l=>[l,s[l][i.i18nKey]??(i.id==='mutualistic_intelligence'?n[l][i.i18nKey]:null)]))}))}""")
    # The game splits this variant by ruler class (T2406); its own icon file is not in the game data.
    split = {"cyber_dictatorial_collectivist": "auth_cyber_dictatorial_collectivist_official"}
    game_id = lambda c: split.get(c["id"], "auth_" + c["id"])
    wrong_icons = [c["id"] for c in cells if c["id"] not in split and game_auths.get(game_id(c), ("",))[0] != c["img"]]
    check("bingo: each authority icon is the one of the game variant of its cell (authorities.json)", not wrong_icons, wrong_icons)
    official, wrong_names = {}, []
    for lang, language in (("es", "spanish"), ("en", "english"), ("jp", "japanese")):
        with open(os.path.join(generated, "localisation", language + ".json"), encoding="utf-8") as f:
            official[lang] = json.load(f)["sets"]["authorities"]
        # the other base cells share their names with the simulator (not replaced by T2405)
        wrong_names += [(lang, c["id"], c["names"][lang]) for c in cells if (c["base"] or c["id"] in ("mutualistic_intelligence", "memory_aggregator", "neural_chorus")) and c["names"][lang] != official[lang].get(game_id(c))]
    check("bingo: authority variants (and Mutualistic Intelligence, Memory Aggregator, Neural Chorus) use the official es/en/jp names", len(cells) == 79 and not wrong_names, wrong_names[:5])
    wrong_base = [(c["id"], c["base"]) for c in cells if c["base"] and c["base"] != official["en"][game_auths.get(game_id(c), ("", "auth_democratic"))[1]]]
    check("bingo: the base authority in brackets is the one the game variant belongs to", not wrong_base, wrong_base[:5])
    # T2406: the 4 "Dictatorial Alignment" cells by ruler class, after the generic icon
    ruler = [a for a in auths if "_dictatorial_collectivist" in a[1]]
    check("bingo: Dictatorial Alignment has the generic cell and one per ruler class, told apart by name",
          [a[1] for a in ruler] == ["Auth_cyber_dictatorial_collectivist" + s + ".png" for s in ("", "_official", "_commander", "_scientist", "_vacant")]
          and all(a[0].startswith(official["en"]["auth_cyber_dictatorial_collectivist_official"] + " – ") for a in ruler[1:]) and ruler[2][0] == "Dictatorial Alignment – Commander (Dictatorial)", [a[0] for a in ruler])
    await bingo.click("#bingo-grid .bingo-card >> nth=10")
    await bingo.select_option("#bingo-type", "ethics")
    await bingo.select_option("#bingo-type", "authorities")
    check("bingo: a variant cell is marked on its own (not its base authority)", await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-grid .bingo-card')].map((c,i)=>c.classList.contains('is-marked')?i:-1).filter(i=>i>=0)") == [10])
    # T3501: rare and dangerous technologies bingo, generated from technologies.json
    fresh_items, fresh_strings = (os.path.join(tempfile.gettempdir(), n) for n in ("bingo-game-items-smoke.js", "i18n-bingo-game-smoke.js"))
    build = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "extract", "build_bingo_game_items.py"), "--out-items", fresh_items, "--out-strings", fresh_strings,
                            "--data", built_from(os.path.join(ROOT, "js", "bingo-game-items.js"))], capture_output=True, text=True)
    same = build.returncode == 0 and all(open(a, encoding="utf-8").read() == open(os.path.join(ROOT, "js", b), encoding="utf-8").read()
                                         for a, b in ((fresh_items, "bingo-game-items.js"), (fresh_strings, "i18n-bingo-game.js")))
    for path in (fresh_items, fresh_strings):
        if os.path.exists(path):
            os.remove(path)
    check("bingo: js/bingo-game-items.js and js/i18n-bingo-game.js equal a fresh build from the game data", same, build.stderr[-500:])
    sys.path.insert(0, os.path.join(ROOT, "tools", "extract"))
    from build_tech_data import kind as tech_kind
    with open(os.path.join(generated, "technologies.json"), encoding="utf-8") as f:
        game_techs = {i["id"]: tech_kind(i["flags"]) for i in json.load(f)["items"]}
    expected = {i: k for i, k in game_techs.items() if k in ("rare", "dangerous")}
    with open(os.path.join(generated, "localisation", "english.json"), encoding="utf-8") as f:
        tech_names = json.load(f)["sets"]["technologies"]
    tree_techs = set(l.strip(" │├└─\n") for l in open(os.path.join(ROOT, "StellarisAssetsFileTree.txt"), encoding="utf-8") if l.strip(" │├└─\n").startswith("tech_"))
    await bingo.select_option("#bingo-type", "technologies")
    techs = await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-grid .bingo-card')].map(c=>({id:c.dataset.id,name:c.getAttribute('aria-label'),frame:c.dataset.frame,img:c.querySelector('img').src.split('/').pop(),border:getComputedStyle(c).borderTopColor,tags:c.dataset.tags}))")
    ids = [c["id"] for c in techs]  # two technologies may share an icon (tech_mega_assembly.png)
    check("bingo: technologies bingo has every rare and dangerous technology of technologies.json, once, rare first",
          sorted(ids) == sorted(expected) and len(set(ids)) == len(ids) and [c["frame"] for c in techs] == sorted((c["frame"] for c in techs), key=["rare", "dangerous"].index)
          and all(c["frame"] == expected.get(i) and c["tags"].startswith(c["frame"]) for c, i in zip(techs, ids)), (len(techs), len(expected)))
    check("bingo: technology cells use the official names and the technologies/ icons of StellarisAssets",
          all(c["name"] == tech_names.get(i) for c, i in zip(techs, ids)) and all(c["img"] in tree_techs for c in techs), [(c["name"], c["img"]) for c, i in zip(techs, ids) if c["name"] != tech_names.get(i) or c["img"] not in tree_techs][:5])
    borders = {c["frame"]: c["border"] for c in techs}
    check("bingo: rare technologies have a purple frame and dangerous ones a red frame", borders.get("rare") == "rgb(185, 140, 255)" and borders.get("dangerous") == "rgb(255, 138, 122)", borders)
    await bingo.click("#bingo-grid .bingo-card[data-frame=dangerous]")
    got = await download_png(bingo, "PNG download of the technologies bingo (12 columns)")
    if got:
        check("bingo: PNG download of the technologies bingo (12 columns)", got[0][:8] == PNG_SIGNATURE and png_width(got[0]) == (24 * 2 + 12 * 150) * 2 and got[1] == "bingo-tecnologias-stellaris.png" and not got[2], (got[1], png_width(got[0])))
    # T3502: DLC bingo, every DLC installed with the game (dlc.json, T2519), reserved slots without icon
    with open(os.path.join(generated, "dlc.json"), encoding="utf-8") as f:
        game_dlcs = {d["id"]: d for d in json.load(f)["items"] if d["installed"] and d["category"]}
    tree_dlc = set(l.strip(" │├└─\n") for l in open(os.path.join(ROOT, "StellarisAssetsFileTree.txt"), encoding="utf-8"))
    await bingo.select_option("#bingo-type", "dlc")
    dlcs = await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-grid .bingo-card')].map(c=>({id:c.dataset.id,name:c.getAttribute('aria-label'),tags:c.dataset.tags,img:c.querySelector('img')?.src.split('/').pop()??null,path:c.querySelector('img')?.src,placeholder:c.dataset.placeholder==='true',slot:!!c.querySelector('.bingo-card-slot'),visible:!!c.querySelector('.bingo-card-title--visible')}))")
    categories = ["expansion", "story_pack", "species_pack", "content_pack"]
    check("bingo: DLC bingo has every DLC installed with the game, once, expansions first and in release order",
          sorted(c["id"] for c in dlcs) == sorted(game_dlcs) and [(categories.index(c["tags"]), c["id"]) for c in dlcs] == sorted((categories.index(c["tags"]), c["id"]) for c in dlcs)
          and all(c["tags"] == game_dlcs[c["id"]]["category"] for c in dlcs), [(c["id"], c["tags"]) for c in dlcs][:5])
    check("bingo: DLC cells show their game name and their dlc/ icon",
          all(c["name"] == (game_dlcs[c["id"]]["localised_name"] or game_dlcs[c["id"]]["name"]) and c["visible"] and not c["slot"] for c in dlcs)
          and all(c["placeholder"] or (c["img"] == ((game_dlcs[c["id"]]["icon_big"] or game_dlcs[c["id"]]["icon"] or {}).get("asset") or "").split("/")[-1] and c["img"] in tree_dlc) for c in dlcs),
          [c for c in dlcs if not c["placeholder"] and c["img"] not in tree_dlc][:8])
    # T4602: the DLCs without an icon in the game show the game's own icon (StellarisAssets interface/exe_icon.png)
    placeholders = [c for c in dlcs if c["placeholder"]]
    without_icon = sorted(i for i, d in game_dlcs.items() if not d["icon_big"] and not d["icon"])
    check("bingo (T4602): the 6 DLC cells without a DLC icon show the Stellaris icon as placeholder",
          len(placeholders) == 6 and sorted(c["id"] for c in placeholders) == without_icon and all(c["path"].endswith("/interface/exe_icon.png") for c in placeholders)
          and "exe_icon.png" in tree_dlc, placeholders[:6])
    dlc_sizes = await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-grid .bingo-card img')].map(i=>{const r=i.getBoundingClientRect(),c=i.closest('.bingo-card').getBoundingClientRect();return [Math.round(r.width),Math.round(Math.abs((r.left+r.right)-(c.left+c.right))/2)]})")
    check("bingo (T5912): the DLC icons are at most 80 px wide and centred in their cell",
          dlc_sizes and all(w <= 80 and off <= 2 for w, off in dlc_sizes), dlc_sizes[:6])
    await bingo.click("#bingo-grid .bingo-card >> nth=0")
    await bingo.click("#bingo-grid .bingo-card[data-placeholder] >> nth=0")
    await bingo.evaluate("()=>{window.smokeIcons=[];const p=CanvasRenderingContext2D.prototype;window.smokeDrawImage=p.drawImage;p.drawImage=function(i,...a){if(i instanceof HTMLImageElement&&i.naturalWidth)window.smokeIcons.push(i.src.split('/').pop());return window.smokeDrawImage.call(this,i,...a)}}")
    got = await download_png(bingo, "PNG download of the DLC bingo (8 columns)")
    drawn = await bingo.evaluate("()=>{CanvasRenderingContext2D.prototype.drawImage=window.smokeDrawImage;return window.smokeIcons}")
    if got:
        check("bingo: PNG download of the DLC bingo (8 columns)", got[0][:8] == PNG_SIGNATURE and png_width(got[0]) == (24 * 2 + 8 * 100) * 2 and got[1] == "bingo-dlc-stellaris.png" and not got[2], (got[1], png_width(got[0])))
        check("bingo (T4602): the DLC PNG draws every icon, the 6 placeholders included", len(drawn) == len(dlcs) and drawn.count("exe_icon.png") == 6, (len(drawn), drawn.count("exe_icon.png")))
    # P24.1: a "shape" bingo with an item without image (test-only entry added to BINGOS)
    await bingo.evaluate("async()=>{const m=await import('./js/bingo-data.js');m.BINGOS.push({id:'smokeShape',titleKey:'bingoTypeOrigins',fileSlug:'smoke',iconSize:70,showNames:false,layout:{type:'shape',rows:3,columns:3,cells:{originDefault:[1,1],originRemnants:[2,2],originTree:[3,3]}},items:[{img:'origins/GFX_origin_remnants.png',i18nKey:'originRemnants'},{img:null,i18nKey:'originTree'},{img:'origins/GFX_origin_scion.png',i18nKey:'originScion'}]})}")
    await bingo.click(".lang-btn[data-lang=es]")
    await bingo.click(".lang-btn[data-lang=en]")
    await bingo.select_option("#bingo-type", "smokeShape")
    shape = await bingo.evaluate("()=>[...document.querySelectorAll('#bingo-grid .bingo-card')].map(c=>{const r=c.getBoundingClientRect();return [c.style.gridRow,c.style.gridColumn,!!c.querySelector('.bingo-card-slot'),c.classList.contains('is-image-missing'),Math.round(r.width),Math.round(r.left),Math.round(r.top)]})")
    check("bingo: shape layout places each cell at its row/column (unplaced items hidden)", len(shape) == 2 and shape[0][:2] == ["2", "2"] and shape[1][:2] == ["3", "3"] and shape[1][5] > shape[0][5] and shape[1][6] > shape[0][6], shape)
    check("bingo: an item without image keeps an empty slot of the same size", shape[1][2] and shape[1][3] and not shape[0][2] and abs(shape[0][4] - shape[1][4]) <= 1, shape)
    await bingo.click("#bingo-grid .bingo-card >> nth=1")
    got = await download_png(bingo, "PNG download of a shape bingo uses its own columns")
    if got:
        check("bingo: PNG download of a shape bingo uses its own columns", got[0][:8] == PNG_SIGNATURE and png_width(got[0]) == (24 * 2 + 3 * 150) * 2 and got[1] == "bingo-smoke-stellaris.png", (got[1], png_width(got[0])))
    # P22.13: an icon request that never answers delays the PNG (ICON_WAIT_MS of js/bingo.js, 5 s) but never blocks it
    stalled = []
    await bingo.route("**/smoke_stalled.png", lambda route: stalled.append(route))
    await bingo.evaluate("async()=>{const m=await import('./js/bingo-data.js');m.BINGOS.push({id:'smokeStalled',titleKey:'bingoTypeOrigins',fileSlug:'stalled',iconSize:70,showNames:false,layout:{type:'grid',columns:2},items:[{img:'origins/GFX_origin_remnants.png',i18nKey:'originRemnants'},{img:'origins/smoke_stalled.png',i18nKey:'originScion'}]})}")
    await bingo.click(".lang-btn[data-lang=es]")
    await bingo.click(".lang-btn[data-lang=en]")
    await bingo.select_option("#bingo-type", "smokeStalled")
    got = await download_png(bingo, "a stalled icon request does not block the PNG download", timeout=15000)
    if got:
        check("bingo: a stalled icon request does not block the PNG download", stalled and got[0][:8] == PNG_SIGNATURE and got[1] == "bingo-stalled-stellaris.png" and not got[2], (len(stalled), got[1], got[2]))
    for route in stalled:
        await route.abort()
    await bingo.select_option("#bingo-type", "origins")
    check("bingo: leaving a shape bingo restores the flowing grid", await bingo.evaluate("()=>!document.querySelector('#bingo-grid').classList.contains('bingo-grid--shape')&&!document.querySelector('#bingo-grid .bingo-card').style.gridRow"))
    await bingo.reload()
    await bingo.wait_for_timeout(300)
    check("bingo: after a reload the grid matches the selected type", len(await bingo.evaluate(cards_js)) == (sizes[1] if await bingo.evaluate("()=>document.querySelector('#bingo-type').value") == "principles" else sizes[0]))
    # T5401: the marks of each bingo are saved in localStorage (one key per bingo id) and survive a reload;
    # the clear button empties only the visible bingo
    stored = await bingo.evaluate("()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('codex-ignis-bingo-')).map(k=>[k,JSON.parse(localStorage.getItem(k))]))")
    check("bingo (T5401): one localStorage key per marked bingo, with the ids of its marked cells",
          set(stored) >= {"codex-ignis-bingo-" + b for b in ("origins", "principles", "ethics", "authorities", "technologies", "dlc")}
          and len(stored["codex-ignis-bingo-origins"]) == 1 and len(stored["codex-ignis-bingo-dlc"]) == 2, stored)
    reloaded = [i for i, c in enumerate(await bingo.evaluate(cards_js)) if c[2]]
    check("bingo (T5401): the marks survive a reload", await bingo.evaluate("()=>document.querySelector('#bingo-type').value") == "origins" and reloaded == [1], reloaded)
    await bingo.select_option("#bingo-type", "dlc")
    dlc_marked = await bingo.evaluate("()=>document.querySelectorAll('#bingo-grid .bingo-card.is-marked').length")
    check("bingo (T5401): the clear button has its translated label", await bingo.evaluate("()=>document.querySelector('#bingo-clear').textContent") == "Clear")
    await bingo.click("#bingo-clear")
    after = await bingo.evaluate("()=>[document.querySelectorAll('#bingo-grid .bingo-card.is-marked').length,localStorage.getItem('codex-ignis-bingo-dlc'),localStorage.getItem('codex-ignis-bingo-origins')]")
    check("bingo (T5401): clear unmarks the visible bingo and removes its key, other bingos keep theirs", dlc_marked == 2 and after[0] == 0 and after[1] is None and after[2], (dlc_marked, after))
    await bingo.evaluate("()=>localStorage.setItem('codex-ignis-bingo-principles','not json')")
    await bingo.reload()
    await bingo.wait_for_timeout(300)
    await bingo.select_option("#bingo-type", "principles")
    check("bingo (T5401): a broken stored value loads as an empty bingo", await bingo.evaluate("()=>document.querySelectorAll('#bingo-grid .bingo-card.is-marked').length") == 0)
    await bingo.evaluate("()=>Object.keys(localStorage).filter(k=>k.startsWith('codex-ignis-bingo-')).forEach(k=>localStorage.removeItem(k))")
    check("bingo: no page errors", not bingo_errors, bingo_errors)
    check("bingo: no local resource failed to load", not bingo_missing, bingo_missing)
    await bingo.close()
