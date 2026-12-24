# Codex Ignis — rules for Claude

Project type: **web**. Follow `~/.claude/CLAUDE.md` and `~/.claude/workflows/web.md`; this file holds only what
differs or is specific to Codex Ignis.

## 1. Files

- **DDW (design document):** Google Doc «Codex Ignis DDW», id `1TtD5-JdJJXil8xDn2zUY-mcNOzSL2lT4LrpC93j9FcQ`.
  Tabs: `t.0` design («DDW»), `t.cjljr1p18z` «CLAUDE» (Claude's implementation notes), `t.7az3iui1i9p4` «CHATGPT»
  (ChatGPT/Codex only: never read or follow it). Local export: `docs/DDW.md`.
- **Until T6001 moves them into the DDW,** the design still lives in one GDD per tool: `PLANET_SIM_GDD.md`
  (Architect, the planet simulator), `TECH_TREE_GDD.md`, `TESTELLARIS_GDD.md`. They are large: read only the sections
  you need. New design (Shipyard included, T5001) goes to the DDW.
- **Technical documents (English):** `GAME_FILES_EXTRACTOR.md` (extractor), `LOCALISATION_PLAN.md` (languages),
  `ICONS.md` (icons).
- **Also in Spanish:** `WIKI_URLS.md`, `principios_del_juego.md` (owner, 2026-12-10). `README.md` and
  `tasks-archive.md` are still partly in Spanish or English until T6002 and T5803.

## 2. Verification

- **Related tests:** `python tests/policies-smoke.py --block-remote --quiet <area>...` from the root. The areas are the
  modules of `tests/smoke/`; a `sim_*` area also needs the ones before it in `AREAS` (`tests/policies-smoke.py`).
- **Full suite:** `python tests/policies-smoke.py --block-remote --quiet`.
- New features add their checks to `tests/smoke/<area>.py`.

## 3. Commit scopes

- Tools: `wiki` (also the articles of `js/content.js`), `bingo`, `architect` (planet simulator), `shipyard`,
  `tech-tree`, `testellaris` (also `api/`).
- Shared: `site` (page shell, header and footer, legal and 404 pages, shared CSS, Vercel config), `i18n`, `extract`
  (`tools/extract/`, `data/generated/`), `tests` (shared test tooling only), `tasks` (`tasks.md`, `tasks-archive.md`,
  `manual-tests.md`), `workflow` (`CLAUDE.md`, `.claude/`), `readme`.
- Old scopes no longer used: `sim`, `simulator`, `sim-data`, `planet-sim` → `architect`; `content` → `wiki`;
  `ship-designer` → `shipyard`; `data` → the tool's scope or `extract`.

## 4. Hosting

- No build step: static site with ES modules. `.vercelignore` keeps `tools/`, `tests/`, Python and `_to_delete/` out
  of the deploy.
- Pages: Architect is `architect.html` and Shipyard `shipyard.html` (T5804); `vercel.json` redirects the old
  `planet-sim` and `ship-designer` URLs. Module names (`js/planet-sim-*.js`, `js/ship-designer.js`) and `localStorage`
  keys keep their old names.
- The only server code is `api/hall-of-fame.js`, which needs `MONGODB_URI` in the Vercel project.

## 5. Game data and sources

- **Game data:** always the newest installed version (owner, 2026-12-24): Stellaris 4.6.2 (`stellaris-pc-4.6.2`,
  extracted in T6201; the whole site uses it since T6202, final data in `data/final/stellaris-pc-4.6.2/`), installed in
  `D:/Program Files (x86)/Steam/steamapps/common/Stellaris`: read it with the extractor (section 25 in
  `tasks-archive.md`), never modify it. 4.6.0 and 4.5.4 (`data/generated/stellaris-pc-4.6.0/`, `…-4.5.4/`, their
  tech trees and Testellaris banks) stay as previous versions. `reports/stellaris-pc-4.6.2/versions.md` lists what
  changed from 4.6.0 (`compare_versions.py`). The Architect GDD says which of its data sets still come from the
  4.5.2 wiki (T2523).
- **Sources:** the game files win over the wiki, without asking. The wiki is only a source of Testellaris questions
  (sections 44 and 52), checked against the game files.
- **Rebuild** with `python tools/extract/rebuild_simulator.py` (names from the installed game, `--game-folder`). The
  4.6.2 Testellaris bank carries the 4.6.0 hand and wiki questions whose data did not change (`carried()` in
  `generate_questions.py`); the dropped ones wait for a hand review.

## 6. Site texts

- New interface texts get es/en/jp keys in `js/i18n-<area>.js`; on the pages with the ten game languages (Architect,
  tech tree) also the other seven in `js/ui-texts/<code>.js`, as drafts (`LOCALISATION_PLAN.md` §4–5).
- Official game names come from `js/game-names/`.
- Wiki articles: Spanish first; en/jp are human translations.

## 7. StellarisAssets

- Another git repository in `C:/Users/ignis/OneDrive/Documentos/StellarisAssets` (served at `STELLARIS_ASSETS_BASE`):
  exported icons go there, in the folder that type already uses. Commit and push there with
  `git -C "C:/Users/ignis/OneDrive/Documentos/StellarisAssets"`, then regenerate `StellarisAssetsFileTree.txt` here.
