"""Templates of T4110 on the data of 4.6.0: ship components (common/component_templates, with the
weapon figures of the *.csv files) and megastructures (common/megastructures, every stage).

Components: only the visible ones of the files whose content is known (base game or the pack the
file is named after) and with one technology that unlocks them. Megastructures: only the stages of a
chain whose first stage needs a technology, so the DLC of that technology is the DLC of the chain
(ruined and restored megastructures, dummies and behemoth eggs are left out).

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import generate_questions as gq
from q_traditions import EFFECTS, Content

CAPS = {"component_tech": 30, "component_upgrade": 25, "weapon_kind": 20, "weapon_range": 25,
        "weapon_damage": 12, "component_power": 8, "component_defense": 25,
        "mega_tech": 15, "mega_next": 15, "mega_time": 8, "mega_cost": 15, "mega_upkeep": 6, "mega_amount": 20,
        "is_mega": 15}
# Component files and the DLC their content needs (None: base game)
COMPONENT_FILES = {
    "00_utilities": None, "00_utilities_reactors": None, "00_utilities_thrusters": None,
    "00_utilities_shields": None, "00_utilities_sensors": None, "00_utilities_drives": None,
    "00_utilities_auras": None, "00_utilities_aux": None, "00_utilities_afterburners": None,
    "00_weapons_energy": None, "00_weapons_projectile": None, "00_weapons_missiles": None,
    "00_weapons_pointdefence": None, "00_weapons_extra_large": None, "00_strike_craft": None,
    "00_weapons_archaeotechnology": "Ancient Relics Story Pack",
    "00_biogenesis_weapons": "BioGenesis", "00_biogenesis_utilities": "BioGenesis",
    "00_utilities_aux_first_contact": "First Contact Story Pack",
    "00_utilities_aux_grand_archive": "Grand Archive", "00_utilities_aux_distant_stars": "Distant Stars Story Pack",
    "00_utilities_aux_megacorp": "Megacorp", "00_leviathans_utilities": "Leviathans Story Pack",
}
# Damage types of weapons (tag → es, en, jp)
WEAPON_KINDS = {
    "weapon_type_energy": ("de energía", "energy", "エネルギー"),
    "weapon_type_kinetic": ("cinética", "kinetic", "実弾"),
    "weapon_type_explosive": ("explosiva", "explosive", "爆発"),
}
# Defensive values of components (modifier → es, en, jp)
DEFENSES = {
    "ship_armor_add": ("puntos de blindaje", "armor points", "装甲値"),
    "ship_shield_add": ("puntos de escudo", "shield points", "シールド値"),
    "ship_hull_add": ("puntos de casco", "hull points", "船体値"),
}
MEGA_EFFECTS = {
    **EFFECTS,
    "planet_amenities_mult": ("los servicios", "amenities", "アメニティ", True),
    "all_technology_research_speed": ("la velocidad de investigación", "research speed", "研究速度", True),
    "ship_speed_mult": ("la velocidad de las naves", "ship speed", "艦船の速度", True),
    "ship_fire_rate_mult": ("la cadencia de tiro de las naves", "ship fire rate", "艦船の発射速度", True),
    "starbase_shipyard_build_speed_mult": ("la velocidad de los astilleros", "shipyard build speed",
                                           "造船所の建造速度", True),
    "empire_size_mult": ("el tamaño del imperio", "empire size", "帝国規模", True),
}


def _sentence(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


def _num(v):
    return f"{v:g}"


def near_values(value, values, n=5):
    return sorted({v for v in values if v != value}, key=lambda v: (abs(v - value), v))[:n]


class Components(Content):
    def __init__(self, b):
        super().__init__(b)
        self.techs = gq.usable_techs(self.d)
        items = [c for c in self.d.items("ship_components")
                 if not c["hidden"] and c["file"].split("/")[-1][:-4] in COMPONENT_FILES]
        names = self.unique("ship_components", [c["id"] for c in self.d.items("ship_components") if not c["hidden"]])
        self.comps = {}
        for c in items:
            if c["id"] not in names or len(c["prerequisites"]) != 1 or c["prerequisites"][0] not in self.techs:
                continue
            reliable, dlc = gq.condition_check(c, ("potential",))
            if not reliable:
                continue
            pack = COMPONENT_FILES[c["file"].split("/")[-1][:-4]]
            tdlc = self.techs[c["prerequisites"][0]][2]
            self.comps[c["id"]] = (c, names[c["id"]], list(dict.fromkeys(dlc + tdlc + ([pack] if pack else []))))

    def tier(self, c, dlc, base):
        t = self.techs[c["prerequisites"][0]][0]
        return max(base, gq.tech_obscurity(t)) + (1 if dlc and base < 4 else 0)

    def generate(self):
        unlocking = sorted({c["prerequisites"][0] for c, _, _ in self.comps.values()})
        ancestors, descendants = gq.tech_graph(self.d)
        by_set = {}
        for k, (c, _, _) in self.comps.items():
            by_set.setdefault(c.get("component_set"), set()).add(k)
        weapons = {k: v for k, v in self.comps.items() if v[0]["template"] == "weapon" and v[0].get("stats")}
        for key, (c, names, dlc) in sorted(self.comps.items()):
            icon = gq._icon(c)
            tid = c["prerequisites"][0]
            t, tnames, _ = self.techs[tid]
            # the technology that unlocks it
            if not gq.gives_away(names, tnames):
                excluded = ancestors(tid) | descendants(tid) | {tid}
                cands = [(k, self.techs[k][1]) for k in unlocking if k not in excluded
                         and not gq.gives_away(names, self.techs[k][1])]
                self.ask("ships", "component_tech", key, self.tier(c, dlc, 2), c, dlc,
                         _sentence(f"¿Qué tecnología desbloquea el componente de nave {names['es']}?",
                                   f"Which technology unlocks the ship component {names['en']}?",
                                   f"艦船コンポーネント「{names['jp']}」を解禁する技術はどれ？"),
                         tnames, cands,
                         _sentence(f"{names['es']} se desbloquea con la tecnología {tnames['es']}.",
                                   f"{names['en']} is unlocked by the technology {tnames['en']}.",
                                   f"「{names['jp']}」は技術「{tnames['jp']}」で解禁されます。"),
                         closeness=lambda k: (self.techs[k][0]["area"] != t["area"], abs(self.techs[k][0]["tier"] - t["tier"])),
                         pool=12, icon=icon)
            # what it upgrades into
            up = c.get("upgrades_to")
            if up in self.comps:
                u, unames, udlc = self.comps[up]
                chain = {key, up}
                cands = [(k, n) for k, (x, n, _) in self.comps.items() if k not in chain and x["size"] == c["size"]
                         and x["template"] == c["template"]]
                self.ask("ships", "component_upgrade", key, self.tier(c, dlc + udlc, 3), c, dlc + udlc,
                         _sentence(f"¿A qué componente se mejora {names['es']}?",
                                   f"Which component does {names['en']} upgrade into?",
                                   f"「{names['jp']}」のアップグレード先はどれ？"),
                         unames, cands,
                         _sentence(f"{names['es']} se mejora a {unames['es']}.",
                                   f"{names['en']} upgrades into {unames['en']}.",
                                   f"「{names['jp']}」は「{unames['jp']}」にアップグレードされます。"),
                         closeness=lambda k: self.comps[k][0].get("component_set") == c.get("component_set"),
                         pool=20, icon=icon)
            # defensive values
            for mod, (es, en, jp) in DEFENSES.items():
                value = (c.get("modifier") or {}).get(mod)
                if not isinstance(value, (int, float)) or value <= 0:
                    continue
                values = [x["modifier"][mod] for x, _, _ in self.comps.values()
                          if isinstance((x.get("modifier") or {}).get(mod), (int, float)) and x["modifier"][mod] > 0]
                pool = near_values(value, values)
                if len(pool) < 3:
                    continue
                qkey = f"{key}.{mod}"
                wrong = self.b.rng("ships", "component_defense", qkey).sample(pool, 3)
                self.b.add("ships", "component_defense", qkey, self.tier(c, dlc, 4), c, dlc,
                           _sentence(f"¿Cuántos {es} da el componente {names['es']}?",
                                     f"How many {en} does the component {names['en']} give?",
                                     f"コンポーネント「{names['jp']}」の{jp}は？"),
                           gq.same(_num(value)), [gq.same(_num(v)) for v in wrong],
                           _sentence(f"{names['es']} da {_num(value)} {es} (valor base).",
                                     f"{names['en']} gives {_num(value)} {en} (base value).",
                                     f"「{names['jp']}」の{jp}は{_num(value)}です（基本値）。"), icon)
            # power
            power = c.get("power")
            if isinstance(power, (int, float)) and power != 0:
                produces = power > 0
                values = [abs(x["power"]) for x, _, _ in self.comps.values()
                          if isinstance(x.get("power"), (int, float)) and x["power"] != 0 and (x["power"] > 0) == produces]
                pool = near_values(abs(power), values)
                if len(pool) >= 3:
                    wrong = self.b.rng("ships", "component_power", key).sample(pool, 3)
                    verb = (("produce", "produce", "生み出す"), ("consume", "use", "消費する"))[0 if produces else 1]
                    self.b.add("ships", "component_power", key, self.tier(c, dlc, 5), c, dlc,
                               _sentence(f"¿Cuánta energía {verb[0]} el componente {names['es']}?",
                                         f"How much power does the component {names['en']} {verb[1]}?",
                                         f"コンポーネント「{names['jp']}」が{verb[2]}出力は？"),
                               gq.same(_num(abs(power))), [gq.same(_num(v)) for v in wrong],
                               _sentence(f"{names['es']} {verb[0]} {_num(abs(power))} de energía.",
                                         f"{names['en']} {verb[1]}s {_num(abs(power))} power.",
                                         f"「{names['jp']}」が{verb[2]}出力は{_num(abs(power))}です。"), icon)
        for key, (c, names, dlc) in sorted(weapons.items()):
            icon = gq._icon(c)
            s = c["stats"]
            # damage type
            kinds = [k for k in WEAPON_KINDS if k in c.get("tags") or []]
            if len(kinds) == 1:
                k_es, k_en, k_jp = WEAPON_KINDS[kinds[0]]
                cands = [(k, n) for k, (x, n, _) in weapons.items()
                         if any(t in WEAPON_KINDS for t in x.get("tags") or []) and kinds[0] not in (x.get("tags") or [])]
                self.ask("ships", "weapon_kind", key, self.tier(c, dlc, 2), c, dlc,
                         _sentence(f"¿Cuál de estas armas es un arma {k_es}?", f"Which of these weapons deals {k_en} damage?",
                                   f"次のうち{k_jp}兵器はどれ？"),
                         names, cands,
                         _sentence(f"{names['es']} es un arma {k_es}.", f"{names['en']} deals {k_en} damage.",
                                   f"「{names['jp']}」は{k_jp}兵器です。"), pool=40, icon=icon)
            # range
            rng_value = s.get("range")
            if isinstance(rng_value, (int, float)) and rng_value > 0:
                pool = near_values(rng_value, [x["stats"].get("range") for x, _, _ in weapons.values()
                                               if isinstance(x["stats"].get("range"), (int, float)) and x["stats"]["range"] > 0])
                if len(pool) >= 3:
                    wrong = self.b.rng("ships", "weapon_range", key).sample(pool, 3)
                    self.b.add("ships", "weapon_range", key, self.tier(c, dlc, 4), c, dlc,
                               _sentence(f"¿Qué alcance tiene el arma {names['es']}?",
                                         f"What is the range of the weapon {names['en']}?",
                                         f"兵器「{names['jp']}」の射程は？"),
                               gq.same(_num(rng_value)), [gq.same(_num(v)) for v in wrong],
                               _sentence(f"{names['es']} tiene un alcance de {_num(rng_value)}.",
                                         f"{names['en']} has a range of {_num(rng_value)}.",
                                         f"「{names['jp']}」の射程は{_num(rng_value)}です。"), icon)
            # damage
            lo, hi = s.get("min_damage"), s.get("max_damage")
            if isinstance(lo, (int, float)) and isinstance(hi, (int, float)) and hi > 0:
                text = lambda a, b: f"{_num(a)}–{_num(b)}"
                pairs = {(x["stats"]["min_damage"], x["stats"]["max_damage"]) for x, _, _ in weapons.values()
                         if isinstance(x["stats"].get("max_damage"), (int, float)) and x["stats"]["max_damage"] > 0}
                pool = sorted(pairs - {(lo, hi)}, key=lambda p: (abs(p[1] - hi) + abs(p[0] - lo), p))[:5]
                if len(pool) >= 3:
                    wrong = self.b.rng("ships", "weapon_damage", key).sample(pool, 3)
                    self.b.add("ships", "weapon_damage", key, self.tier(c, dlc, 5), c, dlc,
                               _sentence(f"¿Qué daño base hace el arma {names['es']}?",
                                         f"What is the base damage of the weapon {names['en']}?",
                                         f"兵器「{names['jp']}」の基本ダメージは？"),
                               gq.same(text(lo, hi)), [gq.same(text(*p)) for p in wrong],
                               _sentence(f"{names['es']} hace {text(lo, hi)} de daño base por disparo.",
                                         f"{names['en']} deals {text(lo, hi)} base damage per shot.",
                                         f"「{names['jp']}」の基本ダメージは1発あたり{text(lo, hi)}です。"), icon)


class Megastructures(Content):
    def __init__(self, b):
        super().__init__(b)
        self.techs = gq.usable_techs(self.d)
        megas = self.d.by_id("megastructures")
        names = self.unique("megastructures", list(megas))
        nxt = {}
        for m in megas.values():
            for f in m.get("upgrade_from") or []:
                nxt.setdefault(f, []).append(m["id"])
        self.next = nxt
        self.stages = {}
        for m in megas.values():
            if m.get("upgrade_from") or len(m.get("prerequisites") or []) != 1 or m["prerequisites"][0] not in self.techs:
                continue
            reliable, dlc = gq.condition_check(m, ("potential", "possible"))
            if not reliable:
                continue
            tid = m["prerequisites"][0]
            root_dlc = list(dict.fromkeys(dlc + self.techs[tid][2]))
            stack, seen = [m["id"]], set()
            while stack:
                k = stack.pop()
                if k in seen or k not in megas:
                    continue
                seen.add(k)
                if k in names:
                    reliable, own = gq.condition_check(megas[k], ("potential", "possible"))
                    if reliable:
                        self.stages[k] = (megas[k], names[k], list(dict.fromkeys(root_dlc + own)), tid, m["id"])
                stack += nxt.get(k, [])

    def generate(self):
        resources = self.unique("resources", [r["id"] for r in self.d.items("resources")])
        unlocking = sorted({s[3] for s in self.stages.values()})
        others = {**self.unique("buildings", [x["id"] for x in self.d.items("buildings")])}
        taken = {n.casefold() for n in self.d.loc["en"]["megastructures"].values() if n}
        not_megas = [(k, n) for k, n in others.items() if n["en"].casefold() not in taken]

        def cost_text(cost):
            parts = sorted(cost.items())
            if not parts or any(r not in resources or not isinstance(v, (int, float)) for r, v in parts):
                return None
            return {lang: " + ".join(f"{_num(v)} {resources[r][lang]}" for r, v in parts) for lang in gq.LOC_FILES}

        for key, (m, names, dlc, tid, root) in sorted(self.stages.items()):
            icon = gq._icon(m)
            t, tnames, _ = self.techs[tid]
            base = 3 if dlc else 2
            if key == root:
                self.ask("megastructures", "is_mega", key, base, m, dlc,
                         _sentence("¿Cuál de estas es una megaestructura?", "Which of these is a megastructure?",
                                   "次のうち巨大構造物はどれ？"),
                         names, not_megas,
                         _sentence(f"{names['es']} es una megaestructura.", f"{names['en']} is a megastructure.",
                                   f"「{names['jp']}」は巨大構造物です。"), pool=300, icon=icon)
                if not gq.gives_away(names, tnames):
                    cands = [(k, self.techs[k][1]) for k in self.techs if k != tid and k not in unlocking
                             and self.techs[k][0]["area"] == t["area"]] + [(k, self.techs[k][1]) for k in unlocking if k != tid]
                    self.ask("megastructures", "mega_tech", key, base + 1, m, dlc,
                             _sentence(f"¿Qué tecnología permite construir {names['es']}?",
                                       f"Which technology lets you build {names['en']}?",
                                       f"「{names['jp']}」の建設に必要な技術はどれ？"),
                             tnames, cands,
                             _sentence(f"{names['es']} requiere la tecnología {tnames['es']}.",
                                       f"{names['en']} requires the technology {tnames['en']}.",
                                       f"「{names['jp']}」には技術「{tnames['jp']}」が必要です。"),
                             closeness=lambda k: (k not in unlocking, abs(self.techs[k][0]["tier"] - t["tier"])),
                             pool=10, icon=icon)
            # the next stage
            after = [k for k in self.next.get(key, []) if k in self.stages]
            if len(after) == 1 and len(self.next.get(key, [])) == 1:
                nk = after[0]
                chain = {k for k, s in self.stages.items() if s[4] == root}
                cands = [(k, s[1]) for k, s in self.stages.items() if k not in chain and k != self.stages[k][4]]
                self.ask("megastructures", "mega_next", key, base + 1, m, dlc,
                         _sentence(f"¿Qué etapa sigue a {names['es']}?", f"Which stage comes after {names['en']}?",
                                   f"「{names['jp']}」の次の段階はどれ？"),
                         self.stages[nk][1], cands,
                         _sentence(f"Después de {names['es']} se construye {self.stages[nk][1]['es']}.",
                                   f"{names['en']} is followed by {self.stages[nk][1]['en']}.",
                                   f"「{names['jp']}」の次は「{self.stages[nk][1]['jp']}」です。"), pool=20, icon=icon)
            # build time
            days = m.get("build_time")
            if isinstance(days, int) and days > 0:
                pool = near_values(days, [s[0]["build_time"] for s in self.stages.values() if isinstance(s[0].get("build_time"), int)]
                                   + [360, 720, 1080, 1440, 1800, 2400, 3600, 4800])
                wrong = self.b.rng("megastructures", "mega_time", key).sample(pool, 3)
                self.b.add("megastructures", "mega_time", key, 5, m, dlc,
                           _sentence(f"¿Cuántos días tarda en construirse {names['es']}?",
                                     f"How many days does {names['en']} take to build?",
                                     f"「{names['jp']}」の建設日数は？"),
                           gq.same(str(days)), [gq.same(str(v)) for v in wrong],
                           _sentence(f"{names['es']} tarda {days} días en construirse (tiempo base).",
                                     f"{names['en']} takes {days} days to build (base time).",
                                     f"「{names['jp']}」の建設には{days}日かかります（基本値）。"), icon)
            # cost and upkeep: only when the cost has no conditions
            for template, field, words in (("mega_cost", "cost", ("el coste base de", "the base cost of", "の基本コスト")),
                                           ("mega_upkeep", "upkeep", ("el mantenimiento de", "the upkeep of", "の維持費"))):
                parts = ((m.get("resources") or {}).get(field) or [])
                if len(parts) != 1 or set(parts[0]) - set(m.get(field) or {}):
                    continue
                correct = cost_text(m.get(field) or {})
                if not correct:
                    continue
                others_ = []
                for k, s in self.stages.items():
                    p = (s[0].get("resources") or {}).get(field) or []
                    o = cost_text(s[0].get(field) or {}) if len(p) == 1 else None
                    if o and o["en"] != correct["en"] and o["en"] not in [x[1]["en"] for x in others_]:
                        others_.append((k, o))
                res = set(m.get(field))
                self.ask("megastructures", template, key, 4 if template == "mega_cost" else 5, m, dlc,
                         _sentence(f"¿Cuál es {words[0]} {names['es']}?", f"What is {words[1]} {names['en']}?",
                                   f"「{names['jp']}」{words[2]}は？"),
                         correct, others_,
                         _sentence(f"{words[0][0].upper() + words[0][1:]} {names['es']} es {correct['es']}.",
                                   f"{words[1][0].upper() + words[1][1:]} {names['en']} is {correct['en']}.",
                                   f"「{names['jp']}」{words[2]}は{correct['jp']}です。"),
                         closeness=lambda k: set(self.stages[k][0].get(field) or {}) != res, pool=8, icon=icon)
            self.amounts("megastructures", "mega_amount", key, 4, dict(m, modifier=m.get("country_modifier")), dlc,
                         names, ("la megaestructura", "the megastructure", "巨大構造物"), MEGA_EFFECTS)


def generate(b):
    Components(b).generate()
    Megastructures(b).generate()
