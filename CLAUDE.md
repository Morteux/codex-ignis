# Codex Ignis — rules for Claude

Project type: **web**. This file is the English version, for Claude, of `WORKFLOW.md` (the owner's copy, in Spanish). When a rule changes, change both files in the same commit.

## 1. Languages

- **Files the owner reads or edits are in Spanish:** `README.md`, `WORKFLOW.md`, `tasks.md`, `tasks-history.md`, `DECISIONS_TO_REVIEW.md`, the GDDs (`*_GDD.md`), `WIKI_URLS.md`, `principios_del_juego.md`. So is every line you add to them (tasks, `Prueba manual`, `❓ Bloqueada`, decisions). Until section 58 of `tasks.md` translates them, the GDDs and `tasks-history.md` are partly in English: write new text in Spanish anyway.
- **Files only Claude uses are in English:** this file, `.claude/auto-tasks.json`, technical documents (`GAME_FILES_EXTRACTOR.md`, `LOCALISATION_PLAN.md`, `ICONS.md`), code, comments, tests, generated reports and commit messages.
- File and folder names, ids, keys and commit scopes are in English, whatever the language of the content.
- A new file: Spanish if the owner has to read or edit it, English otherwise.
- The site's own texts follow §8, not this rule.

## 2. Sources of truth

- **A GDD per tool** holds its design rules and the decisions the owner accepted: `PLANET_SIM_GDD.md` (Architect, the planet simulator), `TECH_TREE_GDD.md`, `TESTELLARIS_GDD.md`; Shipyard gets its own (T5001). Read only the sections you need (they are large). Design decisions you take go to the GDD.
- Technical documents: `GAME_FILES_EXTRACTOR.md` (extractor), `LOCALISATION_PLAN.md` (languages), `ICONS.md` (icons).
- A new tool starts with a design task that writes its GDD; the code comes after.
- Owner decisions are quoted with their date: `(dueño, 2026-12-05)`.
- **`DECISIONS_TO_REVIEW.md`** lists only what needs the owner: a choice of theirs, data only they have, or something to check in game. One short entry in its group, with the task id. Never what a GDD already says, values from the game files or technical details. When the owner answers, the answer moves to the GDD and the entry is deleted.
- **Rule #1:** never invent figures, rules or names. Missing data → block the task (§3).

## 3. Task list (`tasks.md`)

```markdown
> Progreso: **0 / 3 tareas (0%)**

## 56 · Título de la sección (dueño, 2026-12-05)
- [ ] **T5601** Qué hacer, en una línea autocontenida
  - Modelo: sonnet
  - Nota: detalles y respuestas del dueño
  - ❓ Bloqueada: la pregunta concreta para el dueño
  - Prueba manual: qué abrir y qué debería verse
```

- Id `T<section><step>`, two digits each (T5601 = section 56, step 1). No other alias.
- `Modelo:`, `❓ Bloqueada:`, `Prueba manual:` and the `Progreso` header are read by the automatic loop: keep them exactly so.
- File order is run order. Depending on an earlier task of the file never blocks; block only what needs the owner.
- A final check section, when there is one, goes last.
- New work you find → a new task with the next free id in the section it belongs to, and update the progress header. Add `  - Modelo: sonnet` when it needs no Opus (translating or reviewing text, data or documents without code).
- In interactive sessions, move fully finished sections to `tasks-history.md`.

## 4. Each task

1. **Do it** as the task, its notes and the GDD say. Missing content (texts, data) → a draft marked as a proposal.
2. **Check it.** If code or data changed: `node --check <file>` on every JS file you touched, then `BLOCK_REMOTE=1 python tests/policies-smoke.py` (or `python3`) from the root, fixing failures until there are none. New features add their checks to `tests/smoke/<area>.py`. Documentation-only tasks need no tests.
3. **Keep the documents right:** design decisions → GDD; questions for the owner → `DECISIONS_TO_REVIEW.md`; structure, files or test coverage changed → `README.md`.
4. **Mark it** `[x]`, update `Progreso` and add `  - Prueba manual: <what to open and what should be seen, one or two sentences in Spanish>`.
5. **Commit and push** (§5).
6. **Cannot be done** (owner's decision, final art, accounts, payments) → do not mark it; add `  - ❓ Bloqueada: <concrete question>` and go on with the next task.

## 5. Commits

- Conventional Commits in English: `type(scope): summary`, imperative, lower case, at most 72 characters.
- Types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `style`, `chore`.
- Scopes, one per commit:
  - tools: `wiki` (also the articles of `js/content.js`), `bingo`, `architect` (planet simulator), `shipyard`, `tech-tree`, `testellaris` (also `api/`);
  - shared: `site` (page shell, header and footer, legal and 404 pages, shared CSS, Vercel config), `i18n`, `extract` (`tools/extract/`, `data/generated/`), `tests` (shared test tooling only), `tasks` (`tasks.md`, `tasks-history.md`, `DECISIONS_TO_REVIEW.md`), `workflow` (`CLAUDE.md`, `WORKFLOW.md`, `.claude/`), `readme`.
  - Old scopes no longer used: `sim`, `simulator`, `sim-data`, `planet-sim` → `architect`; `content` → `wiki`; `ship-designer` → `shipyard`; `data` → the tool's scope or `extract`.
- **Task id:** in the body, as the trailer `Task: T5601` (one line per task when a commit closes several), never in the subject. Commits with no task (planning, documents) carry no `Task:` line.
- Last line of every commit: `Co-Authored-By: Claude <noreply@anthropic.com>` (the same in the loop and in interactive sessions).
- One commit per task: join two small tasks that touch the same thing, split a very large one.
- **Push right after every commit.** If the remote has new commits, `git pull --rebase` and push again. Never force. If the push fails, leave the commit local and say so.

## 6. Branches and delivery

- Work on `main`: no branches, no pull requests, no tags.
- **Delivery is the release to production, and it is a push to `main`:** Vercel deploys every push automatically. So every push is a release: never push a commit whose checks fail.
- No build step: static site with ES modules. `.vercelignore` keeps `tools/`, `tests/` and Python out of the deploy. The only server code is `api/hall-of-fame.js`, which needs `MONGODB_URI` in the Vercel project, never in the repository.

## 7. Automatic loop (`auto-tasks`)

- Settings in `.claude/auto-tasks.json`; it reads this file like any session.
- One section per terminal; open the next one only when the previous one has finished. Never two sections at once (they share one checkout).
- While it runs, do not edit, commit or switch branches in the project.

## 8. Codex Ignis

- **Game data:** Stellaris 4.6.0 (`stellaris-pc-4.6.0`, owner 2026-11-28, T2526), installed in `D:/Program Files (x86)/Steam/steamapps/common/Stellaris`: read it with the extractor (section 25 in `tasks-history.md`), never modify it. The 4.5.4 data already generated (`data/generated/stellaris-pc-4.5.4/`, its tech tree and Testellaris bank) stays as the previous version. The Architect GDD says which of its data sets still come from the 4.5.2 wiki (T2523).
- **Sources:** the game files win over the wiki, without asking. The wiki is only a source of Testellaris questions (sections 44 and 52), checked against the game files.
- **Site texts:** new interface texts get es/en/jp keys in `js/i18n-<area>.js`; on the pages with the ten game languages (Architect, tech tree) also the other seven in `js/ui-texts/<code>.js`, as drafts (`LOCALISATION_PLAN.md` §4–5). Game names are the official ones (`js/game-names/`), never translated by hand. Wiki articles: Spanish first; en/jp are human translations.
- **StellarisAssets** is another git repository in `C:/Users/ignis/OneDrive/Documentos/StellarisAssets` (served at `STELLARIS_ASSETS_BASE`): exported icons go there, in the folder that type already uses. Commit and push there with `git -C "C:/Users/ignis/OneDrive/Documentos/StellarisAssets"` as in this repository, then regenerate `StellarisAssetsFileTree.txt` here.
