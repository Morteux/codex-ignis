"""Templates of T4107 on the data of 4.6.0: tradition trees and traditions, ascension perks,
planetary decisions and the ambitions among the edicts.

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import generate_questions as gq
from pdx.parser import Block, parse
from q_leaders import FILE_DLC, Pool

CAPS = {
    "is_perk": 15, "is_tree": 12, "is_decision": 15, "tree_of": 15, "tradition_in": 20, "tree_dlc": 12,
    "perk_dlc": 15, "perk_technology": 12, "technology_perk": 10, "perk_count": 8, "perk_amount": 20,
    "tradition_amount": 15, "ambition_effect": 12, "ambition_amount": 12, "decision_resource": 15,
    "decision_cost": 20, "decision_dlc": 8,
}
# Decision files whose content is the base game or the pack the file is named after; the decisions
# of the other files may belong to a pack their conditions do not name, so they need a DLC trigger.
BASE_DECISIONS = ("resource_decisions", "political_decisions", "crime_decisions")
DECISION_DLC = {**FILE_DLC, "ancient_relics": "Ancient Relics Story Pack", "paragon": "Galactic Paragons",
                "first_contact": "First Contact Story Pack", "plantoids": "Plantoids Species Pack",
                "overlord": "Overlord", "federation": "Federations", "wilderness": "BioGenesis",
                "infernal": "Infernals Species Pack"}
# modifier → (es, en, jp, is the value a share): plain words, the data has no names of modifiers
EFFECTS = {
    "envoys_add": ("el número de enviados", "the number of envoys", "大使の数", False),
    "country_commander_cap_add": ("el límite de comandantes", "the commander capacity", "司令官の上限", False),
    "country_scientist_cap_add": ("el límite de científicos", "the scientist capacity", "科学者の上限", False),
    "country_official_cap_add": ("el límite de oficiales", "the official capacity", "役人の上限", False),
    "country_edict_fund_add": ("el fondo de edictos", "the edict fund", "布告資金", False),
    "country_naval_cap_add": ("la capacidad naval", "naval capacity", "海軍許容量", False),
    "country_naval_cap_mult": ("la capacidad naval", "naval capacity", "海軍許容量", True),
    "country_starbase_capacity_add": ("la capacidad de bases estelares", "the starbase capacity", "宇宙基地の上限", False),
    "country_unity_produces_mult": ("la producción de unidad", "unity output", "統合力の産出量", True),
    "country_minerals_produces_mult": ("la producción de minerales", "mineral output", "鉱物の産出量", True),
    "empire_size_pops_mult": ("el tamaño del imperio por población", "the empire size from pops", "POPによる帝国規模", True),
    "leaders_upkeep_mult": ("el mantenimiento de los líderes", "leader upkeep", "指導者の維持費", True),
    "leader_lifespan_add": ("la esperanza de vida de los líderes (en años)", "leader lifespan (in years)", "指導者の寿命（年）", False),
    "diplo_weight_mult": ("el peso diplomático", "diplomatic weight", "外交影響力", True),
    "ships_upkeep_mult": ("el mantenimiento de las naves", "ship upkeep", "艦船の維持費", True),
    "command_limit_mult": ("el límite de mando", "the command limit", "指揮上限", True),
    "planet_stability_add": ("la estabilidad", "stability", "安定度", False),
    "planet_jobs_worker_produces_mult": ("la producción de los empleos de trabajadores", "the output of worker jobs",
                                         "労働者の職業の産出量", True),
    "megastructure_build_speed_mult": ("la velocidad de construcción de megaestructuras",
                                       "megastructure build speed", "巨大構造物の建設速度", True),
    "rare_tech_draw_chance_mult": ("la probabilidad de que salgan tecnologías raras",
                                   "the chance to draw rare technologies", "レア技術の出現率", True),
    "deposit_blockers_cost_mult": ("el coste de eliminar obstáculos", "the cost of clearing blockers", "障害物の除去コスト", True),
    "council_agenda_progress_speed": ("el avance de las agendas del consejo", "council agenda speed",
                                      "評議会アジェンダの進行速度", True),
    "species_leader_exp_gain": ("la experiencia que ganan los líderes", "leader experience gain", "指導者の経験値獲得量", True),
    "planet_branch_offices_cost_mult": ("el coste de los edificios de sucursal", "branch office building cost",
                                        "支社の建造物コスト", True),
    "country_war_exhaustion_mult": ("el agotamiento bélico", "war exhaustion", "戦争疲弊", True),
    "ship_home_territory_fire_rate_mult": ("la cadencia de tiro en territorio propio",
                                           "fire rate in home territory", "領内での発射速度", True),
    "pop_government_ethic_attraction": ("la atracción de las éticas del gobierno", "governing ethics attraction",
                                        "政府の倫理観への支持", True),
    "num_tech_alternatives_add": ("el número de opciones de investigación", "the number of research alternatives",
                                  "研究の選択肢の数", False),
    "habitat_max_districts_add": ("el máximo de distritos de los hábitats", "the maximum districts of habitats",
                                  "居住地の区域上限", False),
    "planetary_ascension_cost_mult": ("el coste de la ascensión planetaria", "planetary ascension cost",
                                      "惑星アセンションのコスト", True),
    "country_trade_produces_mult": ("la producción de comercio", "trade output", "交易の産出量", True),
}
# Amounts offered as wrong answers, by kind of value
SHARES = (0.05, 0.1, 0.15, 0.2, 0.25, 0.33, 0.4, 0.5, 1.0)
FLATS = (1, 2, 3, 4, 5, 10, 20, 50, 100, 150, 200)


def _sentence(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


def amount(value, share):
    return f"{value * 100:+g} %" if share else f"{value:+g}"


def required_lines(text):
    """[(trigger, operator, value)] every empire must meet: the lines of a condition, also the ones
    inside `custom_tooltip` and `AND` blocks (not under OR, NOT…)."""
    try:
        block = parse(text or "")
    except Exception:  # noqa: BLE001 — an unreadable condition makes the item unusable
        return []
    out = []

    def walk(b):
        for k, op, v in b.entries:
            if not isinstance(v, Block):
                out.append((k, op, v))
            elif k in ("custom_tooltip", "AND"):
                walk(v)
    walk(block)
    return out


def modifier_keys(item):
    """Every modifier key an item names, in its modifier and in its conditional modifiers."""
    out = set(item.get("modifier") or {})
    for field in ("triggered_modifier", "triggered_country_modifier"):
        for t in item.get(field) or []:
            out |= set(t.get("modifier") or {})
    for s in item.get("swaps") or []:
        out |= set(s.get("modifier") or {})
    return out


class Content(Pool):
    def amounts(self, topic, template, key, tier, item, dlc, names, kind, effects=None):
        """"By how much does X change Y?" for the modifiers of an item that are stated only once."""
        effects = effects or EFFECTS
        conditional = modifier_keys(dict(item, modifier=None))
        for mod, value in sorted((item.get("modifier") or {}).items()):
            if mod not in effects or mod in conditional or not isinstance(value, (int, float)):
                continue
            es, en, jp, share = effects[mod]
            values = [v for v in (SHARES if share else FLATS)]
            pool = sorted({(v if value > 0 else -v) for v in values} - {value}, key=lambda v: (abs(v - value), v))[:5]
            qkey = f"{key}.{mod}"
            wrong = self.b.rng(topic, template, qkey).sample(pool, 3)
            self.b.add(topic, template, qkey, tier, item, dlc,
                       _sentence(f"¿Cuánto cambia {es} {kind[0]} «{names['es']}»?",
                                 f"By how much does {kind[1]} {names['en']} change {en}?",
                                 f"{kind[2]}「{names['jp']}」は{jp}をどれだけ変える？"),
                       gq.same(amount(value, share)), [gq.same(amount(v, share)) for v in wrong],
                       _sentence(f"«{names['es']}» cambia {es} en {amount(value, share)} (efecto base).",
                                 f"{names['en']} changes {en} by {amount(value, share)} (base effect).",
                                 f"「{names['jp']}」の基本効果は{jp}{amount(value, share)}です。"), gq._icon(item))


class Traditions(Content):
    def __init__(self, b):
        super().__init__(b)
        trees = [c for c in self.d.items("tradition_categories") if self.dlc_of("tradition_categories", c["id"], ("potential",)) is not None]
        names = self.unique("tradition_categories", [c["id"] for c in trees])
        self.trees = {c["id"]: (c, names[c["id"]], self.dlc_of("tradition_categories", c["id"], ("potential",)))
                      for c in trees if c["id"] in names and "always = no" not in (c.get("potential") or "")}
        items = [t for t in self.d.items("traditions") if t["kind"] == "tradition" and t["category"] in self.trees]
        tnames = self.unique("traditions", [t["id"] for t in items])
        self.traditions = {t["id"]: (t, tnames[t["id"]]) for t in items if t["id"] in tnames}
        perks = [p for p in self.d.items("ascension_perks")
                 if self.dlc_of("ascension_perks", p["id"], ("potential", "possible")) is not None]
        pnames = self.unique("ascension_perks", [p["id"] for p in perks])
        self.perks = {p["id"]: (p, pnames[p["id"]], self.dlc_of("ascension_perks", p["id"], ("potential", "possible")))
                      for p in perks if p["id"] in pnames}

    def all_names(self, set_name):
        return {n.casefold() for n in self.d.loc["en"].get(set_name, {}).values() if n}

    def recognise(self):
        """Tier 1: is it an ascension perk or a tradition tree?"""
        perk_names, tree_names = self.all_names("ascension_perks"), self.all_names("tradition_categories")
        others = [(k, v[1]) for k, v in self.trees.items()] + [(k, v[1]) for k, v in self.traditions.items()]
        others = [(k, n) for k, n in others if n["en"].casefold() not in perk_names]
        for key, (p, names, dlc) in self.perks.items():
            self.ask("traditions", "is_perk", key, 1, p, dlc,
                     _sentence("¿Cuál de estas es una ventaja de ascensión?", "Which of these is an ascension perk?",
                               "次のうちアセンションパークはどれ？"),
                     names, others,
                     _sentence(f"{names['es']} es una ventaja de ascensión; las demás son tradiciones o árboles de tradiciones.",
                               f"{names['en']} is an ascension perk; the others are traditions or tradition trees.",
                               f"「{names['jp']}」はアセンションパークです。他は伝統や伝統ツリーです。"), pool=200)
        perks = [(k, v[1]) for k, v in self.perks.items() if v[1]["en"].casefold() not in tree_names]
        for key, (c, names, dlc) in self.trees.items():
            self.ask("traditions", "is_tree", key, 1, c, dlc,
                     _sentence("¿Cuál de estos es un árbol de tradiciones?", "Which of these is a tradition tree?",
                               "次のうち伝統ツリーはどれ？"),
                     names, perks,
                     _sentence(f"{names['es']} es un árbol de tradiciones; los demás son ventajas de ascensión.",
                               f"{names['en']} is a tradition tree; the others are ascension perks.",
                               f"「{names['jp']}」は伝統ツリーです。他はアセンションパークです。"), pool=60)

    def trees_and_traditions(self):
        for key, (t, names) in self.traditions.items():
            c, tree, dlc = self.trees[t["category"]]
            if gq.gives_away(tree, names):
                continue
            why = _sentence(f"{names['es']} es una tradición del árbol {tree['es']}.",
                            f"{names['en']} is a tradition of the {tree['en']} tree.",
                            f"「{names['jp']}」は伝統ツリー「{tree['jp']}」の伝統です。")
            others = [(k, v[1]) for k, v in self.trees.items() if k != t["category"] and v[1]["en"] != tree["en"]]
            self.ask("traditions", "tree_of", key, 3 if dlc else 2, t, dlc,
                     _sentence(f"¿A qué árbol de tradiciones pertenece {names['es']}?",
                               f"Which tradition tree does {names['en']} belong to?",
                               f"伝統「{names['jp']}」が属する伝統ツリーはどれ？"),
                     tree, others, why)
            cands = [(k, v[1]) for k, v in self.traditions.items() if v[0]["category"] != t["category"]
                     and not gq.gives_away(v[1], tree)]
            self.ask("traditions", "tradition_in", key, 3, t, dlc,
                     _sentence(f"¿Cuál de estas tradiciones pertenece al árbol {tree['es']}?",
                               f"Which of these traditions belongs to the {tree['en']} tree?",
                               f"伝統ツリー「{tree['jp']}」に含まれる伝統はどれ？"),
                     names, cands, why, pool=120)
            self.amounts("traditions", "tradition_amount", key, 5, t, dlc, names,
                         ("la tradición", "the tradition", "伝統"))

    def dlc_questions(self):
        dlcs = [x for x in self.d.items("dlc") if x["installed"] and x["affects_gameplay"]]
        known = {x["name"] for x in dlcs}
        for template, items, fields, es, en, jp in (
                ("tree_dlc", self.trees, ("potential",), "el árbol de tradiciones", "the tradition tree", "伝統ツリー"),
                ("perk_dlc", self.perks, ("potential", "possible"), "la ventaja de ascensión", "the ascension perk",
                 "アセンションパーク")):
            for key, (x, names, dlc) in items.items():
                one = gq.single_dlc(x, fields)
                if one not in known:
                    continue
                self.ask("traditions", template, key, 3, x, dlc,
                         _sentence(f"¿Qué DLC añade {es} {names['es']}?", f"Which DLC adds {en} {names['en']}?",
                                   f"{jp}「{names['jp']}」を追加するDLCはどれ？"),
                         gq.same(one), [(n, gq.same(n)) for n in sorted(known - set(x["dlc"]))],
                         _sentence(f"{names['es']} necesita el DLC {one}.", f"{names['en']} needs the DLC {one}.",
                                   f"「{names['jp']}」にはDLC「{one}」が必要です。"), pool=26, icon=gq._icon(x))

    def perk_requirements(self):
        techs = gq.usable_techs(self.d)
        needs = {k: [str(v) for t, _, v in required_lines(p.get("possible")) if t == "has_technology"]
                 for k, (p, _, _) in self.perks.items()}
        for key, (p, names, dlc) in self.perks.items():
            self.amounts("traditions", "perk_amount", key, 4, p, dlc, names,
                         ("la ventaja de ascensión", "the ascension perk", "アセンションパーク"))
            counts = [v for t, op, v in required_lines(p.get("possible"))
                      if t == "num_ascension_perks" and op == ">"]
            if len(counts) == 1 and isinstance(counts[0], int):
                before = counts[0] + 1
                self.b.add("traditions", "perk_count", key, 5, p, dlc,
                           _sentence(f"¿Cuántas ventajas de ascensión hay que tener, como mínimo, para elegir {names['es']}?",
                                     f"How many ascension perks must an empire already have to pick {names['en']}?",
                                     f"「{names['jp']}」を選ぶには、アセンションパークが最低いくつ必要？"),
                           gq.same(str(before)), [gq.same(str(n)) for n in range(0, 5) if n != before][:3],
                           _sentence(f"{names['es']} exige tener ya al menos {before} ventajas de ascensión.",
                                     f"{names['en']} needs at least {before} ascension perks first.",
                                     f"「{names['jp']}」を選ぶにはアセンションパークが{before}個以上必要です。"), gq._icon(p))
            if len(needs[key]) != 1 or needs[key][0] not in techs:
                continue
            tid = needs[key][0]
            tech, tnames, tdlc = techs[tid]
            if gq.gives_away(tnames, names):
                continue
            why = _sentence(f"{names['es']} requiere la tecnología {tnames['es']}.",
                            f"{names['en']} requires the technology {tnames['en']}.",
                            f"「{names['jp']}」には技術「{tnames['jp']}」が必要です。")
            others = [(k, v[1]) for k, v in techs.items() if k not in (p.get("possible") or "")
                      and not gq.gives_away(v[1], names)]
            self.ask("traditions", "perk_technology", key, 4, p, dlc + tdlc,
                     _sentence(f"¿Qué tecnología requiere la ventaja de ascensión {names['es']}?",
                               f"Which technology does the ascension perk {names['en']} require?",
                               f"アセンションパーク「{names['jp']}」に必要な技術はどれ？"),
                     tnames, others, why,
                     closeness=lambda k: (techs[k][0]["area"] != tech["area"], abs(techs[k][0]["tier"] - tech["tier"])))
            cands = [(k, v[1]) for k, v in self.perks.items()
                     if tid not in (v[0].get("possible") or "") and not gq.gives_away(v[1], tnames)]
            self.ask("traditions", "technology_perk", key, 4, p, dlc + tdlc,
                     _sentence(f"¿Cuál de estas ventajas de ascensión requiere la tecnología {tnames['es']}?",
                               f"Which of these ascension perks requires the technology {tnames['en']}?",
                               f"技術「{tnames['jp']}」が必要なアセンションパークはどれ？"),
                     names, cands, why, pool=60)


class Decisions(Content):
    def __init__(self, b):
        super().__init__(b)
        chosen = {}
        for x in self.d.items("decisions"):
            file = x["file"].split("/")[-1]
            dlc = self.dlc_of("decisions", x["id"], ("potential", "allow"))
            pack = [d for part, d in DECISION_DLC.items() if part in file]
            if dlc is None or "always = no" in (x.get("potential") or ""):
                continue
            if not (pack or dlc or any(part in file for part in BASE_DECISIONS)):
                continue
            chosen[x["id"]] = (x, list(dict.fromkeys(dlc + pack)))
        names = self.unique("decisions", chosen)
        self.decisions = {k: (x, names[k], dlc) for k, (x, dlc) in chosen.items() if k in names}

    def recognise(self):
        taken = {n.casefold() for n in self.d.loc["en"]["decisions"].values() if n}
        edicts = [(k, n) for k, n in self.unique("edicts", [e["id"] for e in self.d.items("edicts")]).items()
                  if n["en"].casefold() not in taken and not n["en"].startswith("Decree")]
        for key, (x, names, dlc) in self.decisions.items():
            self.ask("policies", "is_decision", key, 1, x, dlc,
                     _sentence("¿Cuál de estas es una decisión planetaria y no un edicto?",
                               "Which of these is a planetary decision and not an edict?",
                               "次のうち布告ではなく惑星の決定はどれ？"),
                     names, edicts,
                     _sentence(f"{names['es']} es una decisión planetaria; las otras son edictos.",
                               f"{names['en']} is a planetary decision; the others are edicts.",
                               f"「{names['jp']}」は惑星の決定で、他は布告です。"), pool=150)

    def costs(self):
        resources = self.unique("resources", [r["id"] for r in self.d.items("resources")])
        amounts = sorted({v for x, _, _ in self.decisions.values() for v in x["cost"].values()}
                         | {50, 100, 200, 250, 500, 1000, 2000})
        for key, (x, names, dlc) in self.decisions.items():
            parts = (x.get("resources") or {}).get("cost") or []
            if len(parts) != 1 or len(x["cost"]) != 1 or set(parts[0]) != set(x["cost"]):
                continue  # a cost with conditions or several resources
            (res, value), = x["cost"].items()
            if res not in resources or value <= 0:
                continue
            r = resources[res]
            why = _sentence(f"La decisión «{names['es']}» cuesta {value} de {r['es']}.",
                            f"The decision {names['en']} costs {value} {r['en']}.",
                            f"決定「{names['jp']}」のコストは{r['jp']}{value}です。")
            if not gq.gives_away(r, names):
                self.ask("policies", "decision_resource", key, 3, x, dlc,
                         _sentence(f"¿Con qué recurso se paga la decisión «{names['es']}»?",
                                   f"Which resource pays for the decision {names['en']}?",
                                   f"決定「{names['jp']}」のコストになる資源はどれ？"),
                         r, [(k, n) for k, n in resources.items() if k != res], why,
                         closeness=lambda k: k not in ("energy", "minerals", "food", "alloys", "unity", "influence",
                                                       "consumer_goods"), pool=7)
            near = sorted((v for v in amounts if v != value), key=lambda v: (abs(v - value), v))[:5]
            wrong = self.b.rng("policies", "decision_cost", key).sample(near, 3)
            self.b.add("policies", "decision_cost", key, 4, x, dlc,
                       _sentence(f"¿Qué cantidad de {r['es']} cuesta la decisión «{names['es']}»?",
                                 f"How much {r['en']} does the decision {names['en']} cost?",
                                 f"決定「{names['jp']}」に必要な{r['jp']}はいくつ？"),
                       gq.same(str(value)), [gq.same(str(v)) for v in wrong], why, resource=res)

    def dlc_questions(self):
        known = {x["name"] for x in self.d.items("dlc") if x["installed"] and x["affects_gameplay"]}
        for key, (x, names, dlc) in self.decisions.items():
            if len(dlc) != 1 or dlc[0] not in known or gq.gives_away(gq.same(dlc[0]), names):
                continue
            self.ask("policies", "decision_dlc", key, 3, x, dlc,
                     _sentence(f"¿De qué DLC es la decisión planetaria «{names['es']}»?",
                               f"Which DLC does the planetary decision {names['en']} come from?",
                               f"惑星の決定「{names['jp']}」はどのDLCの内容？"),
                     gq.same(dlc[0]), [(n, gq.same(n)) for n in sorted(known - set(dlc))],
                     _sentence(f"{names['es']} es contenido de {dlc[0]}.", f"{names['en']} is content of {dlc[0]}.",
                               f"「{names['jp']}」は「{dlc[0]}」の内容です。"), pool=26)


class Ambitions(Content):
    def generate(self):
        items = [e for e in self.d.items("edicts") if e["group"] == "ambitions"]
        reliable = {e["id"]: (e, self.dlc_of("edicts", e["id"], ("potential", "allow"))) for e in items}
        names = self.unique("edicts", [k for k, (_, dlc) in reliable.items() if dlc is not None])
        ambitions = {k: (reliable[k][0], names[k], reliable[k][1]) for k in names}
        # every name a wrong answer could be read as, with every effect of the ambitions sharing it
        effects_of = {}
        for e in items:
            n = self.d.label("edicts", e["id"])
            if n:
                effects_of.setdefault(n["en"], set()).update(modifier_keys(e))
        for key, (x, n, dlc) in ambitions.items():
            self.amounts("policies", "ambition_amount", key, 4, x, dlc, n, ("la ambición", "the ambition", "大望"))
            for mod in sorted(x.get("modifier") or {}):
                if mod not in EFFECTS:
                    continue
                es, en, jp, share = EFFECTS[mod]
                alike = {m for m, v in EFFECTS.items() if v[1] == en}
                cands = [(k, v[1]) for k, v in ambitions.items() if not effects_of[v[1]["en"]] & alike]
                value = x["modifier"][mod]
                self.ask("policies", "ambition_effect", f"{key}.{mod}", 3, x, dlc,
                         _sentence(f"¿Cuál de estas ambiciones cambia {es}?", f"Which of these ambitions changes {en}?",
                                   f"次の大望のうち{jp}を変えるのはどれ？"),
                         n, cands,
                         _sentence(f"«{n['es']}» cambia {es} en {amount(value, share)}.",
                                   f"{n['en']} changes {en} by {amount(value, share)}.",
                                   f"「{n['jp']}」は{jp}を{amount(value, share)}します。"), pool=11)


def generate(b):
    t = Traditions(b)
    t.recognise()
    t.trees_and_traditions()
    t.dlc_questions()
    t.perk_requirements()
    d = Decisions(b)
    d.recognise()
    d.costs()
    d.dlc_questions()
    Ambitions(b).generate()
