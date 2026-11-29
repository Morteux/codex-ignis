"""StellarisAssets index (T2704): every StellarisAssets image the site's scripts name exists in its index.json.

Reads the local StellarisAssets repository (STELLARIS_ASSETS_DIR, else the sibling folder the extractor
writes to) and scans js/ for string literals `<folder>/<file>.png` of a StellarisAssets folder (paths
built with `${...}` are skipped: they are checked by the page tests)."""
import json, os, re, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler
from smoke.common import check, LocalServer, ROOT


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

ASSETS_DIR = os.environ.get("STELLARIS_ASSETS_DIR") or os.path.join(os.path.dirname(ROOT), "StellarisAssets")
COMMENTS = re.compile(r"/\*.*?\*/|^\s*//[^\n]*", re.S | re.M)


def site_paths(folders):
    pattern = re.compile(r"[\"'`]((?:" + "|".join(re.escape(f) for f in sorted(folders)) + r")/[^\"'`$\s]+?\.png)[\"'`]")
    found = {}
    for d, _, names in os.walk(os.path.join(ROOT, "js")):
        for n in names:
            if n.endswith(".js"):
                p = os.path.join(d, n)
                with open(p, encoding="utf-8", errors="replace") as fh:
                    code = COMMENTS.sub("", fh.read())  # examples in comments ("civics/Civic_x.png") are no links
                    for m in pattern.finditer(code):
                        found.setdefault(m.group(1), os.path.relpath(p, ROOT).replace("\\", "/"))
    return found


async def run(t):
    path = os.path.join(ASSETS_DIR, "index.json")
    if not os.path.isfile(path):
        check("assets index: StellarisAssets/index.json not found locally, skipped", True, path)
        return
    with open(path, encoding="utf-8") as fh:
        index = json.load(fh)
    files = {item["file"] for item in index["items"]}
    check("assets index: rulesetId and items", index.get("rulesetId", "").startswith("stellaris-pc-") and len(files) > 10000, len(files))
    check("assets index: every item has a category and a size", all("category" in i and i.get("w") for i in index["items"]))
    keyed = [i for i in index["items"] if i.get("sprites")]
    keys = [k for i in keyed for k in i["sprites"]]
    odd = [k for k in keys if not k.lower().startswith("gfx_")]  # a few game sprites have no GFX_ prefix (button_left, cursor…)
    check("assets index: sprite keys (GFX_… but for a few game sprites)", len(keyed) > 5000 and len(odd) < len(keys) / 100, (len(keyed), odd[:5]))
    check("assets index: game names", sum(1 for i in index["items"] if i.get("name")) > 2000)
    folders = {f.split("/", 1)[0] for f in files if "/" in f}
    used = site_paths(folders)
    missing = sorted(p for p in used if p not in files)
    check("assets index: the site's scripts name StellarisAssets images", len(used) > 1000, len(used))
    check("assets index: every image the site's scripts name is in index.json", not missing,
          [f"{p} ({used[p]})" for p in missing[:10]])
    with open(os.path.join(ASSETS_DIR, "app.js"), encoding="utf-8") as fh:
        app = fh.read()
    check("assets site: app.js reads index.json and searches sprite keys and names",
          "index.json" in app and "asset.sprites" in app and "asset.name" in app)
    await pagination_checks(t, len(files))


async def pagination_checks(t, total):
    """T2706: the site served from the local StellarisAssets folder shows one page of 10/30/50/100 cards, requests
    only the images of that page, keeps page and size in the URL (size also remembered) and resets to page 1."""
    server = LocalServer(("127.0.0.1", 0), partial(QuietHandler, directory=ASSETS_DIR))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/index.html" % server.server_address[1]
    ctx = await t.browser.new_context(locale="en-US")
    await ctx.route("https://**/*", lambda r: r.abort())
    pg = await ctx.new_page()
    requested = []
    pg.on("request", lambda r: requested.append(r.url) if r.url.lower().endswith(".png") and "/index.html" not in r.url else None)

    async def state():
        await pg.wait_for_function("document.querySelectorAll('.asset-card').length > 0 || getComputedStyle(document.querySelector('#status')).display === 'block'")
        await pg.wait_for_timeout(150)
        return await pg.evaluate("""()=>({cards:[...document.querySelectorAll('.asset-card')].map(c=>c.dataset.file),
          imgs:[...document.querySelectorAll('img')].filter(i=>i.getAttribute('src')).map(i=>decodeURIComponent(new URL(i.src).pathname.slice(1))),
          url:location.search, size:document.querySelector('#page-size').value,
          page:document.querySelector('#pager-top .pager-input')?.value, pages:document.querySelector('#pager-top .pager-total')?.textContent,
          bottom:!document.querySelector('#pager-bottom').hidden, count:document.querySelector('#result-count').textContent})""")

    def png_paths():
        return {requests_path(u) for u in requested}

    await pg.goto(base)
    s = await state()
    check("assets site paging: first visit shows 30 cards (default size) with page controls at the top and bottom",
          len(s["cards"]) == 30 and s["size"] == "30" and s["page"] == "1" and s["bottom"]
          and s["pages"] == f"{-(-total // 30):,}" and "size=30" in s["url"] and "page=" not in s["url"], {k: s[k] for k in ("size", "page", "pages", "url", "count")})
    check("assets site paging: only the images of the current page have a src and are requested (the 'Ignis' favicon aside)",
          set(s["imgs"]) == set(s["cards"]) and png_paths() - {"Ignis Stellaris Contingency.png"} <= set(s["cards"]), sorted(png_paths() - set(s["cards"]))[:5])
    first = s["cards"]
    requested.clear()
    await pg.click("#pager-bottom [aria-label='Next page']")
    s = await state()
    check("assets site paging: Next shows page 2 with 30 other cards, page=2 in the URL, and requests only its images",
          s["page"] == "2" and "page=2" in s["url"] and len(s["cards"]) == 30 and not set(s["cards"]) & set(first)
          and png_paths() - {"Ignis Stellaris Contingency.png"} <= set(s["cards"]), (s["url"], len(png_paths())))
    await pg.select_option("#page-size", "10")
    s = await state()
    check("assets site paging: 10 per page keeps the first item of the page in view (page 4) and writes size=10",
          len(s["cards"]) == 10 and s["page"] == "4" and "size=10" in s["url"] and "page=4" in s["url"], s["url"])
    await pg.goto(base)
    s = await state()
    check("assets site paging: the chosen size is remembered on a new visit without size in the URL", s["size"] == "10" and len(s["cards"]) == 10, s["size"])
    await pg.fill("#pager-top .pager-input", "7")
    await pg.press("#pager-top .pager-input", "Enter")
    s = await state()
    page7 = s["page"]
    await pg.fill("#search", "Martial Alliance")
    s = await state()
    check("assets site paging: the search runs over the whole index and goes back to page 1",
          page7 == "7" and s["cards"] and "page=" not in s["url"] and "q=Martial+Alliance" in s["url"], (page7, s["url"], s["count"]))
    await pg.fill("#search", "")
    await pg.click("#pager-top [aria-label='Last page']")
    await pg.click(".folder-button[data-folder='event_pictures']")
    s = await state()
    check("assets site paging: a folder click goes back to page 1 and pages over that whole folder",
          "page=" not in s["url"] and "folder=event_pictures" in s["url"] and all(c.startswith("event_pictures/") for c in s["cards"])
          and int(s["pages"].replace(",", "")) > 1, (s["url"], s["pages"]))
    await pg.goto(base + "?folder=event_pictures&page=3&size=50")
    s = await state()
    check("assets site paging: a link with folder, page and size opens that page", s["page"] == "3" and s["size"] == "50" and len(s["cards"]) == 50, s["url"])
    await pg.goto(base + "?page=99999&size=100")
    s = await state()
    check("assets site paging: a page past the end shows the last page", s["page"] == s["pages"].replace(",", "") and 0 < len(s["cards"]) <= 100, (s["page"], s["pages"]))
    await ctx.close()
    server.shutdown()


def requests_path(url):
    from urllib.parse import urlparse, unquote
    return unquote(urlparse(url).path).lstrip("/")
