"""Combat questions of T5201 (topic `combat`) on the data of 4.6.0: how a battle works and which
choice counters which, read from the extractor data sets already extracted for that version.

- Weapons (ship_components, the same pool as q_ships): damage against shields, armor and hull,
  shield and armor penetration, accuracy and tracking, and which weapon counters a defence, hits
  small ships or reaches farthest; point defence; combat computers and what each role improves.
- Hulls (ship_sizes): hull points, command points, speed and build time of the playable hulls,
  starbases and defence platforms; the toughest and fastest of four; guardians and the ships of
  each crisis or faction (named by the file that holds them).
- Choices of an empire that change combat (traditions, ascension perks, menace perks, civics,
  origins, ethics, species traits, commander traits on the council and war policies): which one
  raises or lowers an effect, and by how much.

Category (GDD §5.4, owner 2026-12-04): engineering the figures, physics the mechanics, society
armies, commanders, ethics, civics and war policies, unity traditions, ascension perks and the
enemies of the galaxy. Each (category, tier) keeps at most PER_CELL questions, taken in turn from
its templates by the hash of their id, so the four categories stay balanced in every tier.

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import generate_questions as gq
import q_crises
import q_relics
import q_species
from q_leaders import Pool
from q_ships import Components, near_values
from q_traditions import EFFECTS as TRADITION_EFFECTS

CAPS = {}
PER_CELL = 24  # combat questions per category and tier (T5201: at least 20)
TOPIC = "combat"
# Template → category (also in generate_questions.TEMPLATE_CATEGORY through CATEGORY)
CATEGORY = {
    **dict.fromkeys(("weapon_vs", "weapon_accuracy", "weapon_tracking", "weapon_penetration", "hull_points",
                     "command_points", "hull_speed", "hull_build_time", "guardian_hull", "combat_amount"),
                    "engineering"),
    **dict.fromkeys(("counter_shields", "counter_armor", "bypass_shields", "best_tracking", "longest_range",
                     "point_defense", "computer_raises", "toughest_hull", "fastest_hull"), "physics"),
    **dict.fromkeys(("civic_raises", "origin_raises", "ethic_raises", "species_raises", "trait_raises",
                     "policy_raises", "edict_raises"), "society"),
    **dict.fromkeys(("tradition_raises", "tree_raises", "perk_raises", "menace_raises", "guardian_is",
                     "faction_ship", "fauna_is", "guardian_toughest", "faction_toughest"), "unity"),
}
gq.TEMPLATE_CATEGORY.update(CATEGORY)

# Effects on combat, by group of modifier keys (the group's keys say the same thing):
# group → (keys, es, en, jp, is the value a share)
GROUPS = {
    "fire_rate": (("ship_fire_rate_mult",), "la cadencia de tiro de las naves", "ship fire rate", "艦船の発射速度", True),
    "weapon_damage": (("ship_weapon_damage",), "el daño de las armas de las naves", "ship weapon damage",
                      "艦船の兵器ダメージ", True),
    "speed": (("ship_speed_mult",), "la velocidad de las naves", "ship speed", "艦船の速度", True),
    "evasion": (("ship_evasion_mult", "ship_evasion_add"), "la evasión de las naves", "ship evasion", "艦船の回避率", None),
    "tracking": (("ship_tracking_add",), "el seguimiento de las armas", "weapon tracking", "兵器の追尾性能", None),
    "accuracy": (("ship_accuracy_add",), "la precisión de las armas", "weapon accuracy", "兵器の命中率", None),
    "range": (("ship_weapon_range_mult",), "el alcance de las armas", "weapon range", "兵器の射程", True),
    "engagement": (("ship_engagement_range_mult",), "el alcance de enfrentamiento", "engagement range", "交戦距離", True),
    "hull": (("ship_hull_mult",), "los puntos de casco de las naves", "ship hull points", "艦船の船体値", True),
    "armor": (("ship_armor_mult",), "el blindaje de las naves", "ship armor", "艦船の装甲", True),
    "shield": (("ship_shield_mult",), "los escudos de las naves", "ship shields", "艦船のシールド", True),
    "armor_hardening": (("ship_armor_hardening_add",), "el endurecimiento del blindaje", "armor hardening",
                        "装甲硬化", True),
    "shield_hardening": (("ship_shield_hardening_add",), "el endurecimiento de los escudos", "shield hardening",
                         "シールド硬化", True),
    "disengage": (("ship_disengage_chance_mult",), "la probabilidad de retirada de las naves",
                  "ship disengagement chance", "艦船の離脱確率", True),
    "bombardment": (("ship_orbital_bombardment_mult",), "el daño del bombardeo orbital", "orbital bombardment damage",
                    "軌道爆撃のダメージ", True),
    "vs_starbases": (("ship_damage_against_starbases_mult",), "el daño contra bases estelares",
                     "damage against starbases", "宇宙基地へのダメージ", True),
    "vs_rivals": (("damage_vs_rival_mult",), "el daño contra los rivales", "damage against rivals", "ライバルへのダメージ", True),
    "explosive_damage": (("weapon_type_explosive_weapon_damage_mult",), "el daño de las armas explosivas",
                         "explosive weapon damage", "爆発兵器のダメージ", True),
    "home_fire_rate": (("ship_home_territory_fire_rate_mult",), "la cadencia de tiro en territorio propio",
                       "fire rate in home territory", "領内での発射速度", True),
    "defense_platforms": (("starbase_defense_platform_capacity_add",), "el límite de plataformas de defensa por base estelar",
                          "the defense platform capacity of starbases", "宇宙基地の防衛プラットフォーム上限", False),
    "army_damage": (("army_damage_mult",), "el daño de los ejércitos", "army damage", "陸軍の攻撃力", True),
    "defense_army_damage": (("army_defense_damage_mult",), "el daño de los ejércitos de defensa",
                            "defense army damage", "防衛軍の攻撃力", True),
    "army_health": (("army_health",), "la salud de los ejércitos", "army health", "陸軍の体力", True),
    "naval_cap": (("country_naval_cap_mult", "country_naval_cap_add"), "la capacidad naval", "naval capacity",
                  "海軍許容量", None),
    "command_limit": (("command_limit_mult", "command_limit_add"), "el límite de mando", "the command limit",
                      "指揮上限", None),
    "commanders": (("country_commander_cap_add",), "el límite de comandantes", "the commander capacity",
                   "司令官の上限", False),
    "war_exhaustion": (("country_war_exhaustion_mult",), "el agotamiento bélico", "war exhaustion", "戦争疲弊", True),
    "starting_experience": (("ship_starting_experience_add",), "la experiencia inicial de las naves",
                            "the starting experience of ships", "艦船の初期経験値", None),
}
KEY_GROUP = {k: g for g, v in GROUPS.items() for k in v[0]}
# Keys that add a plain count the game shows as it is (the other plain additions are not shown as numbers)
COUNTS = {"country_naval_cap_add", "command_limit_add", "country_commander_cap_add", "starbase_defense_platform_capacity_add"}
# Keys whose amounts other modules already ask about for the same kind of item (no repeated questions)
ASKED_AMOUNTS = {
    "traditions": set(TRADITION_EFFECTS), "ascension_perks": set(TRADITION_EFFECTS),
    "menace_perks": set(q_crises.MENACE_EFFECTS), "species_traits": set(q_species.TRAIT_EFFECTS),
    "relics": set(q_relics.RELIC_EFFECTS),
}
# Amounts offered as wrong answers
SHARES = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.33, 0.4, 0.5, 0.75, 1.0)
FLATS = (1, 2, 3, 4, 5, 6, 8, 10, 15, 20)
# Damage against a defence: field → (es, en, jp)
VS = {"shield_damage": ("los escudos", "shields", "シールド"), "armor_damage": ("el blindaje", "armor", "装甲"),
      "hull_damage": ("el casco", "hull", "船体")}
PENETRATION = {"shield_penetration": ("de los escudos", "of shields", "シールド"),
               "armor_penetration": ("del blindaje", "of armor", "装甲")}
MULTS = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5)
# Hulls a player builds: id → minimum tier of a question about them
HULLS = {"corvette": 1, "destroyer": 1, "cruiser": 1, "battleship": 1, "frigate": 2, "titan": 2, "colossus": 3,
         "military_station_small": 2, "ion_cannon": 3, "starbase_outpost": 2, "starbase_starport": 2,
         "starbase_starhold": 2, "starbase_starfortress": 3, "starbase_citadel": 3}
# Files of ship sizes that hold the ships of one faction of the galaxy: file stem → key
# (the pirates file mixes two groups of ships and the Contingency file has a second "blue_" set: both left out)
FACTIONS = {"03_swarm_ships": "prethoryn", "05_extra_dimensional": "unbidden", "10_ai_ships": "contingency",
            "08_marauder_ships": "marauders", "04_fallen_empires": "fallen_empires"}
GUARDIANS = "11_leviathans"


def _s(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


def pct(v):
    return f"{v * 100:g} %"


def amount(value, share):
    return f"{value * 100:+g} %" if share else f"{value:+g}"


def walk_keys(value, out, field=""):
    """Every modifier key named in the modifier fields of an item (also under conditions and swaps)."""
    if isinstance(value, dict):
        for k, v in value.items():
            if "modifier" in field and isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append(k)
            walk_keys(v, out, k if "modifier" in k else field)
    elif isinstance(value, list):
        for v in value:
            walk_keys(v, out, field)


def share_of(group, key):
    share = GROUPS[group][4]
    return key.endswith("_mult") or key == "ship_weapon_damage" if share is None else share


class Combat(Pool):
    def __init__(self, b):
        super().__init__(b)
        self.techs = gq.usable_techs(self.d)
        self.weapons_all = Components(b)
        comps = self.weapons_all.comps
        self.weapons = {k: v for k, v in comps.items() if v[0]["template"] == "weapon" and v[0].get("stats")
                        and (v[0]["stats"].get("max_damage") or 0) > 0}
        self.out = []

    # ------------------------------------------------------------- helpers
    def add(self, template, key, tier, item, dlc, text, correct, wrong, why, icon=None):
        before = len(self.b.out)
        self.b.add(TOPIC, template, key, tier, item, dlc, text, correct, wrong, why, icon)
        self.out += self.b.out[before:]
        del self.b.out[before:]

    def choose(self, template, key, tier, item, dlc, text, correct, candidates, why, closeness=lambda k: 0, pool=30,
               icon=None):
        got = gq.pick(self.b.rng(TOPIC, template, key), correct, candidates, closeness, pool=pool)
        if got:
            self.add(template, key, tier, item, dlc, text, correct, [w[1] for w in got], why, icon)

    def numbers(self, template, key, tier, item, dlc, text, value, values, fmt, why, icon=None):
        pool = near_values(value, values)
        if len(pool) < 3:
            return
        wrong = self.b.rng(TOPIC, template, key).sample(pool, 3)
        self.add(template, key, tier, item, dlc, text, gq.same(fmt(value)), [gq.same(fmt(v)) for v in wrong], why(fmt(value)),
                 icon)

    def wtier(self, c, dlc, base):
        return self.weapons_all.tier(c, dlc, base)

    # ------------------------------------------------------------- weapons
    def weapon_figures(self):
        stats = {k: v[0]["stats"] for k, v in self.weapons.items()}
        for key, (c, n, dlc) in sorted(self.weapons.items()):
            s, icon = c["stats"], gq._icon(c)
            for field, (es, en, jp) in VS.items():
                v = s.get(field)
                if not isinstance(v, (int, float)) or v == 1:
                    continue
                self.numbers("weapon_vs", f"{key}.{field}", self.wtier(c, dlc, 1), c, dlc,
                             _s(f"¿Qué parte de su daño base hace el arma «{n['es']}» contra {es}?",
                                f"What share of its base damage does the weapon {n['en']} deal to {en}?",
                                f"兵器「{n['jp']}」は{jp}に対して基本ダメージの何％を与える？"),
                             v, [x.get(field) for x in stats.values() if isinstance(x.get(field), (int, float))] + list(MULTS),
                             pct, lambda t: _s(f"El arma «{n['es']}» hace un {t} de su daño contra {es}.",
                                               f"{n['en']} deals {t} of its damage to {en}.",
                                               f"「{n['jp']}」は{jp}に基本ダメージの{t}を与えます。"), icon)
            for field, (es, en, jp) in PENETRATION.items():
                v = s.get(field)
                if not isinstance(v, (int, float)) or v <= 0:
                    continue
                self.numbers("weapon_penetration", f"{key}.{field}", self.wtier(c, dlc, 3), c, dlc,
                             _s(f"¿Qué parte {es} atraviesa el arma «{n['es']}»?",
                                f"What share {en} does the weapon {n['en']} go through?",
                                f"兵器「{n['jp']}」の{jp}貫通率は？"),
                             v, [x.get(field) for x in stats.values() if isinstance(x.get(field), (int, float))]
                             + [0.1, 0.25, 0.5, 0.75, 1.0], pct,
                             lambda t: _s(f"El arma «{n['es']}» atraviesa un {t} {es}.", f"{n['en']} goes through {t} {en}.",
                                          f"「{n['jp']}」の{jp}貫通率は{t}です。"), icon)
            for template, field, words in (("weapon_accuracy", "accuracy", ("precisión", "accuracy", "命中率")),
                                           ("weapon_tracking", "tracking", ("seguimiento", "tracking", "追尾性能"))):
                v = s.get(field)
                if not isinstance(v, (int, float)) or v <= 0:
                    continue
                self.numbers(template, key, self.wtier(c, dlc, 2), c, dlc,
                             _s(f"¿Qué {words[0]} base tiene el arma «{n['es']}»?",
                                f"What is the base {words[1]} of the weapon {n['en']}?",
                                f"兵器「{n['jp']}」の基本{words[2]}は？"),
                             v, [x.get(field) for x in stats.values() if isinstance(x.get(field), (int, float)) and x[field] > 0]
                             + [0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 1.0], pct,
                             lambda t: _s(f"El arma «{n['es']}» tiene un {t} de {words[0]} base.",
                                          f"{n['en']} has a base {words[1]} of {t}.",
                                          f"「{n['jp']}」の基本{words[2]}は{t}です。"), icon)

    def weapon_mechanics(self):
        W = self.weapons
        st = lambda k, f: W[k][0]["stats"].get(f) or 0
        # A defence and the weapons that deal more (correct) or less (wrong) damage to it
        for template, field, pen, words in (
                ("counter_shields", "shield_damage", "shield_penetration",
                 ("escudos muy potentes y poco blindaje", "very strong shields and little armor", "強力なシールドと薄い装甲",
                  "los escudos", "shields", "シールド")),
                ("counter_armor", "armor_damage", "armor_penetration",
                 ("mucho blindaje y escudos débiles", "heavy armor and weak shields", "厚い装甲と弱いシールド",
                  "el blindaje", "armor", "装甲"))):
            weak = [k for k in W if st(k, field) < 1 and st(k, pen) == 0]
            for key, (c, n, dlc) in sorted(W.items()):
                if st(key, field) <= 1 or st(key, pen) >= 1:
                    continue
                cands = [(k, W[k][1]) for k in weak]
                v = st(key, field)
                self.choose(template, key, self.wtier(c, dlc, 1), c, dlc,
                            _s(f"La flota enemiga tiene {words[0]}. ¿Cuál de estas armas hace daño extra contra {words[3]}?",
                               f"The enemy fleet has {words[1]}. Which of these weapons deals extra damage to {words[4]}?",
                               f"敵艦隊は{words[2]}を持つ。次のうち{words[5]}に追加ダメージを与える兵器はどれ？"),
                            n, cands,
                            _s(f"El arma «{n['es']}» hace un {pct(v)} de su daño contra {words[3]}; las otras, menos del 100 %.",
                               f"{n['en']} deals {pct(v)} of its damage to {words[4]}; the others, less than 100 %.",
                               f"「{n['jp']}」は{words[5]}に基本ダメージの{pct(v)}を与えます。他は100 %未満です。"),
                            closeness=lambda k, c=c: W[k][0]["size"] != c["size"], pool=12, icon=gq._icon(c))
        # Weapons that ignore shields
        blocked = [k for k in W if st(k, "shield_penetration") == 0]
        for key, (c, n, dlc) in sorted(W.items()):
            if st(key, "shield_penetration") < 1:
                continue
            self.choose("bypass_shields", key, self.wtier(c, dlc, 2), c, dlc,
                        _s("¿Cuál de estas armas ignora por completo los escudos?",
                           "Which of these weapons ignores shields completely?",
                           "次のうちシールドを完全に無視する兵器はどれ？"),
                        n, [(k, W[k][1]) for k in blocked],
                        _s(f"El arma «{n['es']}» atraviesa el 100 % de los escudos; las otras no atraviesan nada.",
                           f"{n['en']} goes through 100 % of shields; the others go through none.",
                           f"「{n['jp']}」のシールド貫通率は100 %で、他は0 %です。"),
                        closeness=lambda k, c=c: W[k][0]["size"] != c["size"], pool=12, icon=gq._icon(c))
        # Best tracking (hits small, evasive ships) and longest range: clear margins only
        for template, field, margin, words in (
                ("best_tracking", "tracking", 0.2,
                 ("Para acertar a naves pequeñas y evasivas hace falta seguimiento. ¿Cuál de estas armas tiene al menos "
                  "un {v} de seguimiento?",
                  "Hitting small, evasive ships takes tracking. Which of these weapons has at least {v} tracking?",
                  "小型で回避率の高い艦に命中させるには追尾性能が必要だ。次のうち追尾性能が{v}以上の兵器はどれ？",
                  "seguimiento", "tracking", "追尾性能")),
                ("longest_range", "range", 20,
                 ("¿Cuál de estas armas tiene un alcance de al menos {v}?", "Which of these weapons has a range of at least {v}?",
                  "次のうち射程が{v}以上の兵器はどれ？", "alcance", "range", "射程"))):
            for key, (c, n, dlc) in sorted(W.items()):
                v = st(key, field)
                if v <= 0:
                    continue
                cands = [(k, W[k][1]) for k in W if 0 < st(k, field) <= v - margin]
                fmt = pct if field == "tracking" else (lambda x: f"{x:g}")
                self.choose(template, key, self.wtier(c, dlc, 2), c, dlc, _s(*(w.format(v=fmt(v)) for w in words[:3])),
                            n, cands,
                            _s(f"El arma «{n['es']}» tiene {fmt(v)} de {words[3]}; las otras, como mucho {fmt(v - margin)}.",
                               f"{n['en']} has {fmt(v)} {words[4]}; the others have {fmt(v - margin)} at most.",
                               f"「{n['jp']}」の{words[5]}は{fmt(v)}で、他は最大{fmt(v - margin)}です。"),
                            closeness=lambda k: -st(k, field), pool=10, icon=gq._icon(c))
        # Point defence
        normal = [(k, v[1]) for k, v in W.items() if "weapon_type_point_defense" not in (v[0].get("tags") or [])]
        for key, (c, n, dlc) in sorted(W.items()):
            if "weapon_type_point_defense" not in (c.get("tags") or []):
                continue
            self.choose("point_defense", key, self.wtier(c, dlc, 1), c, dlc,
                        _s("¿Cuál de estos componentes es de defensa de punto (derriba misiles y naves de ataque)?",
                           "Which of these components is point defense (it shoots down missiles and strike craft)?",
                           "次のうち点防御（ミサイルや艦載機を撃ち落とす）兵器はどれ？"),
                        n, normal,
                        _s(f"«{n['es']}» es un arma de defensa de punto; las otras son armas normales.",
                           f"{n['en']} is a point-defense weapon; the others are regular weapons.",
                           f"「{n['jp']}」は点防御兵器で、他は通常の兵器です。"), pool=60, icon=gq._icon(c))

    # ------------------------------------------------------------- combat computers
    def computers(self):
        items = [c for c in self.d.items("ship_components") if not c["hidden"] and c["file"].endswith("00_utilities_roles.txt")
                 and c["prerequisites"] and all(p in self.techs for p in c["prerequisites"])]
        names = self.unique("ship_components", [c["id"] for c in items])
        pool = {}
        for c in items:
            reliable, dlc = gq.condition_check(c, ("potential",))
            if c["id"] in names and reliable:
                tdlc = [d for p in c["prerequisites"] for d in self.techs[p][2]]
                effects = {KEY_GROUP[k]: v for f in ("modifier", "ship_modifier") for k, v in (c.get(f) or {}).items()
                           if k in KEY_GROUP and isinstance(v, (int, float)) and v}
                pool[c["id"]] = (c, names[c["id"]], list(dict.fromkeys(dlc + tdlc)), effects)
        for key, (c, n, dlc, effects) in sorted(pool.items()):
            obs = max(gq.tech_obscurity(self.techs[p][0]) for p in c["prerequisites"])
            for g, v in sorted(effects.items()):
                if g == "fire_rate" or v < 0:
                    continue  # nearly every computer raises fire rate
                es, en, jp = GROUPS[g][1:4]
                cands = [(k, x[1]) for k, x in pool.items() if g not in x[3]]
                self.choose("computer_raises", f"{key}.{g}", max(2, obs) + (1 if dlc else 0), c, dlc,
                            _s(f"¿Qué ordenador de combate aumenta {es}?", f"Which combat computer raises {en}?",
                               f"{jp}を上げる戦闘コンピューターはどれ？"),
                            n, cands,
                            _s(f"«{n['es']}» aumenta {es}; los otros no.", f"{n['en']} raises {en}; the others do not.",
                               f"「{n['jp']}」は{jp}を上げますが、他は上げません。"), pool=30, icon=gq._icon(c))

    # ------------------------------------------------------------- hulls
    def hulls(self):
        sizes = self.d.by_id("ship_sizes")
        names = {k: self.d.label("ship_sizes", k) for k in HULLS if k in sizes}
        hulls = {k: (sizes[k], n) for k, n in names.items() if n}
        # other sizes with the same English name (event ships called "Corvette"): their values are never wrong answers
        alike = {}
        for s in sizes.values():
            n = self.d.label("ship_sizes", s["id"])
            if n:
                alike.setdefault(n["en"].casefold(), []).append(s)
        same_name = lambda k, field: {x.get(field) for x in alike.get(hulls[k][1]["en"].casefold(), [])}
        # template, field, tiers added, question (es, en, jp) and answer sentence, with {n} the name and {t} the value
        figures = (
            ("hull_points", "max_hitpoints", 0,
             ("¿Cuántos puntos de casco base tiene «{n}»?", "How many base hull points does the {n} have?", "「{n}」の基本船体値は？"),
             ("«{n}» tiene {t} puntos de casco base.", "The {n} has {t} base hull points.", "「{n}」の基本船体値は{t}です。")),
            ("command_points", "fleet_slot_size", 0,
             ("¿Cuántos puntos del límite de mando de una flota ocupa «{n}»?",
              "How many points of a fleet's command limit does the {n} take?", "「{n}」が占める艦隊の指揮上限ポイントは？"),
             ("Puntos de mando que ocupa «{n}»: {t}.", "The {n} takes {t} command points.", "「{n}」は指揮上限ポイントを{t}占めます。")),
            ("hull_speed", "max_speed", 1,
             ("¿Qué velocidad base tiene «{n}»?", "What is the base speed of the {n}?", "「{n}」の基本速度は？"),
             ("«{n}» tiene una velocidad base de {t}.", "The {n} has a base speed of {t}.", "「{n}」の基本速度は{t}です。")),
            ("hull_build_time", "base_buildtime", 2,
             ("¿Cuántos días tarda en construirse «{n}» (tiempo base)?", "How many days does the {n} take to build (base time)?",
              "「{n}」の基本建造日数は？"),
             ("«{n}» tarda {t} días en construirse (tiempo base).", "The {n} takes {t} days to build (base time).",
              "「{n}」の基本建造日数は{t}日です。")),
        )
        for template, field, extra, ask, say in figures:
            values = [s.get(field) for s, _ in hulls.values() if isinstance(s.get(field), (int, float)) and s[field] > 0]
            for key, (s, n) in sorted(hulls.items()):
                v = s.get(field)
                if not isinstance(v, (int, float)) or v <= 0:
                    continue
                if template == "hull_speed" and key.startswith(("starbase", "military_station", "ion_cannon")):
                    continue
                if template == "command_points" and key.startswith("starbase"):
                    continue
                pool_values = values + ([1, 2, 3, 4, 6, 8, 16] if field == "fleet_slot_size" else [])
                pool_values = [x for x in pool_values if x == v or x not in same_name(key, field)]
                self.numbers(template, key, HULLS[key] + extra, s, s.get("dlc") or [],
                             {lang: ask[i].format(n=n[lang]) for i, lang in enumerate(("es", "en", "jp"))},
                             v, pool_values, lambda x: f"{x:g}",
                             lambda t: {lang: say[i].format(n=n[lang], t=t) for i, lang in enumerate(("es", "en", "jp"))})
        ships = {k: v for k, v in hulls.items() if not k.startswith(("starbase", "military_station", "ion_cannon"))}
        for template, field, words in (
                ("toughest_hull", "max_hitpoints", ("al menos {v} puntos de casco base", "at least {v} base hull points",
                                                    "基本船体値が{v}以上の")),
                ("fastest_hull", "max_speed", ("una velocidad base de al menos {v}", "a base speed of at least {v}",
                                               "基本速度が{v}以上の"))):
            for key, (s, n) in sorted(ships.items()):
                v = s.get(field) or 0
                cands = [(k, x[1]) for k, x in ships.items() if (x[0].get(field) or 0) < v]
                self.choose(template, key, HULLS[key], s, [],
                            _s(f"¿Cuál de estas naves tiene {words[0].format(v=f'{v:g}')}?",
                               f"Which of these ships has {words[1].format(v=f'{v:g}')}?",
                               f"次のうち{words[2].format(v=f'{v:g}')}艦船はどれ？"),
                            n, cands,
                            _s(f"«{n['es']}»: {v:g}; las otras tienen menos.", f"The {n['en']}: {v:g}; the others have less.",
                               f"「{n['jp']}」は{v:g}で、他はそれより低いです。"), pool=6)

    # ------------------------------------------------------------- enemies of the galaxy
    def enemies(self):
        sizes = self.d.items("ship_sizes")
        stem = lambda s: s["file"].split("/")[-1][:-4]
        mil = [s for s in sizes if s["class"] in ("shipclass_military", "shipclass_military_station", "shipclass_military_special")]
        names = self.unique("ship_sizes", [s["id"] for s in mil])
        guardians = {s["id"]: (s, names[s["id"]]) for s in mil if stem(s) == GUARDIANS and s["id"] in names}
        regular = [(k, names[k]) for k in HULLS if k in names]
        for key, (s, n) in sorted(guardians.items()):
            self.choose("guardian_is", key, 4, s, [],
                        _s("¿Cuál de estos no lo construye ningún imperio, sino que se encuentra en la galaxia?",
                           "Which of these is not built by any empire but found in the galaxy?",
                           "次のうち帝国が建造するものではなく、銀河で遭遇する存在はどれ？"),
                        n, regular,
                        _s(f"«{n['es']}» es una de las entidades de la galaxia (como los guardianes); las otras son naves "
                           f"y estaciones que construye un imperio.",
                           f"The {n['en']} is one of the entities of the galaxy (like the guardians); the others are ships "
                           f"and stations an empire builds.",
                           f"「{n['jp']}」は銀河の存在（ガーディアンなど）の一つで、他は帝国が建造する艦船や施設です。"), pool=20)
            hp = s.get("max_hitpoints")
            if isinstance(hp, (int, float)) and hp > 0:
                self.numbers("guardian_hull", key, 5, s, [],
                             _s(f"¿Cuántos puntos de casco tiene «{n['es']}»?",
                                f"How many hull points does the {n['en']} have?",
                                f"「{n['jp']}」の船体値は？"),
                             hp, [x[0]["max_hitpoints"] for x in guardians.values() if x[0].get("max_hitpoints")]
                             + [10000, 25000, 75000, 125000], lambda x: f"{x:g}",
                             lambda t: _s(f"«{n['es']}» tiene {t} puntos de casco.", f"The {n['en']} has {t} hull points.",
                                          f"「{n['jp']}」の船体値は{t}です。"))
        # space fauna: the wild creatures of the galaxy
        fauna = {s["id"]: (s, names[s["id"]]) for s in mil if s["id"] in names
                 and s.get("ship_category") in ("space_amoeba", "tiyanki", "crystalline_entity")}
        for key, (s, n) in sorted(fauna.items()):
            self.choose("fauna_is", key, 2 if s.get("prerequisites") else 1, s, [],
                        _s("¿Cuál de estas es una criatura de la fauna espacial?", "Which of these is a space fauna creature?",
                           "次のうち宇宙生物はどれ？"),
                        n, regular,
                        _s(f"«{n['es']}» es fauna espacial; las otras son naves y estaciones que construye un imperio.",
                           f"The {n['en']} is space fauna; the others are ships and stations an empire builds.",
                           f"「{n['jp']}」は宇宙生物で、他は帝国が建造する艦船や施設です。"), pool=20)
        faction = {s["id"]: FACTIONS[stem(s)] for s in mil if stem(s) in FACTIONS and s["id"] in names
                   and not s["id"].startswith("blue_")}
        # the toughest of four guardians, or of four ships of the factions
        for template, group, tier in (("guardian_toughest", guardians, 3),
                                      ("faction_toughest", {k: (self.d.by_id("ship_sizes")[k], names[k]) for k in faction}, 4)):
            for key, (s, n) in sorted(group.items()):
                v = s.get("max_hitpoints") or 0
                cands = [(k, x[1]) for k, x in group.items() if 0 < (x[0].get("max_hitpoints") or 0) <= v * 0.8]
                self.choose(template, key, tier, s, [],
                            _s(f"¿Cuál de estos tiene al menos {v:g} puntos de casco?",
                               f"Which of these has at least {v:g} hull points?",
                               f"次のうち船体値が{v:g}以上なのはどれ？"),
                            n, cands,
                            _s(f"«{n['es']}» tiene {v:g} puntos de casco; los otros, como mucho {v * 0.8:g}.",
                               f"The {n['en']} has {v:g} hull points; the others, {v * 0.8:g} at most.",
                               f"「{n['jp']}」の船体値は{v:g}で、他は最大{v * 0.8:g}です。"), pool=8)
        for key, f in sorted(faction.items()):
            s = self.d.by_id("ship_sizes")[key]
            n = names[key]
            mates = sorted(k for k, g in faction.items() if g == f and k != key)
            for mate in mates[:2]:
                m = names[mate]
                cands = [(k, names[k]) for k, g in faction.items() if g != f]
                self.choose("faction_ship", f"{key}.{mate}", 5 if f in ("prethoryn", "unbidden", "contingency") else 3, s, [],
                            _s(f"¿Cuál de estas naves lucha en el mismo bando que «{n['es']}»?",
                               f"Which of these ships fights on the same side as the {n['en']}?",
                               f"次のうち「{n['jp']}」と同じ勢力に属する艦船はどれ？"),
                            m, cands,
                            _s(f"«{n['es']}» y «{m['es']}» son naves del mismo bando (el mismo archivo del juego); las otras son de otros.",
                               f"The {n['en']} and the {m['en']} belong to the same side (the same game file); the others do not.",
                               f"「{n['jp']}」と「{m['jp']}」は同じ勢力の艦船です（同じゲームファイル）。他は別の勢力です。"),
                            pool=20)

    # ------------------------------------------------------------- choices of an empire
    def effects_of(self, item, fields):
        out = {}
        for f in fields:
            for k, v in (item.get(f) or {}).items():
                if k in KEY_GROUP and isinstance(v, (int, float)) and not isinstance(v, bool) and v:
                    out.setdefault(KEY_GROUP[k], (k, v))
        return out

    def choices(self, template, set_name, kind, pool, amounts=True):
        """pool: {id: (item, names, dlc, tier, effects)}; "which <kind> raises/lowers X" and its amounts."""
        asked = ASKED_AMOUNTS.get(set_name, set())
        for key, (item, n, dlc, tier, effects, _, _) in sorted(pool.items()):
            for g, (k, v) in sorted(effects.items()):
                es, en, jp = GROUPS[g][1:4]
                up = v > 0
                verb = ("aumenta", "raises", "上げる") if up else ("reduce", "lowers", "下げる")
                cands = [(x, p[1]) for x, p in pool.items() if g not in p[5]]
                share = share_of(g, k)
                shown = share or k in COUNTS
                if shown:
                    why = _s(f"«{n['es']}» cambia {es} en {amount(v, share)}; las otras opciones no lo cambian.",
                             f"{n['en']} changes {en} by {amount(v, share)}; the other options do not change it.",
                             f"「{n['jp']}」は{jp}を{amount(v, share)}変えます。他の選択肢は変えません。")
                else:
                    why = _s(f"«{n['es']}» {verb[0]} {es}; las otras opciones no lo cambian.",
                             f"{n['en']} {verb[1]} {en}; the other options do not change it.",
                             f"「{n['jp']}」は{jp}を{verb[2][:-1]}ます。他の選択肢は変えません。")
                self.choose(template, f"{key}.{g}", tier, item, dlc,
                            _s(f"¿Qué {kind[0]} {verb[0]} {es}?", f"Which {kind[1]} {verb[1]} {en}?",
                               f"{jp}を{verb[2]}{kind[2]}はどれ？"),
                            n, cands, why, pool=40, icon=gq._icon(item))
                if not amounts or k in asked or not shown or k in pool[key][6]:
                    continue
                values = [(w if v > 0 else -w) for w in (SHARES if share else FLATS)]
                pool_values = sorted(set(values) - {v}, key=lambda w: (abs(w - v), w))[:5]
                wrong = self.b.rng(TOPIC, "combat_amount", f"{set_name}.{key}.{k}").sample(pool_values, 3)
                self.add("combat_amount", f"{set_name}.{key}.{k}", max(tier, 3) + 1, item, dlc,
                         _s(f"¿Cuánto cambia {es} {kind[3]} «{n['es']}»?", f"By how much does the {kind[1]} {n['en']} change {en}?",
                            f"{kind[2]}「{n['jp']}」は{jp}をどれだけ変える？"),
                         gq.same(amount(v, share)), [gq.same(amount(w, share)) for w in wrong],
                         _s(f"«{n['es']}» cambia {es} en {amount(v, share)} (efecto base).",
                            f"{n['en']} changes {en} by {amount(v, share)} (base effect).",
                            f"「{n['jp']}」の基本効果は{jp}{amount(v, share)}です。"), gq._icon(item))

    def pool_of(self, set_name, items, fields, tier_of, cond=("potential",)):
        names = self.unique(set_name, [x["id"] for x in items])
        out = {}
        for x in items:
            if x["id"] not in names:
                continue
            reliable, dlc = gq.condition_check(x, cond)
            effects = self.effects_of(x, fields)
            if reliable:
                keys = []
                walk_keys(x, keys)
                mentions = {KEY_GROUP[k] for k in keys if k in KEY_GROUP}
                twice = {k for k in keys if keys.count(k) > 1}  # also under a condition: no amount question
                out[x["id"]] = (x, names[x["id"]], dlc, tier_of(x, dlc), effects, mentions, twice)
        return out

    def society(self):
        civics = [c for c in self.d.items("civics") if gq.playable(c)]
        self.choices("civic_raises", "civics", ("civismo", "civic", "国是", "el civismo"),
                     self.pool_of("civics", civics, ("modifier",), lambda c, dlc: gq.civic_obscurity(c), gq.CIVIC_FIELDS))
        origins = [c for c in self.d.items("origins") if gq.playable(c)]
        self.choices("origin_raises", "origins", ("origen", "origin", "起源", "el origen"),
                     self.pool_of("origins", origins, ("modifier",), lambda c, dlc: 4 if dlc else 3, gq.CIVIC_FIELDS))
        ethics = [e for e in self.d.items("ethics") if e["id"] != "ethic_gestalt_consciousness"]
        self.choices("ethic_raises", "ethics", ("ética", "ethic", "倫理観", "la ética"),
                     self.pool_of("ethics", ethics, ("modifier", "country_modifier"), lambda e, dlc: 1, ()))
        traits = [t for t in self.d.items("species_traits") if t.get("initial")]
        self.choices("species_raises", "species_traits", ("rasgo de especie", "species trait", "種族特性", "el rasgo"),
                     self.pool_of("species_traits", traits, ("modifier",), lambda t, dlc: 3 if dlc else 2,
                                  ("species_potential_add", "species_possible_add")))
        gained = [t for t in self.d.items("species_traits") if not t.get("initial")]
        self.choices("species_raises", "species_traits", ("rasgo de especie", "species trait", "種族特性", "el rasgo"),
                     self.pool_of("species_traits", gained, ("modifier",), lambda t, dlc: 5 if dlc else 4,
                                  ("species_potential_add", "species_possible_add")))
        commanders = [t for t in self.d.items("leader_traits") if t.get("leader_class") == ["commander"]]
        base_files = ("00_admiral_traits.txt", "00_general_traits.txt")
        self.choices("trait_raises", "leader_traits",
                     ("rasgo de comandante (en el consejo)", "commander trait (on the council)", "司令官の特性（評議会での効果）",
                      "el rasgo de comandante (en el consejo)"),
                     self.pool_of("leader_traits", commanders, ("councilor_modifier",),
                                  lambda t, dlc: min(5, 2 + (1 if dlc else 0) + (3 if t["file"].split("/")[-1] not in base_files else 0)),
                                  ("potential",)))
        edict_files = {"00_edicts.txt": 3, "01_campaigns.txt": 3, "02_ambitions.txt": 4}
        edict_tier = lambda e, dlc: min(5, edict_files.get(e["file"].split("/")[-1], 5) + (1 if dlc else 0))
        self.choices("edict_raises", "edicts", ("edicto", "edict", "布告", "el edicto"),
                     self.pool_of("edicts", self.d.items("edicts"), ("modifier",), edict_tier, ("potential", "allow")))
        for p in self.d.items("policies"):
            options = [o for o in p.get("options") or [] if self.effects_of(o, ("modifier",))]
            if not options:
                continue
            every = [dict(o, file=p["file"]) for o in p.get("options") or []]
            pool = self.pool_of("policies", every, ("modifier",), lambda o, dlc: 3 if dlc else 2, ("potential",))
            self.choices("policy_raises", "policies", ("opción de política", "policy option", "方針の選択肢", "la opción"), pool)

    def unity(self):
        trees = {c["id"]: c for c in self.d.items("tradition_categories")}
        items = [t for t in self.d.items("traditions") if t.get("kind") == "tradition" and t.get("category") in trees]
        tier_tr = lambda t, dlc: 2 if dlc else 1
        pool = self.pool_of("traditions", items, ("modifier",), tier_tr)
        tree_dlc = {k: gq.condition_check(c, ("potential",)) for k, c in trees.items()}
        pool = {k: (t, n, list(dict.fromkeys(dlc + tree_dlc[t["category"]][1])),
                    tier_tr(t, dlc + tree_dlc[t["category"]][1]), fx, m, tw)
                for k, (t, n, dlc, _, fx, m, tw) in pool.items() if tree_dlc[t["category"]][0]}
        self.choices("tradition_raises", "traditions", ("tradición", "tradition", "伝統", "la tradición"), pool)
        # trees: one whose traditions raise an effect, the others none
        tree_names = self.unique("tradition_categories", list(trees))
        tree_fx = {}
        tree_mentions = {}
        for k, (t, _, dlc, _, fx, m, _) in pool.items():
            tree_mentions.setdefault(t["category"], set()).update(m)
            for g, kv in fx.items():
                if kv[1] > 0:
                    tree_fx.setdefault(t["category"], {}).setdefault(g, (t, dlc))
        every = {k: (trees[k], tree_names[k], tree_mentions.get(k, set()))
                 for k in trees if k in tree_names and "always = no" not in (trees[k].get("potential") or "")}
        for k, fx in sorted(tree_fx.items()):
            if k not in every:
                continue
            for g, (t, dlc) in sorted(fx.items()):
                es, en, jp = GROUPS[g][1:4]
                n = tree_names[k]
                cands = [(x, p[1]) for x, p in every.items() if g not in p[2]]
                self.choose("tree_raises", f"{k}.{g}", 2 if dlc else 1, trees[k], dlc,
                            _s(f"¿Qué árbol de tradiciones tiene una tradición que aumenta {es}?",
                               f"Which tradition tree has a tradition that raises {en}?",
                               f"{jp}を上げる伝統を含む伝統ツリーはどれ？"),
                            n, cands,
                            _s(f"{n['es']} tiene una tradición que aumenta {es}; los otros árboles, ninguna.",
                               f"{n['en']} has a tradition that raises {en}; the other trees have none.",
                               f"「{n['jp']}」には{jp}を上げる伝統がありますが、他のツリーにはありません。"),
                            pool=30, icon=gq._icon(trees[k]))
        perks = self.d.items("ascension_perks")
        self.choices("perk_raises", "ascension_perks", ("ventaja de ascensión", "ascension perk", "アセンションパーク",
                                                         "la ventaja de ascensión"),
                     self.pool_of("ascension_perks", perks, ("modifier",), lambda p, dlc: 2 if dlc else 1,
                                  ("potential", "possible")))
        menace = self.d.items("menace_perks")
        self.choices("menace_raises", "menace_perks", ("ventaja de amenaza", "menace perk", "脅威パーク", "la ventaja de amenaza"),
                     self.pool_of("menace_perks", menace, ("modifier",), lambda p, dlc: 5, ("potential", "possible")))

    # ------------------------------------------------------------- selection
    def selected(self):
        cells = {}
        for q in self.out:
            cells.setdefault((q["category"], q["tier"]), {}).setdefault(q["id"].split(".")[1], []).append(q)
        chosen = []
        for cell, by_template in sorted(cells.items()):
            queues = {t: sorted(qs, key=lambda q: gq._hash(q["id"])) for t, qs in by_template.items()}
            taken = 0
            while taken < PER_CELL and any(queues.values()):
                for t in sorted(queues):
                    if queues[t] and taken < PER_CELL:
                        chosen.append(queues[t].pop(0))
                        taken += 1
        return chosen


def generate(b):
    c = Combat(b)
    c.weapon_figures()
    c.weapon_mechanics()
    c.computers()
    c.hulls()
    c.enemies()
    c.society()
    c.unity()
    b.out += c.selected()
