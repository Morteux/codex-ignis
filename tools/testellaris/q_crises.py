"""Templates of T4110 on the data of 4.6.0: the player crises and ambitions (common/crisis_paths,
crisis_levels, menace_perks and crisis_objectives) and the fallen empire types (common/fallen_empires).

The paths have no name of their own: the game names them through the ascension perk that starts
them (PATH_PERKS), whose DLC is the DLC of the path, its perks and its objectives. A perk or objective
listed in more than one path is not asked.

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import generate_questions as gq
from q_traditions import EFFECTS, Content

CAPS = {"menace_path": 30, "menace_level": 25, "menace_amount": 10, "objective_path": 20, "level_currency": 10,
        "path_currency": 6, "fe_ethic": 6, "fe_civic": 6, "fe_authority": 2}
# Crisis path → the ascension perk that starts it
PATH_PERKS = {
    "nemesis_path": "ap_become_the_crisis", "defender_path": "ap_defender_of_the_galaxy_nomads",
    "force_of_will_path": "ap_force_of_will", "cosmogenesis_path": "ap_cosmogenesis",
    "behemoth_path": "ap_behemoths", "hyperthermia_path": "ap_galactic_hyperthermia",
}
MENACE_EFFECTS = {
    **EFFECTS,
    "ship_weapon_damage": ("el daño de las armas de las naves", "ship weapon damage", "艦船の兵器ダメージ", True),
    "ship_shield_mult": ("los escudos de las naves", "ship shields", "艦船のシールド", True),
    "ship_armor_mult": ("el blindaje de las naves", "ship armor", "艦船の装甲", True),
    "ship_hull_mult": ("el casco de las naves", "ship hull", "艦船の船体", True),
    "ship_speed_mult": ("la velocidad de las naves", "ship speed", "艦船の速度", True),
    "starbase_upgrade_cost_mult": ("el coste de mejorar bases estelares", "starbase upgrade cost",
                                   "宇宙基地のアップグレードコスト", True),
    "starbase_upgrade_speed_mult": ("la velocidad de mejora de las bases estelares", "starbase upgrade speed",
                                    "宇宙基地のアップグレード速度", True),
    "empire_size_systems_mult": ("el tamaño del imperio por sistemas", "the empire size from systems",
                                 "星系による帝国規模", True),
    "country_society_tech_research_speed": ("la velocidad de investigación social", "society research speed",
                                            "社会学の研究速度", True),
}
LEVEL_WORDS = ("nivel", "level", "レベル")


def _sentence(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


class Crises(Content):
    def __init__(self, b):
        super().__init__(b)
        perks = self.d.by_id("ascension_perks")
        self.paths = {}
        for p in self.d.items("crisis_paths"):
            ap = PATH_PERKS.get(p["id"])
            names = self.d.label("ascension_perks", ap) if ap in perks else None
            if names:
                self.paths[p["id"]] = (p, names, list(perks[ap].get("dlc") or []))
        levels = self.d.by_id("crisis_levels")
        self.perk_path, self.perk_level, count = {}, {}, {}
        for pid, (p, _, _) in self.paths.items():
            for n, lid in enumerate(p["levels"], 1):
                for perk in (levels.get(lid) or {}).get("perks") or []:
                    count[perk] = count.get(perk, 0) + 1
                    self.perk_path[perk], self.perk_level[perk] = pid, n
        self.perk_path = {k: v for k, v in self.perk_path.items() if count[k] == 1}
        ocount = {}
        for p, _, _ in self.paths.values():
            for o in p["objectives"]:
                ocount[o] = ocount.get(o, 0) + 1
        self.objective_path = {o: pid for pid, (p, _, _) in self.paths.items() for o in p["objectives"] if ocount[o] == 1}

    def path_candidates(self, pid):
        return [(k, n) for k, (_, n, _) in self.paths.items() if k != pid]

    def generate(self):
        perks = self.d.by_id("menace_perks")
        pnames = self.unique("menace_perks", list(perks))
        resources = self.unique("resources", [r["id"] for r in self.d.items("resources")])
        for key in sorted(self.perk_path):
            if key not in pnames or key not in perks:
                continue
            perk, names = perks[key], pnames[key]
            pid = self.perk_path[key]
            path, path_names, dlc = self.paths[pid]
            reliable, own = gq.condition_check(perk, ("potential",))
            if not reliable:
                continue
            dlc = list(dict.fromkeys(dlc + own))
            if gq.gives_away(names, path_names):
                continue
            self.ask("crises", "menace_path", key, 4, perk, dlc,
                     _sentence(f"¿Qué camino de ascensión da la ventaja {names['es']}?",
                               f"Which ascension path gives the perk {names['en']}?",
                               f"特典「{names['jp']}」を得られるアセンションの道はどれ？"),
                     path_names, self.path_candidates(pid),
                     _sentence(f"{names['es']} es una ventaja del camino {path_names['es']}.",
                               f"{names['en']} is a perk of the {path_names['en']} path.",
                               f"「{names['jp']}」は「{path_names['jp']}」の道の特典です。"))
            level = self.perk_level[key]
            wrong = self.b.rng("crises", "menace_level", key).sample([n for n in range(1, 6) if n != level], 3)
            self.b.add("crises", "menace_level", key, 5, perk, dlc,
                       _sentence(f"¿En qué nivel del camino {path_names['es']} se puede elegir {names['es']}?",
                                 f"At which level of the {path_names['en']} path can {names['en']} be picked?",
                                 f"「{path_names['jp']}」の道で「{names['jp']}」を選べるのはどのレベル？"),
                       gq.same(str(level)), [gq.same(str(n)) for n in wrong],
                       _sentence(f"{names['es']} es una ventaja del nivel {level} de {path_names['es']}.",
                                 f"{names['en']} is a level {level} perk of {path_names['en']}.",
                                 f"「{names['jp']}」は「{path_names['jp']}」のレベル{level}の特典です。"))
            self.amounts("crises", "menace_amount", key, 5, perk, dlc, names,
                         ("la ventaja", "the perk", "特典"), MENACE_EFFECTS)
        objectives = self.d.by_id("crisis_objectives")
        onames = self.unique("crisis_objectives", list(objectives))
        for key in sorted(self.objective_path):
            if key not in onames or key not in objectives:
                continue
            o, names = objectives[key], onames[key]
            pid = self.objective_path[key]
            path, path_names, dlc = self.paths[pid]
            reliable, own = gq.condition_check(o, ("potential",))
            if not reliable or gq.gives_away(names, path_names):
                continue
            dlc = list(dict.fromkeys(dlc + own))
            self.ask("crises", "objective_path", key, 4, o, dlc,
                     _sentence(f"¿Qué camino de ascensión tiene el objetivo {names['es']}?",
                               f"Which ascension path has the objective {names['en']}?",
                               f"目標「{names['jp']}」があるアセンションの道はどれ？"),
                     path_names, self.path_candidates(pid),
                     _sentence(f"{names['es']} es un objetivo del camino {path_names['es']}.",
                               f"{names['en']} is an objective of the {path_names['en']} path.",
                               f"「{names['jp']}」は「{path_names['jp']}」の道の目標です。"))
        levels = self.d.by_id("crisis_levels")
        currencies = sorted({p["crisis_currency"] for p, _, _ in self.paths.values()})
        for pid, (p, path_names, dlc) in sorted(self.paths.items()):
            cur = p["crisis_currency"]
            if cur not in resources:
                continue
            cnames = resources[cur]
            self.ask("crises", "path_currency", pid, 3, p, dlc,
                     _sentence(f"¿Qué recurso hace subir de nivel el camino {path_names['es']}?",
                               f"Which resource raises the level of the {path_names['en']} path?",
                               f"「{path_names['jp']}」の道のレベルを上げる資源はどれ？"),
                     cnames, [(c, resources[c]) for c in currencies if c != cur and c in resources],
                     _sentence(f"El camino {path_names['es']} sube de nivel con {cnames['es']}.",
                               f"The {path_names['en']} path levels up with {cnames['en']}.",
                               f"「{path_names['jp']}」の道は「{cnames['jp']}」でレベルが上がります。"))
            needs = [(n, levels[lid]) for n, lid in enumerate(p["levels"], 1) if lid in levels]
            values = sorted({lv["required_crisis_currency"] for _, lv in needs if lv.get("required_crisis_currency")})
            for n, lv in needs:
                need = lv.get("required_crisis_currency")
                if not need:
                    continue
                pool = sorted({v for v in values + [500, 1000, 2000, 4000, 5000, 10000, 20000, 30000] if v != need},
                              key=lambda v: (abs(v - need), v))[:5]
                qkey = f"{pid}.{n}"
                wrong = self.b.rng("crises", "level_currency", qkey).sample(pool, 3)
                self.b.add("crises", "level_currency", qkey, 5, dict(lv, id=lv["id"]), dlc,
                           _sentence(f"¿Cuánto {cnames['es']} hace falta para el nivel {n} del camino {path_names['es']}?",
                                     f"How much {cnames['en']} does level {n} of the {path_names['en']} path need?",
                                     f"「{path_names['jp']}」の道のレベル{n}に必要な「{cnames['jp']}」は？"),
                           gq.same(str(need)), [gq.same(str(v)) for v in wrong],
                           _sentence(f"El nivel {n} de {path_names['es']} pide {need} de {cnames['es']}.",
                                     f"Level {n} of {path_names['en']} needs {need} {cnames['en']}.",
                                     f"「{path_names['jp']}」のレベル{n}には「{cnames['jp']}」が{need}必要です。"))


class FallenEmpires(Content):
    def generate(self):
        fes = [f for f in self.d.items("fallen_empires") if f.get("ethics") or f.get("civics")]
        ethics = {e["id"]: self.d.name("ethics", e["id"]) for e in self.d.items("ethics")}
        ethics = {k: v for k, v in ethics.items() if v}
        civics = {c["id"]: self.d.name("civics", c["id"]) for c in self.d.items("civics")}
        civics = {k: v for k, v in civics.items() if v}
        auths = {a["id"]: self.d.name("authorities", a["id"]) for a in self.d.items("authorities")}
        auths = {k: v for k, v in auths.items() if v}
        fe_ethics = {e for f in fes for e in f["ethics"]}
        fe_civics = {c for f in fes for c in f["civics"]}
        fe_auths = {f["authority"] for f in fes if f.get("authority")}
        asked = set()
        for f in fes:
            dlc = list(f.get("dlc") or [])
            for e in f["ethics"]:
                if e not in ethics:
                    continue
                cands = [(k, n) for k, n in ethics.items() if k not in fe_ethics and not k.startswith("ethic_gestalt")]
                self.ask("fallen_empires", "fe_ethic", f"{f['id']}.{e}", 3, f, dlc,
                         _sentence("¿Cuál de estas éticas tiene un tipo de imperio caído?",
                                   "Which of these ethics does a type of fallen empire have?",
                                   "次のうち、ある種類の堕落帝国が持つ倫理観はどれ？"),
                         ethics[e], cands,
                         _sentence(f"Hay imperios caídos de ética {ethics[e]['es']}.",
                                   f"There are fallen empires with the ethic {ethics[e]['en']}.",
                                   f"「{ethics[e]['jp']}」の堕落帝国が存在します。"),
                         closeness=lambda k: "fanatic" not in k)
            for c in f["civics"]:
                if c not in civics or c in asked:
                    continue
                asked.add(c)
                cands = [(k, n) for k, n in civics.items() if k not in fe_civics]
                self.ask("fallen_empires", "fe_civic", c, 4, f, dlc,
                         _sentence("¿Cuál de estos principios tiene un imperio caído?",
                                   "Which of these civics does a fallen empire have?",
                                   "次のうち堕落帝国が持つ国是はどれ？"),
                         civics[c], cands,
                         _sentence(f"{civics[c]['es']} es un principio de imperio caído.",
                                   f"{civics[c]['en']} is a civic of fallen empires.",
                                   f"「{civics[c]['jp']}」は堕落帝国の国是です。"), pool=60)
        for a in sorted(fe_auths):
            if a not in auths:
                continue
            f = next(x for x in fes if x.get("authority") == a)
            kind = [x for x in fes if x.get("authority") == a]
            gestalt = all("ethic_gestalt_consciousness" in x["ethics"] for x in kind)
            text = (_sentence("¿Qué autoridad tiene el imperio caído de las máquinas?",
                              "Which authority does the machine fallen empire have?", "機械の堕落帝国の権威はどれ？")
                    if gestalt else
                    _sentence("¿Qué autoridad tienen los imperios caídos que no son de máquinas?",
                              "Which authority do the fallen empires that are not machines have?",
                              "機械以外の堕落帝国の権威はどれ？"))
            cands = [(k, n) for k, n in auths.items() if k not in fe_auths and not gq.gives_away(n, auths[a])]
            self.ask("fallen_empires", "fe_authority", a, 2, f, [], text,
                     auths[a], cands,
                     _sentence(f"Su autoridad es {auths[a]['es']}.", f"Their authority is {auths[a]['en']}.",
                               f"権威は「{auths[a]['jp']}」です。"))


def generate(b):
    Crises(b).generate()
    FallenEmpires(b).generate()
