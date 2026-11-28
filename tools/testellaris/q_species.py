"""Templates of T4110 on the data of 4.6.0: species traits (common/traits, leader traits left out).

Only the traits a player can pick when creating a species (`initial = yes`, not `always = no`), of
the files whose content is known: the base files and the files named after a pack (which gives their
DLC). Traits only for lithoids are left out (the data names no Lithoids pack for them).

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import generate_questions as gq
from q_traditions import EFFECTS, Content

CAPS = {"is_species_trait": {1: 20, 2: 0}, "species_cost": 25, "species_opposite": {2: 3, 3: 25, 4: 25},
        "species_negative": {2: 8, 3: 8}, "species_dlc": 15, "species_amount": {4: 28, 5: 10},
        "species_archetype": {1: 20, 2: 0}, "species_not_initial": 40}
# (a 0 leaves a tier out: the society category of tier 2 is already the biggest, GDD §5.4)
# Trait files and the DLC their content needs (None: base game)
TRAIT_FILES = {
    "01_species_traits_habitability": None, "02_species_traits_basic_characteristics": None,
    "04_species_traits": None, "05_species_traits_robotic": None,
    "09_tox_traits": "Toxoids Species Pack", "10_species_traits_cyborg": "The Machine Age",
    "15_biogenesis_species_traits": "BioGenesis", "16_infernals_traits": "Infernals Species Pack",
    "17_shroud_species_traits": "Shadows of the Shroud", "18_nomads_species_traits": "Nomads",
}
# Modifiers of species traits in plain words (es, en, jp, share), besides those of q_traditions.EFFECTS
TRAIT_EFFECTS = {
    **EFFECTS,
    "logistic_growth_mult": ("el crecimiento de la población", "pop growth speed", "人口増加速度", True),
    "army_damage_mult": ("el daño de los ejércitos", "army damage", "陸軍の攻撃力", True),
    "army_health": ("la salud de los ejércitos", "army health", "陸軍の体力", True),
    "pop_housing_usage_mult": ("el uso de vivienda", "housing usage", "住宅の使用量", True),
    "pop_happiness": ("la felicidad", "happiness", "幸福度", True),
    "researcher_jobs_bonus_workforce_mult": ("la producción de los empleos de investigación",
                                             "the output of research jobs", "研究職の産出量", True),
    "worker_and_simple_drone_cat_bonus_workforce_mult": ("la producción de los empleos de trabajador",
                                                         "the output of worker jobs", "労働者の職業の産出量", True),
    "soldier_jobs_bonus_workforce_mult": ("la producción de los empleos de soldado", "the output of soldier jobs",
                                          "兵士の職業の産出量", True),
    "miner_jobs_bonus_workforce_mult": ("la producción de los empleos de minero", "the output of miner jobs",
                                        "鉱山労働者の職業の産出量", True),
    "farmer_jobs_bonus_workforce_mult": ("la producción de los empleos de granjero", "the output of farmer jobs",
                                         "農業従事者の職業の産出量", True),
    "technician_jobs_bonus_workforce_mult": ("la producción de los empleos de técnico",
                                             "the output of technician jobs", "技術者の職業の産出量", True),
    "pop_resettlement_cost_mult": ("el coste de reasentar población", "pop resettlement cost", "POPの移住コスト", True),
}
# Kinds of species a trait can be for, from its allowed archetypes (es, en, jp)
KINDS = {
    "organic": ("especies orgánicas", "organic species", "有機種族"),
    "robotic": ("robots y máquinas", "robots and machines", "ロボットと機械"),
}


def _sentence(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


def kind_of(t):
    a = set(t["allowed_archetypes"]) - {"PRESAPIENT"}
    if a and a <= {"BIOLOGICAL", "LITHOID"}:
        return "organic"
    if a and a <= {"ROBOT", "MACHINE"}:
        return "robotic"
    return None


class Traits(Content):
    def __init__(self, b):
        super().__init__(b)
        items = [t for t in self.d.items("species_traits")
                 if t["initial"] and "always = no" not in (t.get("species_potential_add") or "")
                 and t["file"].split("/")[-1][:-4] in TRAIT_FILES and t["allowed_archetypes"] != ["LITHOID"]]
        names = self.unique("species_traits", [t["id"] for t in self.d.items("species_traits")])
        self.traits = {}
        for t in items:
            if t["id"] not in names:
                continue
            reliable, dlc = gq.condition_check(t, ("species_potential_add", "species_possible_add"))
            if not reliable:
                continue
            pack = TRAIT_FILES[t["file"].split("/")[-1][:-4]]
            self.traits[t["id"]] = (t, names[t["id"]], list(dict.fromkeys(dlc + ([pack] if pack else []))))
        # traits a species only gets during a game (events, modification): not offered at creation
        self.later = {}
        for t in self.d.items("species_traits"):
            stem = t["file"].split("/")[-1][:-4]
            initial = t["initial"] and "always = no" not in (t.get("species_potential_add") or "")
            if initial or stem not in TRAIT_FILES or t["id"] not in names or t["id"] in self.traits:
                continue
            reliable, dlc = gq.condition_check(t, ("species_potential_add", "species_possible_add"))
            if reliable:
                pack = TRAIT_FILES[stem]
                self.later[t["id"]] = (t, names[t["id"]], list(dict.fromkeys(dlc + ([pack] if pack else []))))
        self.opposed = {}
        for t in self.d.items("species_traits"):
            for o in t.get("opposites") or []:
                self.opposed.setdefault(t["id"], set()).add(o)
                self.opposed.setdefault(o, set()).add(t["id"])

    def tier(self, t, dlc, base):
        return base + (1 if dlc else 0)

    def generate(self):
        others = {**self.unique("leader_traits", [x["id"] for x in self.d.items("leader_traits")]),
                  **self.unique("civics", [x["id"] for x in self.d.items("civics")])}
        taken = {n.casefold() for n in self.d.loc["en"]["species_traits"].values() if n}
        not_traits = [(k, n) for k, n in others.items() if n["en"].casefold() not in taken]
        dlc_names = {x["name"]: x["category"] for x in self.d.items("dlc") if x["affects_gameplay"]}
        for key, (t, names, dlc) in sorted(self.traits.items()):
            icon = gq._icon(t)
            kind = kind_of(t)
            same_kind = [(k, n) for k, (x, n, _) in self.traits.items() if k != key and kind_of(x) == kind]
            # which of these is a species trait
            self.ask("species", "is_species_trait", key, self.tier(t, dlc, 1), t, dlc,
                     _sentence("¿Cuál de estos es un rasgo de especie?", "Which of these is a species trait?",
                               "次のうち種族特性はどれ？"),
                     names, not_traits,
                     _sentence(f"{names['es']} es un rasgo de especie.", f"{names['en']} is a species trait.",
                               f"「{names['jp']}」は種族特性です。"), pool=400, icon=icon)
            # trait points
            cost = t.get("cost")
            if isinstance(cost, int) and cost != 0:
                pool = sorted({-3, -2, -1, 1, 2, 3, 4, 5} - {cost}, key=lambda v: (abs(v - cost), v))[:4]
                wrong = self.b.rng("species", "species_cost", key).sample(pool, 3)
                fmt = lambda v: f"{v:+d}"
                self.b.add("species", "species_cost", key, self.tier(t, dlc, 3), t, dlc,
                           _sentence(f"¿Cuántos puntos de rasgo cuesta el rasgo {names['es']}?",
                                     f"How many trait points does the trait {names['en']} cost?",
                                     f"特性「{names['jp']}」の特性ポイントのコストは？"),
                           gq.same(fmt(cost)), [gq.same(fmt(v)) for v in wrong],
                           _sentence(f"{names['es']} cuesta {cost} puntos de rasgo (los negativos los devuelven).",
                                     f"{names['en']} costs {cost} trait points (negative traits give points back).",
                                     f"「{names['jp']}」のコストは{cost}ポイントです（マイナスはポイントが戻ります）。"), icon)
            # a negative trait among positive ones
            if isinstance(cost, int) and cost < 0:
                good = [(k, n) for k, n in same_kind if isinstance(self.traits[k][0].get("cost"), int)
                        and self.traits[k][0]["cost"] > 0]
                self.ask("species", "species_negative", key, self.tier(t, dlc, 2), t, dlc,
                         _sentence("¿Cuál de estos rasgos de especie es negativo?",
                                   "Which of these species traits is a negative one?",
                                   "次のうちマイナスの種族特性はどれ？"),
                         names, good,
                         _sentence(f"{names['es']} es un rasgo negativo: devuelve {-cost} puntos de rasgo.",
                                   f"{names['en']} is a negative trait: it gives back {-cost} trait points.",
                                   f"「{names['jp']}」はマイナスの特性で、特性ポイントが{-cost}戻ります。"), pool=60, icon=icon)
            # an opposite trait
            opp = sorted(o for o in self.opposed.get(key, ()) if o in self.traits)
            if opp:
                rng = self.b.rng("species", "species_opposite", key)
                oid = rng.choice(opp)
                onames = self.traits[oid][1]
                excluded = self.opposed.get(key, set()) | {key}
                cands = [(k, n) for k, n in same_kind if k not in excluded]
                all_o = [self.traits[o][1] for o in opp]
                self.ask("species", "species_opposite", key, self.tier(t, dlc + self.traits[oid][2], 2), t,
                         dlc + self.traits[oid][2],
                         _sentence(f"¿Qué rasgo no se puede tener a la vez que {names['es']}?",
                                   f"Which trait cannot be taken together with {names['en']}?",
                                   f"特性「{names['jp']}」と同時に選べない特性はどれ？"),
                         onames, cands,
                         _sentence(f"{names['es']} es incompatible con: {gq.lang_list(all_o, 'es')}.",
                                   f"{names['en']} cannot be combined with: {gq.lang_list(all_o, 'en')}.",
                                   f"「{names['jp']}」と両立しない特性：{gq.lang_list(all_o, 'jp')}。"), pool=40, icon=icon)
            # what kind of species can take it
            if kind:
                other = "robotic" if kind == "organic" else "organic"
                wrong_traits = [(k, n) for k, (x, n, _) in self.traits.items() if kind_of(x) == other]
                k_es, k_en, k_jp = KINDS[kind]
                self.ask("species", "species_archetype", key, self.tier(t, dlc, 1), t, dlc,
                         _sentence(f"¿Cuál de estos rasgos es para {k_es}?", f"Which of these traits is for {k_en}?",
                                   f"次のうち{k_jp}向けの特性はどれ？"),
                         names, wrong_traits,
                         _sentence(f"{names['es']} es un rasgo para {k_es}.", f"{names['en']} is a trait for {k_en}.",
                                   f"「{names['jp']}」は{k_jp}向けの特性です。"), pool=60, icon=icon)
            # which DLC adds it
            pack = TRAIT_FILES[t["file"].split("/")[-1][:-4]]
            if pack and dlc == [pack] and pack in dlc_names:
                cands = [(n, gq.same(n)) for n in dlc_names if n != pack]
                self.ask("species", "species_dlc", key, 3, t, dlc,
                         _sentence(f"¿Qué DLC añade el rasgo de especie {names['es']}?",
                                   f"Which DLC adds the species trait {names['en']}?",
                                   f"種族特性「{names['jp']}」を追加するDLCはどれ？"),
                         gq.same(pack), cands,
                         _sentence(f"{names['es']} necesita el DLC {pack}.", f"{names['en']} needs the DLC {pack}.",
                                   f"「{names['jp']}」にはDLC「{pack}」が必要です。"),
                         closeness=lambda k: dlc_names[k] != dlc_names[pack], pool=12, icon=icon)
            # amounts of its modifiers
            item = dict(t, triggered_modifier=t.get("triggered_planet_modifier") or [])
            self.amounts("species", "species_amount", key, self.tier(t, dlc, 4), item, dlc, names,
                         ("el rasgo", "the trait", "特性"), TRAIT_EFFECTS)


    def later_traits(self):
        initial = [(k, n) for k, (x, n, d) in self.traits.items() if not d]
        for key, (t, names, dlc) in sorted(self.later.items()):
            self.ask("species", "species_not_initial", key, 5, t, dlc,
                     _sentence("¿Cuál de estos rasgos de especie no se puede elegir al crear una especie?",
                               "Which of these species traits cannot be picked when creating a species?",
                               "次のうち種族の作成時に選べない種族特性はどれ？"),
                     names, initial,
                     _sentence(f"{names['es']} solo se consigue durante la partida, no al crear la especie.",
                               f"{names['en']} is only gained during a game, not when the species is created.",
                               f"「{names['jp']}」はゲーム中にのみ得られ、種族の作成時には選べません。"),
                     pool=100, icon=gq._icon(t))


def generate(b):
    t = Traits(b)
    t.generate()
    t.later_traits()
