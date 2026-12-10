# Codex Ignis — rules for Claude

Project type: **web**. Follow `~/.claude/CLAUDE.md` and `~/.claude/workflows/web.md`; this file holds only what
differs or is specific to Codex Ignis.

## 1. Files

- **Design documents:** one GDD per tool: `PLANET_SIM_GDD.md` (Architect, the planet simulator), `TECH_TREE_GDD.md`,
  `TESTELLARIS_GDD.md`; Shipyard gets its own (T5001). They are large: read only the sections you need. Renaming them
  to the `*_SPEC.md` convention of `web.md` is task T6001; until then they keep the `_GDD` name.
- **Technical documents (English):** `GAME_FILES_EXTRACTOR.md` (extractor), `LOCALISATION_PLAN.md` (languages),
  `ICONS.md` (icons).
- **Also in Spanish:** `WIKI_URLS.md`, `principios_del_juego.md`. Until section 58 of `tasks.md` translates them, the
  GDDs and `tasks-archive.md` are partly in English: write new text in Spanish anyway.

## 2. Verification

- If code or data changed: `node --check <file>` on every JS file you touched, then
  `BLOCK_REMOTE=1 python tests/policies-smoke.py` (or `python3`) from the root, until nothing fails.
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
- The only server code is `api/hall-of-fame.js`, which needs `MONGODB_URI` in the Vercel project.

## 5. Game data and sources

- **Game data:** Stellaris 4.6.0 (`stellaris-pc-4.6.0`, owner 2026-11-28, T2526), installed in
  `D:/Program Files (x86)/Steam/steamapps/common/Stellaris`: read it with the extractor (section 25 in
  `tasks-archive.md`), never modify it. The 4.5.4 data already generated (`data/generated/stellaris-pc-4.5.4/`, its
  tech tree and Testellaris bank) stays as the previous version. The Architect GDD says which of its data sets still
  come from the 4.5.2 wiki (T2523).
- **Sources:** the game files win over the wiki, without asking. The wiki is only a source of Testellaris questions
  (sections 44 and 52), checked against the game files.

## 6. Site texts

- New interface texts get es/en/jp keys in `js/i18n-<area>.js`; on the pages with the ten game languages (Architect,
  tech tree) also the other seven in `js/ui-texts/<code>.js`, as drafts (`LOCALISATION_PLAN.md` §4–5).
- Official game names come from `js/game-names/`.
- Wiki articles: Spanish first; en/jp are human translations.

## 7. StellarisAssets

- Another git repository in `C:/Users/ignis/OneDrive/Documentos/StellarisAssets` (served at `STELLARIS_ASSETS_BASE`):
  exported icons go there, in the folder that type already uses. Commit and push there with
  `git -C "C:/Users/ignis/OneDrive/Documentos/StellarisAssets"`, then regenerate `StellarisAssetsFileTree.txt` here.
