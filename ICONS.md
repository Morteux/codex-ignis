# Game icons of the site's concepts (T2602)

Concepts the site shows as text where Stellaris has an icon for the same idea. Every icon comes from the game files 4.5.4 (`interface/*.gfx` sprite → `gfx/interface/...dds` texture) and is served from StellarisAssets (`STELLARIS_ASSETS_BASE`, folder/file below). The export is `python tools/extract/export_ui_icons.py` (`--check` lists the icons without writing): it converts the textures with the extractor's icon exporter (§6 of `GAME_FILES_EXTRACTOR.md`) and only replaces a file when it changed.

**Every other game image** is in StellarisAssets too (section 27, `GAME_FILES_EXTRACTOR.md` §6e): look it up in its browser (`STELLARIS_ASSETS_BASE`, the `index.html` page: by folder, or search by English game name, sprite key `GFX_…` or file) or in `index.json` at its root (one item per file: `file`, `category`, `w` / `h`, `source` game texture, `frame` / `frames` of strips, `sprites`, `gfx` files and `name`). A new icon for a page needs no new export: take its `file` from the index.

Rule for the pages (T2603, T2604 and the tasks below): the icon replaces the word, the word stays as the icon's `title` (tooltip) and accessible name (`alt` or `aria-label`), so screen readers and hover still give the text.

## 1. Icons

| Concept | Game sprite (texture) | StellarisAssets | Where the site shows it as text today |
|---|---|---|---|
| Resource upkeep (per resource) | `GFX_mod_<res>_upkeep_add` (`gfx/interface/icons/modifiers/`) | `modifiers/mod_<res>_upkeep_add.png` | Net breakdown lines "… (upkeep)", "Jobs: base upkeep", "Districts (upkeep)", "Buildings (upkeep)"; Produced / Consumed columns; job rows; building and district tooltips (upkeep); catalogue cards |
| Resource upkeep change (%) | `GFX_mod_<res>_upkeep_mult` | `modifiers/mod_<res>_upkeep_mult.png` | Net breakdown "Jobs: output penalty / upkeep change"; Active modifiers (upkeep multipliers); edicts and policies effects |
| Resource bonus (flat, per job) | `GFX_mod_<res>_produces_add` | `modifiers/mod_<res>_produces_add.png` | Net breakdown "Jobs: building bonuses (output)", "Jobs: edicts (per job)", "Jobs: branch office (per job)", "Buildings: flat output"; Active modifiers (job flat); building tooltips |
| Resource efficiency / % of output | `GFX_mod_<res>_produces_mult` | `modifiers/mod_<res>_produces_mult.png` | Net breakdown "Jobs: efficiency (output)", "Buildings / Policies / Celestial body / Designation / Specializations / Planet modifiers / Branch office: % of job output", "Empire: … multipliers"; Active modifiers (job efficiency, % of job output); designation, edict and policy effects |
| Job (generic), job count | `GFX_text_job` (`text_icons/tooltip_job.dds`) | `text_icons/tooltip_job.png` | "Jobs" headings and counters, job lines of building / district / specialization tooltips (already `img/ui/Pop_job.png` in the summary and the jobs heading) |
| Unemployment | `GFX_text_job_unemployment` (`text_icons/unemployed.dds`) | `text_icons/unemployed.png` | Staffing notice, civilians |
| Pop | `GFX_text_pop` (`text_icons/icon_text_pop.dds`), `GFX_text_tooltip_pop` (`text_icons/tooltip_pop.dds`) | `text_icons/icon_text_pop.png`, `text_icons/tooltip_pop.png` | Civilians input, Neural Chips, pops in Conditions, "per pop" texts (already `img/ui/Icon_pop.png` in the species heading) |
| Pop upkeep | `GFX_text_pop_modifier` (`text_icons/pop_modifier.dds`) | `text_icons/pop_modifier.png` | Net breakdown "Pop upkeep: species type / living standard / edicts"; living standards cards |
| Stratum: ruler | (`pop_categories/pop_cat_ruler.dds`); `GFX_text_ruler` (`text_icons/text_icon_ruler.dds`) | `pop_categories/pop_cat_ruler.png`, `text_icons/text_icon_ruler.png` | Jobs summary stratum headings, job efficiency by stratum (modifiers, designations, living standards) |
| Stratum: specialist | (`pop_categories/pop_cat_specialist.dds`) | `pop_categories/pop_cat_specialist.png` | idem |
| Stratum: worker | (`pop_categories/pop_cat_worker.dds`) | `pop_categories/pop_cat_worker.png` | idem |
| Stratum: complex / simple drone (gestalt) | (`pop_categories/pop_cat_complex_drone.dds`, `pop_cat_simple_drone.dds`) | `pop_categories/pop_cat_complex_drone.png`, `pop_cat_simple_drone.png` | idem for gestalt empires |
| Civilian / Maintenance drone | (`pop_categories/pop_cat_civilian.dds`, `pop_cat_maintenance_drone.dds`) | `pop_categories/pop_cat_civilian.png`, `pop_cat_maintenance_drone.png` | Civilians row in Conditions and the breakdown line "Civilians" |
| Slave, Bio-Trophy | (`pop_categories/pop_cat_slave.dds`, `pop_cat_bio_trophy.dds`) | `pop_categories/pop_cat_slave.png`, `pop_cat_bio_trophy.png` | Special stratum jobs (Bio-Trophy swaps, living standards) |
| Stability | `GFX_text_stability` (`text_icons/tooltip_stability.dds`) | `text_icons/tooltip_stability.png` | Conditions panel, breakdown "Stability effect on job output", job and building effects (+stability), edicts, modifiers (now `modifiers/mod_planet_stability_add.png` in some places) |
| Amenities | `GFX_text_amenities` (`text_icons/tooltip_amenities.dds`); gestalt `GFX_text_amenities_no_happiness` | `text_icons/tooltip_amenities.png`, `text_icons/tooltip_amenities_no_happiness.png` | Header stat (now `mod_planet_amenities_add`), Conditions, job and building effects, amenities tooltip |
| Housing | `GFX_text_housing` (`text_icons/tooltip_housing.dds`) | `text_icons/tooltip_housing.png` | Header stat (now `mod_planet_housing_add`), Conditions, district and building housing, housing tooltip |
| Crime | `GFX_text_crime` (`text_icons/tooltip_crime.dds`) | `text_icons/tooltip_crime.png` | Conditions, job effects (Enforcer), edicts, branch offices (illegal) |
| Happiness | `GFX_text_happiness` (`text_icons/tooltip_happiness.dds`) | `text_icons/tooltip_happiness.png` | Conditions (manual happiness), body type and edict effects |
| Build time | `GFX_text_time` (`resources/time.dds`); infrastructure build speed `GFX_mod_planet_building_build_speed_mult`, build time `GFX_mod_planet_building_time_mult` | `text_icons/time.png`, `modifiers/mod_planet_building_build_speed_mult.png`, `modifiers/mod_planet_building_time_mult.png` | Planet summary total build time (T2601, uses `mod_planet_building_time_mult`), catalogue cost lines "… days", capital tooltips, "Infrastructure Build Speed" planet modifier texts |
| Build Queue Capacity | `GFX_mod_planet_building_capacity_add` | `modifiers/mod_planet_building_capacity_add.png` | Build time panel (T2601) |
| District | `GFX_text_district` (`text_icons/tooltip_district.dds`); add district `GFX_text_districtadd` | `text_icons/tooltip_district.png`, `text_icons/districtadd.png` | Districts header stat, catalogue tab, district cards (already `img/ui/Tooltip_district.png` in the header and tab) |
| Zone (district specialization) | `GFX_text_zone` (`text_icons/tooltip_zone.dds`) | `text_icons/tooltip_zone.png` | Specialization selectors and slot headings (already `img/ui/Tooltip_zone.png` in places) |
| Building | `GFX_text_building` (`text_icons/tooltip_building.dds`) | `text_icons/tooltip_building.png` | Slots heading, catalogue tab (already `img/ui/Tooltip_building.png`) |
| Upgrade | `GFX_text_upgrade` (`text_icons/tooltip_upgrade.dds`) | `text_icons/tooltip_upgrade.png` | Capital Upgrade button, building upgrade chains, "with its earlier tiers" (T2601) |
| Trade value | `GFX_text_trade_value` (`text_icons/trade_value.dds`) | `text_icons/trade_value.png` | Trade conversion line and info, living standard trade |
| Empire modifier | `GFX_text_empire` (`text_icons/empire_modifier.dds`) | `text_icons/empire_modifier.png` | External income, "Empire: … multipliers" breakdown line, empire-wide edict effects |
| Economy | `GFX_text_economy` (`text_icons/tooltip_economy.dds`) | `text_icons/tooltip_economy.png` | Production heading (now `img/ui/Empire_economy.png`) |
| Decision | `GFX_text_decision` (`text_icons/tooltip_decision.dds`) | `text_icons/tooltip_decision.png` | Planet modifier texts that enable a decision |
| Defense armies, naval capacity | `GFX_mod_planet_defense_armies_add`, `GFX_mod_navy_size_add` | `modifiers/…` (already used, `STAT_EFFECTS`) | — |
| Planet size | (no game text icon) | `img/ui/Planet_Size.png` (already used) | — |

`<res>` is the game resource key: `energy`, `minerals`, `food`, `alloys`, `consumer_goods`, `unity`, `physics_research`, `society_research`, `engineering_research`, `trade`, `influence`, `volatile_motes`, `rare_crystals`, `exotic_gases`, `minor_artifacts`, `astral_threads`, `advanced_logic`, `nanites`, `sr_zro` (simulator `zro`), `biomass`; amenities use the text icon. All 80 resource icons are in StellarisAssets (T2602 added unity, society research, trade, volatile motes and Zro; the rest were already there).

No game icon was found for: "Gross" / "Costs" / "Net" totals, "per job" / "per pop" (the game writes them as text too), the A/B comparison and the stockpile timeline (site features).

## 2. Where each page area still needs them

| Area | Task |
|---|---|
| Planet simulator — net resource breakdown and production info panel | T2603 |
| Planet simulator — main tabs, panel headings, fixed planet summary, catalogue tabs, capital buttons | T2604 (done: Active modifiers heading `text_icons/empire_modifier.png`, Upgrade button `text_icons/tooltip_upgrade.png`) |
| Planet simulator — header stats, Conditions panel, jobs summary (strata) | T2605 (done; shared helper `js/concept-icons.js`) |
| Planet simulator — Active modifiers panel, catalogue cards, building / district / capital tooltips | T2606 (done: icon pills on cards and capital, `js/planet-sim-stat-pills.js`; native tooltips keep text) |
| Wiki (resources, jobs and buildings articles) | T2607 (done: `[[icon:<concept>]]` / `[[icon+:<concept>]]` / `[[icon:<kind>:<resource>]]` tokens of `js/content.js` texts, `js/wiki-icons.js`; military and diplomacy concepts of section 3: T4802) |
| Tech tree card (unlocked buildings, districts and modifiers) | T2608 (done: unlock type icon, build time pill and effect line icons, `js/tech-tree-concepts.js`) |
| Testellaris and bingo (question texts, item tooltips) | T2609 (done in Testellaris: per-template rules of `js/testellaris-icons.js`; bingo items are game names only, nothing to change) |

## 3. Military and diplomacy concepts of the wiki articles (T4801)

Concepts named in the combat articles of `js/content.js`, with their game icon. Every file was already in StellarisAssets (`index.json`), nothing was exported. "Token" is the concept name in `[[icon+:<token>]]` (`js/concept-icons.js`, T4802). Ship sizes use the icon the game gives them in `common/ship_sizes` (`icon = …`).

Articles: **crisis** = `flotas-contra-crisis`, **mechanical** = `diseño-flotas-mecnicas`, **biological** = `diseño-flotas-biologicas`, **fauna** = `diseño-flotas-fauna-espacial`, **growth** = `mecanica-crecimiento-naves-biologicas`, **titans** = `titanes-aura`, **simulation** = `simulacion-combate`, **diplomacy** = the article the owner will write (T4701). "—" = has an icon, but no sentence of today's articles is about it.

| Concept | Token | Game sprite (texture) | StellarisAssets | Articles |
|---|---|---|---|---|
| Hull | `hull` | `GFX_text_ship_stats_hitpoints` (`ship_stats/hit_points.dds`) | `ship_stats/ship_stats_hit_points.png` | crisis |
| Armor | `armor` | `GFX_text_ship_stats_armor` (`ship_stats/armor.dds`) | `ship_stats/ship_stats_armor.png` | crisis, biological |
| Shields | `shield` | `GFX_text_ship_stats_shield` (`ship_stats/shield.dds`) | `ship_stats/ship_stats_shield.png` | crisis |
| Evasion | `evasion` | `GFX_text_ship_stats_evasion` (`ship_stats/evasion.dds`) | `ship_stats/ship_stats_evasion.png` | biological |
| Sublight speed | `speed` | `GFX_text_ship_stats_speed` (`ship_stats/speed.dds`) | `ship_stats/ship_stats_speed.png` | biological, fauna |
| Cloaking | `cloaking` | `GFX_text_ship_stats_cloaking_strength` (`ship_stats/cloaking_strength.dds`) | `ship_stats/cloaking_strength_icon.png` | mechanical, biological |
| Energy weapons | `energyWeapon` | `GFX_combat_stat_damage_energy` (`combat_stats/combat_stat_damage_energy.dds`) | `combat_stats/combat_stat_damage_energy.png` | crisis, mechanical, biological, fauna |
| Kinetic weapons | `kineticWeapon` | `GFX_combat_stat_damage_kinetic` (`combat_stats/combat_stat_damage_kinetic.dds`) | `combat_stats/combat_stat_damage_kinetic.png` | crisis, mechanical, biological, fauna |
| Explosive weapons (missiles, torpedoes) | `explosiveWeapon` | `GFX_combat_stat_damage_explosive` (`combat_stats/combat_stat_damage_explosive.dds`) | `combat_stats/combat_stat_damage_explosive.png` | crisis, mechanical, fauna |
| Strike craft (hangars) | `strikeCraft` | `GFX_combat_stat_damage_strike_craft` (`combat_stats/combat_stat_damage_strike_craft.dds`) | `combat_stats/combat_stat_damage_strike_craft.png` | crisis, mechanical |
| Point defence | `pointDefense` | `GFX_combat_stat_damage_point_defence` (`combat_stats/combat_stat_damage_point_defence.dds`) | `combat_stats/combat_stat_damage_point_defence.png` | crisis, mechanical, fauna |
| Flak | `flak` | `GFX_ship_part_flak_batteries_1` (`ship_parts/ship_part_flak_batteries_1.dds`) | `ship_components/ship_part_flak_batteries_1.png` | crisis |
| S weapon slot | `slotS` | `GFX_text_ship_s_slot` (`icon_text_s_slot.dds`) | `text_icons/text_ship_s_slot.png` | — |
| M weapon slot | `slotM` | `GFX_text_ship_m_slot` (`icon_text_m_slot.dds`) | `text_icons/text_ship_m_slot.png` | — |
| L weapon slot | `slotL` | `GFX_text_ship_l_slot` (`icon_text_l_slot.dds`) | `text_icons/text_ship_l_slot.png` | — |
| X weapon slot | `slotX` | `GFX_text_ship_xl_slot` (`icon_text_x_slot.dds`) | `text_icons/text_ship_xl_slot.png` | crisis, mechanical, biological |
| T weapon slot | `slotT` | `GFX_text_ship_t_slot` (`icon_text_t_slot.dds`) | `text_icons/text_ship_t_slot.png` | crisis, biological |
| G weapon slot | `slotG` | `GFX_text_ship_g_slot` (`icon_text_g_slot.dds`) | `text_icons/text_ship_g_slot.png` | biological |
| H weapon slot | `slotH` | `GFX_text_ship_h_slot` (`icon_text_h_slot.dds`) | `text_icons/text_ship_h_slot.png` | — |
| Combat computer | `combatComputer` | `GFX_ship_part_computer_default` (`ship_parts/computers/ship_part_computer_default.dds`) | `ship_components/ship_part_computer_default.png` | crisis, mechanical, fauna |
| Fleet | `fleet` | `GFX_text_fleet_size` (`fleet_size_icon.dds`) | `icons/fleet_size_icon.png` | simulation |
| Fleet power | `fleetPower` | `GFX_text_military_power` (`gfx/interface/system/offensive_value.dds`) | `interface/system/fleet_offensive_power.png` | fauna |
| Fleet command limit | `commandLimit` | `GFX_text_fleet_template_size` (`fleet_capacity_icon.dds`) | `icons/fleet_capacity_icon.png` | — |
| Naval capacity | `navalCapacity` | `GFX_text_navy_size` (`navy_size_icon.dds`) | `icons/text_navy_size.png` | — |
| Corvette | `corvette` | `GFX_text_ship_size_military_1` (`icon_text_military_size_1.dds`) | `text_icons/text_ship_size_military_1.png` | crisis, fauna |
| Frigate | `frigate` | `GFX_text_ship_size_military_1_torpedo` (`icon_text_military_size_1_torpedo.dds`) | `text_icons/text_ship_size_military_1_torpedo.png` | — |
| Destroyer | `destroyer` | `GFX_text_ship_size_military_2` (`icon_text_military_size_2.dds`) | `text_icons/text_ship_size_military_2.png` | crisis |
| Cruiser | `cruiser` | `GFX_text_ship_size_military_4` (`icon_text_military_size_4.dds`) | `text_icons/text_ship_size_military_4.png` | crisis, mechanical, fauna |
| Battleship | `battleship` | `GFX_text_ship_size_military_8` (`icon_text_military_size_8.dds`) | `text_icons/text_ship_size_military_8.png` | crisis, mechanical, fauna, titans |
| Titan | `titan` | `GFX_text_ship_size_military_16` (`icon_text_military_size_16.dds`) | `text_icons/text_ship_size_military_16.png` | titans, mechanical, biological, fauna |
| Colossus | `colossus` | `GFX_text_ship_size_military_32` (`icon_text_military_size_32.dds`) | `text_icons/text_ship_size_military_32.png` | — |
| Mauler (elder stage) | `mauler` | `GFX_text_ship_size_mauler_stage_3` (`icon_text_mauler_stage_3.dds`) | `text_icons/text_ship_size_mauler_stage_3.png` | growth |
| Weaver (elder stage) | `weaver` | `GFX_text_ship_size_weaver_stage_3` (`icon_text_weaver_stage_3.dds`) | `text_icons/text_ship_size_weaver_stage_3.png` | growth, biological |
| Harbinger (elder stage) | `harbinger` | `GFX_text_ship_size_harbinger_stage_3` (`icon_text_harbinger_stage_3.dds`) | `text_icons/text_ship_size_harbinger_stage_3.png` | growth, biological |
| Stinger (elder stage) | `stinger` | `GFX_text_ship_size_stinger_stage_3` (`icon_text_stinger_stage_3.dds`) | `text_icons/text_ship_size_stinger_stage_3.png` | — |
| Starbase, defense platform, ion cannon, deep space citadel (the game uses one icon for all) | `starbase` / `defensePlatform` / `ionCannon` / `spaceCitadel` | `GFX_text_ship_size_military_station` (`text_icon_defense_army_new.dds`) | `text_icons/text_ship_size_military_station.png` | mechanical, biological, growth |
| Space fauna | `spaceFauna` | `GFX_text_ship_size_space_monster` (`text_icon_space_creature_new.dds`) | `text_icons/text_ship_size_crystalline_entity.png` | fauna |
| Alloys | `alloys` | `GFX_resource_alloys` (`resources/alloys.dds`) | `resources/Resource_alloys.png` | growth |
| Food | `food` | `GFX_resource_food` (`resources/food.dds`) | `resources/Resource_food.png` | growth |
| Technology | `technology` | (`concepts/concept_technology.dds`) | `concepts/concept_technology.png` | simulation |
| Edicts | `edict` | (`concepts/concept_edicts.dds`) | `concepts/concept_edicts.png` | simulation |
| Opinion | `opinion` | `GFX_text_opinion` (`tooltip_opinion.dds`) | `text_icons/text_opinion.png` | diplomacy (T4701) |
| Trust | `trust` | `GFX_text_trust` (`tooltip_trust.dds`) | `text_icons/text_trust.png` | diplomacy (T4701) |
| Envoys | `envoy` | `GFX_text_envoy` (`text_icon_envoy.dds`) | `text_icons/text_envoy.png` | diplomacy (T4701) |
| Federation | `federation` | `GFX_text_federation` (`text_icon_federation.dds`) | `text_icons/text_federation.png` | diplomacy (T4701) |

**Rule (T5911, owner 2026-12-24):** as many icons as make sense, with no limit per line; a word that shows its icon
somewhere shows it at every mention in every article. Explicit exceptions: headings, image texts, quotes and the ship
design articles. `python tools/wiki_icon_marks.py --write` marks the mentions left (the word forms already marked,
per language); "fleet" (`flota`) is not propagated, as the word is in almost every line (proposal, owner to confirm).

Upkeep in alloys or energy uses the resource tokens of section 1 (`[[icon+:upkeep:alloys]]`, `[[icon+:upkeep:energy]]`).

**Stay as text** (the game has no icon for the general concept): auras (only one icon per aura component, `ship_components/ship_part_aura_*.png`), weapon range, growth of biological ships (only the Growth Chamber and pheromone components), torpedoes and missiles as separate types (both are explosive weapons).
