# GDD: Testellaris (Codex Ignis — `testellaris.html`)

Design rules of Testellaris, the Stellaris quiz game of Codex Ignis. Pending work lives in `tasks.md` (sections 40–43); finished tasks are in git. Everything written here is accepted by the owner (2026-12-04).

- **Ruleset:** Stellaris PC 4.5.4 "Cygnus" (`stellaris-pc-4.5.4`), read from the installed game files with the extractor (`GAME_FILES_EXTRACTOR.md`).
- **Owner decisions (2026-11-22):** consecutive questions of increasing difficulty by tiers, 3 lives, lifelines (50 % and others), a shared top 10 "hall of fame" without accounts (MongoDB Atlas behind a Vercel function), questions in es/en/jp tagged with tier and DLC and citing their source, game names in the questions with the **official es/en/jp names of the game localisation** (only Testellaris; the rest of the site keeps English until P15).
- **Rule #1 (as in the simulator and the tech tree):** never invent facts, numbers or names. Every question comes from the extractor output (§5); a fact that cannot be traced to a game file and key is not a question.
- **Status:** design (T4001). Question bank: section 41; page: section 42 (done: `testellaris.html`, `js/testellaris*.js`; the top 10 is local until the backend is connected, T4303); hall of fame backend: section 43.

## 1. Goal

A short, replayable quiz for people who know Stellaris: answer questions that get harder as you go, keep your lives, use each lifeline at the right moment and try to enter the shared hall of fame. Each question teaches something: after the game, every failed question shows its correct answer, a short explanation and its source.

## 2. Principles

- **Data-driven and versioned:** the question bank is data (`data/testellaris/<rulesetId>/questions.json`), never written inside the game logic. A new game version gets a new bank, generated again (T4111) and reviewed (T4109); the old one is kept.
- **Honest:** a question whose answer depends on things the extractor does not read (scripted effects, event chains, values computed in game) is not asked.
- **No build step**, ES modules, the shared page shell (`js/page-shell.js`) and the terminal look of the rest of the site.
- **Accessible:** keyboard (keys 1–4 or A–D for the answers, Tab and Enter for the rest), screen reader announcements of the result of each answer and of the lives left, contrast as the rest of the site, and **no time limit** (§3.6).
- **Testable:** every page task ends with browser checks in `tests/smoke/` (T4207), the bank has its own validator (T4101) and the API a local mock (T4301).

## 3. Rules

### 3.1 Tiers

Five tiers, from facts every player meets in their first games to the ones only found reading the game files. The names are drafts for the interface (`js/i18n-testellaris.js`):

| Tier | Name (en, draft) | What it asks (rules for the generator, T4111) |
| --- | --- | --- |
| 1 | Primitive | Base game, playable, shown at empire creation or in the first hours: names and icons of ethics, base authorities, common origins and civics, resources, basic districts and buildings, tier 0–1 technologies. |
| 2 | Spacefaring | Requirements and relations of tier 1 facts: which ethics a civic needs, which authority an origin excludes, what a technology unlocks, which job a building gives; tier 2 technologies; DLC content that is common in play. |
| 3 | Galactic Power | Less common content: corporate, hive and machine civics, ascension variants of authorities, planet classes and modifiers, designations, edicts and policies; tier 3 technologies; prerequisites of a technology. |
| 4 | Ascended | Numbers: base costs, upkeep, modifier values, job outputs, technology cost and tier of rare technologies; requirements combining two conditions. |
| 5 | Fallen Empire | Obscure facts: non-playable or event items, dangerous and rare technologies, exact values of rare items, description texts ("which item has this description?"). |

The generator gives the tier by rule (set, field and how rare the item is: `playable`, rare/dangerous flags, DLC, technology tier); a hand-written question gives it by the same table. T4109 checks the balance per tier.

**Generator rules (T4111, `tools/testellaris/generate_questions.py`).** The tier of a question is the higher of the minimum of its template and the obscurity of its item:

- Obscurity of a technology: dangerous or event → 5, rare → 4, otherwise tier 0–1 → 1, tier 2 → 2, tier 3–5 → 3. Of a civic or origin: needs gestalt consciousness or the corporate authority → 3, has a DLC → 2, otherwise 1. A building question takes its template minimum; "which technology a building requires" takes the obscurity of that technology when it is higher.
- Templates and their minimum tier: tier of a technology (1), opposite of an ethic (1), which DLC adds an origin (2), which ethic meets a civic's requirement (2), which ethic a civic excludes (2), which technology a building requires (2), which job a building provides (2), prerequisite of a technology (3), what a building upgrades into (3), which DLC adds a civic (3), base cost of a technology (4).
- Exception to "numbers are tier 4" (T4407): the numbers a player reads in the first game are tier 1 — the base output and base upkeep of the basic jobs and the base cost and upkeep of a few first-game buildings (hand-picked lists of `q_economy.py`, base game only, an item with a single resource in that field, so no resource name is needed).
- At most 40 questions per template and tier (chosen by a hash of the id, so a new run keeps the same ones), so that no template fills a tier.
- Not asked: items whose name is missing in a language, repeated inside its set or holds formatting codes; repeatable technologies; non-playable civics and authorities; items whose conditions use a `has_<x>_dlc` trigger unknown to the game's `common/scripted_triggers` (since T2527 every trigger that checks a DLC, such as `has_lithoids = yes`, is read through `scripted_triggers` of `dlc.json`, its negations and alternatives kept); a building whose technology has the same name; ethics excluded or required only through nested conditions. Wrong answers are of the same kind and checkably wrong from the same data: never an ancestor or descendant of the technology asked, never a job the building gives under a condition, never an ethic that the civic's allowed authorities would exclude anyway.
- The `dlc` of a question is the item's DLC list without the DLCs it only names negated (`NOT = { host_has_dlc = "Megacorp" }` is the non-Megacorp variant), plus the DLC of the second item of the question (the technology of a building…). DLC names are the game's (`dlc.json`), the same in every language.

### 3.2 How the game advances

- A game starts at tier 1. After **5 correct answers in the current tier** the game moves up one tier; wrong answers do not count towards that.
- Tier 5 has no ceiling: the game stays there until the lives run out or no question is left.
- Each question is drawn at random from the unasked questions of the current tier that pass the DLC filter (§4) and the chosen categories (§5.4); the **category is drawn first, evenly among the chosen categories that still have a question in the tier**, then a question of that category, so a big category does not take over the game while the bank is not balanced (owner, T4403; kept after the balance, where it changes little); a question is never repeated in the same game. The ids of the last 200 questions asked are kept in `localStorage` and avoided while others remain, so that consecutive games do not repeat the same questions.
- If the current tier runs out, the next question comes from the next tier up; if all the tiers from the current one up run out, the game ends as a **completed game** (§3.5).
- The four answers are shuffled every time a question is shown.

### 3.3 Lives

- 3 lives (owner). A wrong answer costs one life and shows the correct answer before the next question (with the short explanation).
- No way to win lives back: it keeps scores comparable and the plausibility check simple (§7.3).

### 3.4 Lifelines

Each lifeline can be used **once per game**, only before answering, and only one per question. Owner, T4502: **four lifelines, one per category** (§5.4), each shown in its category colour with the icon of the technology (or, for Unity, the tradition) it is named after; the names are the official ones of the game localisation (es / en / jp), the icons the game's (StellarisAssets):

| Lifeline | Category | Name (game key) | Icon | Effect |
| --- | --- | --- | --- | --- |
| 50 % | Engineering | Fracturador de mundo / World Cracker / 惑星破砕砲 (`PLANET_KILLER_CRACKER`, the colossus weapon of `tech_colossus`) | `technologies/tech_colossus.png` | Removes two wrong answers (owner); the question is worth half. |
| Skip | Society | Administración galáctica / Galactic Administration / 銀河規模の行政機構 (`tech_galactic_administration`) | `technologies/tech_galactic_administration.png` | Replaces the question with another unasked one of the same tier; it counts neither as correct nor as wrong. |
| Second chance | Physics | Deflectores / Deflectors / デフレクター (`tech_shields_1`) | `technologies/tech_shields_1.png` | After a wrong answer, that answer is crossed out and the player picks again without losing a life; a second wrong answer costs the life as usual. It is activated before answering. |
| Recycle | Unity | Reciclaje mejorado / Enhanced Recycling / 再利用強化 (`tr_adaptability_recycling`, Adaptability tradition) | `traditions/tr_adaptability_recycling.png` | Gives back one of the other three lifelines already spent, at random; disabled while none is spent; it cannot give itself back. It acts on the lifelines, not on the question, so it can be used on a question where another lifeline was already used (that one still cannot be used twice on the same question). |

The game technologies match the categories: `tech_colossus` is an engineering technology, `tech_galactic_administration` a society one and `tech_shields_1` a physics one (`technologies.json`, `area`), so the three former lifelines keep their effect and only change their name. With Enhanced Recycling one of the other three can be used twice in a game: at most two World Cracker halves, or two Galactic Administration skips (never both), which the hall of fame plausibility check accepts (§7.3).

Rejected for now: "ask the audience" or "ask a friend" (there are no real answer statistics and inventing them would break rule #1), a hint with the source file (it gives the answer away in most generated questions), an extra life (§3.3).

### 3.5 Scoring and end of game

- A correct answer is worth **100 × tier** points (100 at tier 1, 500 at tier 5). With 50 % on that question it is worth half. A skipped question gives 0.
- **Completed game** (no question left, §3.2): +250 points per life left.
- The game ends when the lives reach 0, when the bank is completed, or when the player chooses **Give up** (confirmation dialog of `js/confirm-dialog.js`); the score made so far counts in all three cases.
- End screen (T4204): score, tier reached, correct answers out of questions answered, lifelines used, and the failed questions with their correct answer, explanation and source.
- Ties in the top 10: higher tier reached, then fewer questions answered, then the earlier date.

### 3.6 Time

No timer: the game is about knowledge, not reading speed, and a timer would need a way to extend it for accessibility (WCAG 2.2.1). It also means a player can look answers up; the hall of fame accepts that (it is a fan game without prizes). Alternative for the owner: an optional timed mode with its own top 10.

## 4. DLC filter

- The start screen (T4201) lists the DLCs of `dlc.json` that are installed with the game and `affects_gameplay` (26 in 4.5.4: expansions, story packs and species packs; the portrait packs do not change any question), grouped by category in release order, as the DLC bingo. All are checked by default, with "All" and "None" buttons; the choice is remembered in `localStorage`.
- A question is asked only if **every** DLC of its `dlc` list is checked; questions without DLC (base game) are always in.
- The `dlc` names of a question are the ones the extractor writes for its item (`host_has_dlc` triggers, the same strings as `dlc.json`'s `name`), so the filter needs no mapping table. A question about a DLC item whose data carries no DLC trigger (for example a building only reachable through a DLC origin) takes the DLC of the item that unlocks it, written by the generator or by hand with its source.
- **Wiki questions** (§5.3) are tagged by hand with the same `dlc.json` names: the DLC of the item the fact is about when the extractor data has it (its `host_has_dlc`), otherwise the DLC the wiki article or section says the content needs ("Available only with the … DLC" notes, DLC icons in tables). A fact that needs two DLCs lists both; a base-game fact whose wiki section mentions no DLC has `[]`. When the wiki and the extractor data disagree on the DLC, the data wins.
- If the filter leaves fewer than 20 questions in a tier, the start screen warns that the game will finish early.
- One shared hall of fame for every filter; each entry stores how many DLCs were checked, shown next to the score.

## 5. Question format and sources

### 5.1 Format

One JSON record per question, inside a bank `{rulesetId, gameVersion, count, questions: [...]}`. The schema and its validator live in `tools/testellaris/question_bank.py` (T4101; tests in `tests/testellaris/`): every field below is required except `icon`, no other field is allowed, ids are unique, `tier` is 1–5, `topic` is one of the validator's `TOPICS`, `category` one of the four `CATEGORIES` (§5.4), every `dlc` name is a `name` of `dlc.json`, `source` has `file` and `key` (and optionally `loc`), or is a wiki source (`kind: "wiki"`, `article` and `section` of the local copy, optionally `file`/`key`/`loc`, only with the `wiki` template, §5.3), `text`, `explanation` and `answers` have es, en and jp, `answers` holds four distinct texts per language, `correct` is 0–3 and no text keeps a localisation code (`§`, `£`, `$var$`).

| Field | Content |
| --- | --- |
| `id` | Unique, stable across regenerations: `<topic>.<template, "hand" or "wiki">.<game id or slug>`, so the "recently asked" list (§3.2) and bug reports survive a new version. |
| `tier` | 1–5 (§3.1). |
| `topic` | One of the topics of section 41: `origins`, `civics`, `ethics`, `government`, `technology`, `planets`, `economy`, `policies`, `shroud`… |
| `category` | `engineering`, `physics`, `society` or `unity` (§5.4). |
| `dlc` | List of DLC names (§4); empty for the base game. |
| `source` | Game file and key (`common/governments/civics/00_civics.txt`, `civic_corvee_system`), plus the localisation key when the fact is a text. Wiki questions: `{"kind": "wiki", "article": "Ambition", "section": "Galactic Nemesis"}`, plus `file` and `key` (and `loc`) of the extractor data the fact was checked against, when it has it (§5.3). |
| `text`, `answers`, `explanation` | es/en/jp each: the question, its four answers and a one- or two-sentence explanation. |
| `correct` | Index of the correct answer in `answers` (the page shuffles them). |
| `icon` | Optional path of an icon in the assets repository (`STELLARIS_ASSETS_BASE`) shown with the question, when the question is about an item that has one and the icon does not give the answer away. |

### 5.2 Writing rules

- Four **distinct** answers, exactly one correct by the data. Wrong answers come from the same kind of item (other civics, other technologies, other values of the same field) and must be checkably wrong from the same data: no "trick" answers that are also partly true.
- Game names always with the official name of the game localisation in each language (extractor `localisation/`), never translated by hand. Texts around them are written in each language.
- No negative questions ("which is NOT…") unless the four answers are clear; no "all of the above".
- Numbers as the game shows them (percentages for multipliers: `0.15` → 15 %).
- Hand-written questions follow the same format and cite their source the same way; a question without a source fails the validator.
- Wiki questions are written **in our own words** in the three languages, never copied from the article: `review_bank.py` reports an English text, answer or explanation that repeats 8 or more words in a row of its article as copied and fails.

### 5.3 Sources

Owner's decision of 2026-11-26 (section 44) replaces the former rule "only the extractor output, never the wiki". Never memory.

- **Extractor output**: `data/generated/<rulesetId>/*.json` and its localisation, including the description texts. The generated questions (`generate_questions.py`) come only from here.
- **Community wiki**, written by players: the local copy in `C:/Users/ignis/OneDrive/Documentos/Codex Ignis Wiki` (`markdown/v4-5-2/<Article>.md`, version 4.5.2), for deeper questions than the numeric ones: lore, mechanics, events, crises, origins' stories, strategy, history of the game. Wiki questions are written by hand (template `wiki` in the id, kept by the generator like `hand`) and follow these rules:
  - **Citation**: `source.kind` is `wiki`, `source.article` the article (the file name without `.md`, which is the wiki page title) and `source.section` the heading of the section that holds the fact (the article title for its introduction). The validator checks both against the local copy when it exists; the page shows the source as in "Source on the page" below.
  - **Checked against the data**: a fact that is a number or a game name (a cost, a duration, a modifier, the name of a civic, event or trait) is checked against the 4.5.4 extractor data when the data has it; the question then also cites that `file` and `key` and uses the data's value and the official localised names (§5.2). If the data says something else, the data wins and the question is rewritten or dropped.
  - **Version**: the copy describes 4.5.2. Facts that changed after 4.5.2 (the 4.5.4 data differs, or the article marks them as changed in a later patch) are not used. Facts about the history of the game (which version or DLC added something) are fine when the article states them.
  - **Own words**: never copied text (§5.2). Doubtful facts stay as drafts in a blocked task (`❓ Bloqueada` in `tasks.md`) until the owner checks them.
  - **Counted apart**: `review_bank.py` reports the wiki questions on their own (per tier, per topic, with a DLC, checked against the data, per copy) besides the totals, in `review.json` under `wiki`.
  - **4.6 copy (T5202, owner 2026-12-04)**: a second copy in `markdown/v4-6/`, converted with `parser wiki` from the pages saved as `.mhtml` in `Codex Ignis Wiki/v4-6`. Its questions (`tools/testellaris/wiki_46.py`, only in the 4.6.0 bank) add `source.version: "4.6"`; a wiki source without `version` is from the 4.5.2 copy. The validator looks for the article and section in the copy the source names, and the page names that copy in the source sentence. Many of its articles are marked for 4.5 or older, so every fact is checked against the 4.6.0 data and left out when the data contradicts it. Combat came first (T5202); T5203 added the other articles the 4.5.2 copy lacks, each question in the topic closest to it.
- **Source on the page (owner, T4503):** after each answer and in the failed questions, a readable sentence and then, smaller on its own line, the exact detail:
  - game data: "Taken from the game files of Stellaris 4.5.4." / `File: common/deposits/12_wilderness_deposits.txt · key: d_wilderness_generator_2`;
  - wiki: "Taken from the Stellaris Wiki (4.5.2), article “<article>”." / `Section: <section>`;
  - wiki checked against the data (it also cites file and key): "Taken from the Stellaris Wiki (4.5.2), article “<article>”, and checked against the game files of Stellaris 4.5.4." / `Section: <section> · File: <file> · key: <key>`.
  The game version comes from the ruleset id of the bank, the wiki version is the one of the copy the question comes from (4.5.2, or `source.version`); es/en/jp in `js/i18n-testellaris.js` (`tqSourceGame`, `tqSourceWiki`, `tqSourceWikiChecked`, `tqSourceSection`, `tqSourceFile`).
- New topics need a new extractor first (T4110), added to `extract_all.py`.
- When the data and what the game shows might differ (values changed by scripted effects or by other modifiers), the question is not asked.

### 5.4 Categories (T4403)

Owner's decision of 2026-11-26: every question belongs to one thematic **category**, named after the research areas of the game plus unity, each with its colour (the tech tree tints for the first three; for unity, since the owner's decision of 2026-11-26, T4504, the light sky blue unity has in game instead of the earlier yellow). The unity colour is `#b2f8f7` (rgb 178, 248, 247): the 4.5.4 files declare no colour for the resource (neither `common/strategic_resources` nor the text colours of `interface/fonts.gfx`), so it is read from the pixels of the resource's own icon, `gfx/interface/icons/resources/unity.dds` (`GFX_resource_unity`, `interface/resources.gfx`): the light blue of its most opaque pixels (alpha 252–253 of 255). The names are the game's own (`physics`, `society`, `engineering` and `resourceUnity` of the official localisation: Física / 物理学, Sociedad / 社会学, Ingeniería / 工学, Unidad / 統合力).

| Category | Colour | What it asks |
| --- | --- | --- |
| Engineering | orange `#ff9a3d` | The numbers of the game: base costs and upkeep of buildings, districts and technologies, job outputs, technology tiers and research costs, ship component and megastructure figures, percentages of modifiers, policies and edicts. |
| Physics | blue `#4f8dff` | How the galaxy and its mechanics work: which technology unlocks what and prerequisite chains, planet classes and habitability, planetary features and blockers, anomalies, astral rifts and the Shroud as mechanics, combat, FTL and sensors, how crises play out. |
| Society | green `#4fd17a` | Species and how empires are built: species traits, ethics, authorities and governments, civics and origins (requirements and effects), factions, leaders and the council, pops, strata and living standards. |
| Unity | light sky blue `#b2f8f7` | The empire's identity and the story of the galaxy: traditions, ascension perks and ambitions, the lore of events, precursors, fallen empires, crises and the Shroud's entities, the stories of the origins, and the history of the game itself (DLCs and their content, from the wiki). |

- **Who gives it:** the topic gives the default (`question_bank.TOPIC_CATEGORY`: economy, policies, modifiers, ships and megastructures → engineering; technology, planets, shroud and astral → physics; origins, civics, ethics, government, leaders, species and subjects → society; traditions, crises, fallen empires, events and artifacts → unity). A generator template may override it (`generate_questions.TEMPLATE_CATEGORY`: tiers, costs, weights, durations and amounts → engineering; "which technology a building, holding or ambition needs" → physics; strata, living standards and the ethics, origins or authorities an edict or policy needs → society; "which DLC adds…", the content of a DLC and the Shroud patrons' gifts → unity). Hand-written and wiki questions carry their own (wiki origin stories, ambitions, Shroud patrons and community history → unity; numbers → engineering).
- **Balance rule (owner):** the four categories end with a roughly balanced number of questions, **overall and in every tier**: each category within **±20 % of the average of the four** in that scope (`review_bank.CATEGORY_TOLERANCE`). `review_bank.py` prints the category × tier table and flags every category outside the target, with how many questions it would still need to enter it **only adding questions** (one at a time to the smallest category of the scope until it is balanced; the needs of one scope assume the other categories stay as they are). The bank is balanced by adding questions to the thin categories (extractor data or wiki), never by deleting good ones from the big ones.
- **Page:** each question shows its category (name and colour) above the text and in the failed questions; the start screen lists the four categories with their colour, what they ask and how many questions each has with the current DLC filter, all checked by default and remembered in `localStorage` (`testellaris-categories-off`), with "All" and "None"; with none checked the game cannot start.

### 5.5 The 4.6.0 bank

Owner's decision of 2026-11-28 (T4103, T4107, T4108, T4110): the questions of the data sets extracted from 4.6.0 go in a new bank, `data/testellaris/stellaris-pc-4.6.0/questions.json`; the 4.5.4 bank stays as it is. `python tools/testellaris/generate_questions.py --data data/generated/stellaris-pc-4.6.0` builds it (T4110):

- **Every generator** of 4.5.4 (`TEMPLATES` and `MODULES`) runs on the 4.6.0 data, plus the modules of the data sets first extracted from 4.6.0 (`MODULES_460`): `q_leaders`, `q_traditions`, `q_relics` and the new topics of T4110, `q_species` (species traits: points, opposites, negative traits, organic or robotic, DLC, modifier amounts and the traits only gained during a game), `q_ships` (ship components: technology, upgrade, damage type, range, damage, power, armor / shield / hull; megastructures: technology, next stage, build days, cost, upkeep, modifier amounts), `q_crises` (crisis and ambition paths, named after their ascension perk: path of a menace perk or objective, level of a perk, currency of a path and how much each level needs; fallen empire ethics, civics and authority) and `q_events` (which choice an event offers, in which event a choice is made, which DLC adds an event; crisis files go to the topic `crises`, fallen empire files to `fallen_empires`). `generate_questions.RULESETS` names them.
- **Combat** (owner, 2026-12-04, section 52, T5201): the topic `combat` (`q_combat`, default category physics) asks how a battle works and which choice counters which, from the 4.6.0 data sets: weapon damage against shields, armor and hull, penetration, accuracy and tracking (engineering); which weapon has a bonus against the defence an enemy fleet relies on, ignores shields, reaches a given range or tracking, is point defence, and what each combat computer role raises (physics); hull points, command points, speed and build time of hulls and starbases; which civic, origin, ethic, species trait, commander trait (on the council), edict or war policy option raises or lowers a combat effect (society, the amounts in engineering); which tradition, tradition tree, ascension perk or menace perk does, space fauna, the entities of the galaxy and which ships fight on the same side, named by the file that holds them (unity). Every (category, tier) keeps at most 24 combat questions, taken in turn from its templates, so each has at least 20 and the four categories stay balanced; "the most" comparisons are asked as "at least N" so that no right answer of one question is a wrong answer of another with the same text. Amounts are only shown for shares and plain counts the game shows as they are. A wrong answer never names the effect anywhere (also under a condition). Armies, war goals and casus belli, bombardment stances, starbase modules and buildings, the premade designs of the crisis fleets and the fleet modifiers of commander traits are read by `tools/extract/extract_combat.py`; they are not part of the 4.6.0 data yet (the installed game is now 4.6.2: question for the owner in T5201), so their questions, among them how to fight each crisis, are still to come.
- **Wiki questions** of the 4.5.4 bank are copied (`generate_questions.wiki_copies`, made again on every run, DLCs of the question existing in 4.6.0) when they cite a data item (file and key) that is the same in 4.6.0 (apart from its icon and game order) with the same es/en/jp name, and when the checked list says so. The others (they cite no data item, or the item changed) were checked one by one against the 4.6.0 data, its localisation and, for what the extractor does not read, the scripts and defines of the installed game (T4408): `tools/testellaris/wiki_checked_460.py` lists the ones copied as they are (`HOLDS`), the ones copied with new fields (`REWRITES`: the 4.6.0 value, with the file and key it comes from) and the ones left out with the reason (`DROPPED`). A fact that cannot be confirmed in the files (engine behaviour, community advice) is left out. A new wiki question of the 4.5.4 bank needs a verdict there: the tests fail without one.
- **Balance (§5.4)**: after the caps of each template, `generate_questions.balanced` adds questions one at a time to the smallest category of each tier (from the template with the fewest questions of that category in the tier) until the four categories are within ±20 % of their average; a few new templates have per-tier caps (`CAPS` may give `{tier: cap}`) so that no category outgrows the others.
- **Page**: a *Game version* choice on the start screen (`#tq-version`), one option per bank, newest first; 4.6.0 is the default and the choice is remembered (`testellaris-version`). Each version loads its bank and has its own hall of fame board (§7.1: the ruleset id of the bank); the source sentence names the version of the question's bank.
- `python tools/testellaris/review_bank.py` reviews both banks and writes `review.json` next to each one.

## 6. Languages

- Interface: es/en/jp in a new area `js/i18n-testellaris.js` of `js/i18n.js`, with the same keys in the three languages (checked by the i18n smoke tests).
- Questions: the three languages inside each record (§5.1), so a question is never shown half translated. Changing the language during a game re-renders the current question in the new language without changing it, its answer order or the score.
- Official names of the game localisation (`spanish.json`, `english.json`, `japanese.json` of the extractor); if a name is missing in a language, the question is not generated (the validator requires every language).

## 7. Hall of fame

### 7.1 Rules

- One shared **top 10**, no accounts (owner). Each entry: name, score, tier reached, questions answered, correct answers, DLCs checked (§4), ruleset and date.
- **Name:** 1 to **10 characters** (owner), counted as user-perceived characters, so 10 Japanese characters are allowed as well as 10 Latin ones. Trimmed, NFC-normalised, inner spaces collapsed. Allowed: letters and digits of any script, space, `-`, `_` and `.`; no control or invisible characters, no emoji.
- A score is offered to the hall of fame only if it enters the current top 10; the game asks for the name on the end screen (T4206). Names are not unique.
- One board per ruleset: when the bank moves to a new game version the old board is kept read-only and a new one starts. Since T4110 the page offers both versions (§5.5), each with its own board, so the 4.5.4 board stays playable.

### 7.2 Backend (owner decision, section 43)

- Vercel serverless function `api/hall-of-fame.js`: `GET` returns the top 10, `POST` sends one entry. MongoDB Atlas through the `MONGODB_URI` environment variable, never in the repository; database `CodexIgnis` (`MONGODB_DB`), collections `HallOfFame` (the entries) and `rate` (rate limit) (owner, 2026-12-04). Only the top 10 is kept.
- If the API cannot be reached, the game uses a **local top 10** in `localStorage` (T4205) and says so; nothing is queued to be sent later.

### 7.3 Anti-abuse (T4302)

The game runs in the browser, so a determined player can always forge a score; the aim is to stop casual abuse and keep the board readable:

- **Payload validation:** fixed fields and types, body under 1 KB, unknown fields rejected.
- **Name rules:** §7.1, plus a word filter (insults and slurs in es/en/jp, kept in a server-side list, matched after removing accents, spaces and look-alike characters). A rejected name gets a generic message and can be changed.
- **Plausible score:** the server recomputes the maximum score from the reported counts (correct answers per tier, 5 needed per tier to move up, 50 % halves one answer, or two after Enhanced Recycling gave it back, completion bonus only with no question left, up to one question skipped, or two after Enhanced Recycling, but not together with two halves) and rejects any score above it or any count above the bank size of the ruleset.
- **Rate limit:** at most 5 `POST` per 10 minutes per client, keyed by a salted hash of the IP address that expires after 24 hours (TTL index); the raw IP is never stored.
- **Moderation:** the owner can delete an entry directly in MongoDB Atlas; no admin page in this version.
- **Privacy:** the stored data (name, score, date, hashed IP for 24 h) must be described in `privacy.html` before the hall of fame is published (T4304).

## 8. Page (section 42)

1. **Start screen:** title, short rules, game version (§5.5), DLC filter (§4), categories (§5.4), Start button, the top 10 of that version.
2. **Question screen:** tier and its name, question number, score, lives (3 icons with text), the three lifelines (used ones disabled), the category (§5.4), the question (and its icon), four answer buttons, Give up. Layout (owner, T4501):
   - The panel background is tinted with the category colour (and its border takes it), besides the category label.
   - The four answers in a **2 × 2 grid**, also on phones from 360 px wide; below that they stack in one column.
   - The question text is vertically centred with its image.
   - Top bar: the tier on the left; the question number and the score centred and a little bigger, **only the numbers**, each with a game icon (the word as alt text and tooltip; research `text_icons/text_research.png` for the question number, unity `concepts/concept_unity.png` for the score); the lives at the right end, **only the 3 heart icons** (losing a life turns one into an empty heart), with an accessible name such as "2 lives left" for screen readers.
3. **After each answer:** correct/wrong, the correct answer and the short explanation; Next button (keyboard: Enter).
4. **End screen:** §3.5, then the name input if the score enters the top 10 (§7.1), and Play again.

Mobile first (320 px without horizontal scroll, answer buttons of at least 44 px), linked from the home page (T4201).
