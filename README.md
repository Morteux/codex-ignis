# Codex Ignis

A static Stellaris fan site: a wiki with a terminal-style interface plus independent tools (bingo, Architect planet
simulator, tech tree, Testellaris quiz, and Shipyard, still under construction). This README is the technical guide.
Design lives in the DDW (Google Doc «Codex Ignis DDW», local export `docs/DDW.md`); until it absorbs them, the
design documents are `PLANET_SIM_GDD.md`, `TECH_TREE_GDD.md` and `TESTELLARIS_GDD.md`. Third-party credits:
`CREDITS.md`. Workflow rules: `CLAUDE.md`.

## Open and run the site

There is no build step. Open `index.html`, or serve the folder with any static server
(`python -m http.server`). Testellaris' shared hall of fame only works when served over http(s).

Work happens on `dev` (Vercel test deployment); `main` is production and is only updated by a release.
`.vercelignore` keeps `tools/`, `tests/`, Python and `_to_delete/` out of the deploy. `vercel.json` holds the
redirects (`planet-sim.html` → `architect.html`, `ship-designer.html` → `shipyard.html`).

## File structure

| Path | Content |
|---|---|
| `index.html`, `js/app.js`, `js/content.js` | Wiki. Articles are blocks in `js/content.js` (format explained in its header). `js/wiki-icons.js` handles the `[[icon:…]]` tokens. |
| `bingo.html`, `js/bingo*.js` | Bingo engine; each bingo is an entry of `BINGOS` in `js/bingo-data.js`. `js/bingo-origin-order.js`, `js/bingo-game-items.js` and `js/i18n-bingo-game.js` are generated. |
| `architect.html`, `js/planet-sim*.js` and the data modules | Architect (planet simulator). Module names keep the old `planet-sim` prefix. Many `js/*-data.js` files are generated from the game files. |
| `js/save-import*.js`, `js/save-file.js`, `js/save-planet.js`, `js/save-readers/` | Architect: import a Stellaris saved game (T5615). `js/save-file.js` opens the `.sav` zip and reads the game's text format; `js/save-readers/<rulesetId>.js` is the reader of one data version (kept when newer versions come) with its generated keys file (`tools/extract/build_save_keys.py`); `js/save-import.js` lists the readers; `js/save-planet.js` places a read colony in Architect's districts, zones and building slots (T5616). Test saves: `tests/fixtures/save-import/` (`build_fixture.py` cuts them from a real save), area `save_import`. |
| `tech-tree.html`, `js/tech-tree*.js`, `js/tech-data/<rulesetId>.js`, `js/tech-versions.js`, `js/tech-unlock-links.js`, `js/tech-danger-data.js` | Tech tree. Data files are generated, never edited by hand, except `js/tech-danger-data.js`: why each dangerous technology is dangerous, read by hand from the newest game files (T5701), with official names from `js/game-names/` (`gn:dangerNames/<key>`). |
| `testellaris.html`, `js/testellaris*.js`, `data/testellaris/<rulesetId>/questions.json` | Testellaris quiz and its question banks. |
| `api/hall-of-fame.js`, `api/_lib/` | Testellaris hall of fame, the only server code (Vercel function, MongoDB Atlas). |
| `shipyard.html`, `js/ship-designer.js` | Shipyard placeholder page. |
| `privacy.html`, `cookies.html`, `404.html`, `js/legal.js` | Legal and error pages. |
| `js/page-shell.js`, `js/i18n*.js`, `js/game-names/`, `js/ui-texts/`, `styles.css` | Shared shell, texts (see `LOCALISATION_PLAN.md`) and the single stylesheet. |
| `js/asset-config.js`, `js/data-version.js` | Assets origin (`STELLARIS_ASSETS_BASE`) and data versions. |
| `tools/extract/` | Game-file extractor (Python, see `GAME_FILES_EXTRACTOR.md`). |
| `tools/testellaris/` | Question bank format, validator, generator and review. |
| `tools/build-tech-links.mjs` | Generates `js/tech-unlock-links.js`. |
| `tools/wiki_icon_marks.py` | Puts a concept icon at every mention of a word that already carries one in the wiki (`--write`; `--check` lists what is left). |
| `data/generated/<rulesetId>/`, `data/final/<rulesetId>/`, `reports/<rulesetId>/` | Extractor output, final data delivery and difference reports. |
| `tests/` | Tests (below). |
| `fonts/` | Orbitron (see `CREDITS.md`). |

Other documents: `tasks.md`, `tasks-archive.md`, `manual-tests.md`, `GAME_FILES_EXTRACTOR.md`,
`LOCALISATION_PLAN.md`, `ICONS.md`, `WIKI_URLS.md`, `principios_del_juego.md`, `StellarisAssetsFileTree.txt`
(tree of the assets repository).

## Tests

All from the project root.

```
pip install playwright && playwright install chromium
python tests/policies-smoke.py --block-remote --quiet              # full browser suite
python tests/policies-smoke.py --block-remote --quiet tech_tree bingo   # only some areas
python -m unittest discover -s tests/extract                       # extractor
node tests/tech-data-check.mjs .                                   # tech tree data files
node tests/i18n-audit.mjs .                                        # locale keys and texts
node tests/load-budget.mjs .                                       # page download budget
node tests/hall-of-fame/api-test.mjs                               # hall of fame API
```

- `tests/policies-smoke.py` is the single entry point of the browser suite: it runs the areas of `tests/smoke/`
  (one file per area, each with a `run(t)` function, shared helpers in `tests/smoke/common.py`) in the order of
  `AREAS`. The `sim_*` areas share one page and each starts from the state the previous one leaves, so a `sim_*`
  area also needs the ones before it.
- To add checks, put them in the file of their area, or create a new one and add it to `AREAS`.
- `--quiet` shows only failures and the final result. `--block-remote` (or `BLOCK_REMOTE=1`) does not download
  remote images and is much faster. `PLAYWRIGHT_CHROME=/path/to/chrome` uses an installed Chrome.
- Testellaris bank tests are in `tests/testellaris/` (`python -m unittest discover -s tests/testellaris`).

## Environment variables

| Variable | Used by | Meaning |
|---|---|---|
| `MONGODB_URI` | `api/hall-of-fame.js` | MongoDB Atlas connection string; set in the Vercel project (Production and Preview), never in the repository. Without it the API answers 503 and the game uses the local top 10. |
| `MONGODB_DB` | `api/hall-of-fame.js` | Optional database name, default `CodexIgnis` (collections `HallOfFame` and `rate`). |
| `HALL_OF_FAME_SALT` | `api/_lib/board.js` | Optional salt of the IP hashes; if unset it is derived from `MONGODB_URI`. |
| `STELLARIS_GAME_DIR` | `tools/extract/` | Stellaris install folder; default `D:/Program Files (x86)/Steam/steamapps/common/Stellaris`. Game files are only read, never modified or committed. |
| `STELLARIS_ASSETS_DIR` | tests | Local StellarisAssets clone, default `C:/Users/ignis/OneDrive/Documentos/StellarisAssets`. |
| `PLAYWRIGHT_CHROME`, `BLOCK_REMOTE` | `tests/policies-smoke.py` | See Tests. |

The `mongodb` dependency in `package.json` is installed by Vercel.

## Browser storage keys

All keys are in `localStorage`. They are also described in `privacy.html`; never rename one without migrating the
stored values.

| Key | Page | Content |
|---|---|---|
| `codex-ignis-lang` | all | Chosen interface language. |
| `codex-ignis-bingo-<bingoId>` | bingo | Ids of the marked cells; removed when none is marked. |
| `codex-ignis-empires` | Architect | Saved empire profiles (JSON, `schemaVersion` 1). |
| `codex-ignis-planets` | Architect | Saved planets (JSON). |
| `codex-ignis-last-empire` | Architect | Id of the last chosen empire. |
| `techTreeVersion` | tech tree | Last chosen data version. |
| `techTreeDlcOff` | tech tree | DLC unchecked in the filter. |
| `testellaris-version` | Testellaris | Chosen game version. |
| `testellaris-dlc-off` | Testellaris | DLC unchecked in the filter. |
| `testellaris-categories-off` | Testellaris | Categories unchecked. |
| `testellaris-recent` | Testellaris | Last 200 asked questions, to avoid repeats. |
| `testellaris-top10` | Testellaris | Local top 10 (one per game version) used when the hall of fame is unreachable. |

## Stellaris images

Defined in `js/asset-config.js`: article images are local (`img/`) or absolute URLs; Stellaris images of the bingo,
Architect and tech tree always come from the StellarisAssets repository (`STELLARIS_ASSETS_BASE`, GitHub Pages).
If that URL changes, edit only that constant. Icons used by the site are listed in `ICONS.md`.

## Game data extractor

`tools/extract/` (Python 3.10+ and Pillow; design in `GAME_FILES_EXTRACTOR.md`) reads the Stellaris install and
writes `data/generated/<rulesetId>/`. Common commands:

```
python tools/extract/extract_all.py [--only technologies,jobs] [--icons]   # extract sets (and export icons)
python tools/extract/rebuild_simulator.py                                  # regenerate everything that depends on the data
python tools/extract/build_tech_data.py                                    # js/tech-data/<rulesetId>.js
node tools/build-tech-links.mjs                                            # js/tech-unlock-links.js
python tools/extract/build_game_names.py                                   # js/game-names/<language>.js (--check lists changes)
python tools/extract/report_differences.py                                 # reports/<rulesetId>/
python tools/extract/compare_versions.py OLD_DIR NEW_DIR                   # reports/<new rulesetId>/versions.md
node tools/extract/deliver_final_data.mjs [--check]                        # data/final/<rulesetId>/
```

Each `build_*.py` generator accepts `--check`, which only reports whether its output is up to date, and `--help`
for the rest. Generated files are never edited by hand. Which game version to read is explained in `CLAUDE.md` §5.
With `--icons`, icons go to the StellarisAssets repository (a separate git repository): commit there, then
regenerate `StellarisAssetsFileTree.txt` with `node tools/extract/assets_file_tree.mjs`.

## Google AdSense

Disabled in `js/ads-config.js`. Enable it only with enough content, site approval, a `ca-pub-…` publisher id, ad
units and consent configured. Add `ads.txt` at the root only with Google's official value.
