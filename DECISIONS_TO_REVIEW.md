# Decisions to review

Only what still needs the owner's answer. Not listed here: anything written in a GDD (accepted, owner 2026-12-04), values taken from the game files (they always win over the wiki) and technical details with nothing to choose. When the owner answers one, move the answer to its GDD and delete it from here. Newest first inside each group.

The 2026-12-04 review closed the other entries. Older mentions of this file ("DECISIONS_TO_REVIEW.md, T1402"…) refer to the full text: `git show cea40c6:DECISIONS_TO_REVIEW.md`.

## Before publishing
- [ ] **Privacy page** (T4304): it has no contact channel, controller identity or legal basis, and it sends players to that channel to delete their hall of fame entry. Its texts are drafts, not legal advice.
- [ ] **Production domain** (T2208): which one is it? `canonical` and `og:image` are relative until it is known, so social previews may not show the image.
- [ ] **Hall of fame word filter** (T4302): review the draft list in `api/_lib/blocked-words.js`. Known false positive: names holding "disputa".

## To check in game
- [ ] **Build queue** (T2601): how many buildings and districts does a planet build at once with no bonus? It is not in the game files; without it the simulator only gives the one-after-another total.
- [ ] **Bio-ship growth guide** (T2533): it gives +3 growth for the Giant's aura; in the 4.6.0 files the aura bio-ships can mount gives +2 (the +3 one is only for arkships). Correct the guide? Its total ship costs depend on the designs of the screenshots and need a check too.
- [ ] **Origins bingo order** (T2402): it follows the order of the game files; is it the one of the empire creation screen?
- [ ] **Testellaris, DLC of some questions** (T4402, T4404–T4406): the Shroud and psionic questions are tagged as base game, and the DLC of some modifiers, council positions and paragons was inferred. A wrong tag shows a question to players without that DLC.

## Choices
- [ ] **Testellaris 4.5.4** (T4408): 17 wiki questions were left out of the 4.6.0 bank because the files do not confirm or contradict them, but the 4.5.4 bank still asks them (`DROPPED` in `tools/testellaris/wiki_checked_460.py`). Remove them there too?
- [ ] **Civic effects**: the simulator checks the requirements of the civics but applies none of their effects. Should it?
- [ ] **Civics that share a card** (T1504): 11 cards join several names (Anglers / Marine Machines…), some of them separate civics in the game. Split those? It changes the bingo and the simulator's civic list.
- [ ] **Header menu** (T5011): with five links it takes two lines between about 700 and 900 px wide.
- [ ] **Wiki icons** (T4803): "at most once per line" was read per concept, so a line naming three weapon types shows three icons.
- [ ] **DLC bingo placeholder** (T4602): the game's icon is only 48 px and looks soft; the logo is sharp but very wide.
- [ ] **Authorities bingo** (T2406): keep the generic "Dictatorial Alignment" cell next to its four ruler versions? "No ruler" is our own name for the vacant one.
- [ ] **Ideological buildings in Spanish** (T2531): the game's text gives "Ciudadela del Ideología"; fixing it needs a hand-written name.
- [ ] **21 unused images** (T2307): delete them? In `img/`: `discord.png`, `twitch icon.png`, `youtube icon.png`, `Wallpaper banner.png`, `we want you.jpg`, `naves/Crucero portahangares con defensas de corto alcance.png`; in `img/ui/`: `blocker_frame_red`, `building_slot_bg`, `building_slot_used_bg`, `Colony_type_automated`, `Diplomacy_opinion`, `Diplomacy_restore_community`, `Faction_support`, `Focus_core`, `Focus_development`, `Job_clerk`, `Menu_icon_leaders`, `Menu_icon_technology`, `Menu_icon_traditions`, `No`, `Yes` (`.png`).

## Translations
- [ ] **Articles only in Spanish** (T2207): `diseño-flotas-fauna-espacial`, `flotas-contra-crisis` and the hidden `lista-de-deseos-ignis` need a human translation into en and jp.
- [ ] **Native review**: the interface texts in jp, pt, fr, de, ko, pl, ru and zh, the Testellaris questions in jp and the simulator texts in es are drafts (game names are the official ones).
