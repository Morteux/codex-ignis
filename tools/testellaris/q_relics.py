"""Templates of T4108 on the data of 4.6.0: relics and Minor Artifact actions, astral rifts, the
Shroud patrons, accords and events, and the agreements of subject empires.

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import re

import generate_questions as gq
from q_traditions import EFFECTS, Content, amount, modifier_keys

CAPS = {
    "is_relic": 12, "relic_score": 12, "relic_amount": 24, "relic_effect": 20, "rift_relic": 7, "relic_rift": 7,
    "is_rift": 15, "action_cost": 12, "is_action": 8, "patron_rank": 14, "accord_patron": 20, "patron_accord": 16,
    "accord_kind": 12, "event_choice": 25, "choice_event": 20, "preset_term": 20, "preset_option": 20,
}
# The pack of a relic, by the localisation file that defines its name; relics of other files are
# not asked, as nothing says which content they come with
RELIC_DLC = {
    "ancient_relics": "Ancient Relics Story Pack", "ancient_relics_events": "Ancient Relics Story Pack",
    "arcsite_events": "Ancient Relics Story Pack", "astral_planes": "Astral Planes",
    "grand_archive": "Grand Archive", "paragon_1": "Galactic Paragons", "shroud": "Shadows of the Shroud",
    "cosmic_storms": "Cosmic Storms", "nomads_1": "Nomads", "machine_age": "The Machine Age",
    "machine_age_situations_1": "The Machine Age", "biogenesis": "BioGenesis",
    "toxoids": "Toxoids Species Pack", "infernals_events": "Infernals Species Pack",
    "infernals_crisis": "Infernals Species Pack",
}
# More plain effect names, for the passive effects of relics (q_traditions.EFFECTS has the rest)
RELIC_EFFECTS = {
    **EFFECTS,
    "planet_jobs_produces_mult": ("la producción de los empleos", "job output", "職業の産出量", True),
    "country_energy_produces_mult": ("la producción de créditos energéticos", "energy credit output",
                                     "エネルギー通貨の産出量", True),
    "country_physics_tech_research_speed": ("la velocidad de investigación de física", "physics research speed",
                                            "物理学の研究速度", True),
    "country_society_tech_research_speed": ("la velocidad de investigación de sociedad", "society research speed",
                                            "社会学の研究速度", True),
    "all_technology_research_speed": ("la velocidad de investigación", "research speed", "研究速度", True),
    "ship_speed_mult": ("la velocidad de las naves", "ship speed", "艦船の速度", True),
    "ship_fire_rate_mult": ("la cadencia de tiro de las naves", "ship fire rate", "艦船の発射速度", True),
    "science_ship_survey_speed": ("la velocidad de exploración de las naves científicas", "science ship survey speed",
                                  "科学船の調査速度", True),
    "army_morale": ("la moral de los ejércitos", "army morale", "陸軍の士気", True),
    "shroud_delve_cooldown": ("la espera entre inmersiones en el Velo", "the Shroud delving cooldown",
                              "シュラウド潜行の再使用時間", True),
    "pop_amenities_usage_mult": ("el uso de servicios de la población", "pop amenities usage", "POPの快適度消費量", True),
    "country_claim_influence_cost_mult": ("el coste en influencia de las reclamaciones", "claim influence cost",
                                          "領有権主張の影響力コスト", True),
    "country_rare_crystals_produces_mult": ("la producción de cristales raros", "rare crystal output",
                                            "レアクリスタルの産出量", True),
    "starbase_shipyard_build_speed_mult": ("la velocidad de los astilleros", "shipyard build speed",
                                           "造船所の建造速度", True),
    "ship_weapon_range_mult": ("el alcance de las armas", "weapon range", "兵器の射程", True),
}
# Terms of an agreement whose value names are asked
TERMS = ("subject_diplomacy", "subject_expand", "joins_overlord_wars", "joins_subject_wars", "subject_holdings_limit")
SKIPPED_PRESETS = ("preset_nomad_tributary", "preset_relic_satrapy")  # a second preset with the same name
EVENT_DLC = {"utopia_shroud_events": "Utopia"}


def _sentence(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


class Relics(Content):
    def __init__(self, b):
        super().__init__(b)
        items = {r["id"]: r for r in self.d.items("relics") if r.get("name_file") in RELIC_DLC}
        names = self.unique("relics", [r["id"] for r in self.d.items("relics")])
        self.relics = {}
        for key, r in items.items():
            if key not in names:
                continue
            dlc = self.dlc_of("relics", key, ("possible",))
            if dlc is not None:
                self.relics[key] = (r, names[key], list(dict.fromkeys(dlc + [RELIC_DLC[r["name_file"]]])))

    @staticmethod
    def passive(r):
        """The passive modifiers a relic always gives (or gives every empire that is not nomadic)."""
        out = {}
        for p in r["passive"]:
            if (p.get("potential") or "") in ("", "always = yes", "is_nomadic = no"):
                out.update({k: v for k, v in (p.get("modifier") or {}).items() if k != "_text"})
        return out

    def basics(self):
        others = self.unique("technologies", [t["id"] for t in self.d.items("technologies")])
        perks = self.unique("ascension_perks", [p["id"] for p in self.d.items("ascension_perks")])
        taken = {n.casefold() for n in self.d.loc["en"]["relics"].values() if n}
        pool = [(k, n) for k, n in {**others, **perks}.items() if n["en"].casefold() not in taken]
        scores = sorted({r["score"] for r in self.d.items("relics") if r.get("score")} | {500, 1000, 1500, 2000})
        for key, (r, names, dlc) in self.relics.items():
            self.ask("artifacts", "is_relic", key, 1, r, dlc,
                     _sentence("¿Cuál de estos es una reliquia?", "Which of these is a relic?", "次のうちレリックはどれ？"),
                     names, pool,
                     _sentence(f"{names['es']} es una reliquia.", f"{names['en']} is a relic.",
                               f"「{names['jp']}」はレリックです。"), pool=400)
            score = r.get("score")
            if score:
                near = sorted((v for v in scores if v != score), key=lambda v: (abs(v - score), v))[:5]
                wrong = self.b.rng("artifacts", "relic_score", key).sample(near, 3)
                self.b.add("artifacts", "relic_score", key, 5, r, dlc,
                           _sentence(f"¿Cuánta puntuación de imperio da la reliquia «{names['es']}»?",
                                     f"How much empire score does the relic {names['en']} give?",
                                     f"レリック「{names['jp']}」が与える帝国スコアは？"),
                           gq.same(str(score)), [gq.same(str(v)) for v in wrong],
                           _sentence(f"«{names['es']}» da {score} de puntuación.", f"{names['en']} gives {score} score.",
                                     f"「{names['jp']}」のスコアは{score}です。"), gq._icon(r))

    def effects(self):
        everything = {k: set().union(*[set(p.get("modifier") or {}) for p in r["passive"]] or [set()])
                      for k, (r, _, _) in self.relics.items()}
        for key, (r, names, dlc) in self.relics.items():
            passive = self.passive(r)
            conditional = set()
            for p in r["passive"]:
                if (p.get("potential") or "") not in ("", "always = yes", "is_nomadic = no"):
                    conditional |= set(p.get("modifier") or {})
            item = dict(r, modifier={k: v for k, v in passive.items() if k not in conditional}, passive=[])
            self.amounts("artifacts", "relic_amount", key, 4, item, dlc, names,
                         ("el efecto pasivo de la reliquia", "the passive effect of the relic", "レリック"),
                         RELIC_EFFECTS)
            for mod in sorted(item["modifier"]):
                if mod not in RELIC_EFFECTS:
                    continue
                es, en, jp, share = RELIC_EFFECTS[mod]
                alike = {m for m, v in RELIC_EFFECTS.items() if v[1] == en}
                cands = [(k, v[1]) for k, v in self.relics.items() if not everything[k] & alike]
                self.ask("artifacts", "relic_effect", f"{key}.{mod}", 3, r, dlc,
                         _sentence(f"¿El efecto pasivo de cuál de estas reliquias cambia {es}?",
                                   f"The passive effect of which of these relics changes {en}?",
                                   f"常時効果で{jp}を変えるレリックはどれ？"),
                         names, cands,
                         _sentence(f"«{names['es']}» cambia {es} en {amount(item['modifier'][mod], share)}.",
                                   f"{names['en']} changes {en} by {amount(item['modifier'][mod], share)}.",
                                   f"「{names['jp']}」は{jp}を{amount(item['modifier'][mod], share)}します。"), pool=60)

    def rifts(self):
        rifts = {r["id"]: r for r in self.d.items("astral_rifts")}
        names = self.unique("astral_rifts", list(rifts))
        technologies = self.unique("technologies", [t["id"] for t in self.d.items("technologies")])
        taken = {n["en"].casefold() for n in names.values()}
        pool = [(k, v[1]) for k, v in self.relics.items()] + list(technologies.items())
        pool = [(k, n) for k, n in pool if n["en"].casefold() not in taken]
        dlc = ["Astral Planes"]
        for key, n in names.items():
            r = rifts[key]
            self.ask("astral", "is_rift", key, 2, r, dlc,
                     _sentence("¿Cuál de estas es una grieta astral?", "Which of these is an astral rift?",
                               "次のうちアストラル・リフトはどれ？"),
                     n, pool,
                     _sentence(f"{n['es']} es una grieta astral.", f"{n['en']} is an astral rift.",
                               f"「{n['jp']}」はアストラル・リフトです。"), pool=400)
            relic = self.relics.get(r.get("relic"))
            if not relic:
                continue
            _, rnames, rdlc = relic
            why = _sentence(f"La grieta astral «{n['es']}» puede dar la reliquia {rnames['es']}.",
                            f"The astral rift {n['en']} can reward the relic {rnames['en']}.",
                            f"アストラル・リフト「{n['jp']}」はレリック「{rnames['jp']}」を入手できます。")
            rewarded = {x.get("relic") for x in rifts.values()}
            self.ask("astral", "rift_relic", key, 4, r, dlc + rdlc,
                     _sentence(f"¿Qué reliquia puede dar la grieta astral «{n['es']}»?",
                               f"Which relic can the astral rift {n['en']} reward?",
                               f"アストラル・リフト「{n['jp']}」で入手できるレリックはどれ？"),
                     rnames, [(k, v[1]) for k, v in self.relics.items() if k != r["relic"]], why,
                     closeness=lambda k: k not in rewarded, pool=8)
            self.ask("astral", "relic_rift", key, 4, r, dlc + rdlc,
                     _sentence(f"¿Qué grieta astral puede dar la reliquia {rnames['es']}?",
                               f"Which astral rift can reward the relic {rnames['en']}?",
                               f"レリック「{rnames['jp']}」を入手できるアストラル・リフトはどれ？"),
                     n, [(k, v) for k, v in names.items() if rifts[k].get("relic") != r["relic"]], why, pool=40)

    def actions(self):
        actions = {a["id"]: a for a in self.d.items("artifact_actions") if a["cost"].get("minor_artifacts", 0) > 1}
        names = self.unique("artifact_actions", list(actions))
        decisions = self.unique("edicts", [e["id"] for e in self.d.items("edicts")])
        amounts = sorted({a["cost"]["minor_artifacts"] for a in actions.values()} | {200, 300, 1500})
        for key, n in names.items():
            a = actions[key]
            dlc = self.dlc_of("artifact_actions", key, ("potential", "allow"))
            if dlc is None:
                continue
            dlc = list(dict.fromkeys(dlc + ["Ancient Relics Story Pack"]))
            cost = a["cost"]["minor_artifacts"]
            self.ask("artifacts", "is_action", key, 2, a, dlc,
                     _sentence("¿Cuál de estas es una acción que se paga con artefactos menores?",
                               "Which of these is an action paid with Minor Artifacts?",
                               "次のうち小型アーティファクトで実行する活動はどれ？"),
                     n, [(k, v) for k, v in decisions.items() if not v["en"].startswith("Decree")],
                     _sentence(f"«{n['es']}» cuesta {cost} artefactos menores; los demás son edictos.",
                               f"{n['en']} costs {cost} Minor Artifacts; the others are edicts.",
                               f"「{n['jp']}」は小型アーティファクト{cost}個を使います。他は布告です。"), pool=150)
            near = sorted((v for v in amounts if v != cost), key=lambda v: (abs(v - cost), v))[:5]
            wrong = self.b.rng("artifacts", "action_cost", key).sample(near, 3)
            self.b.add("artifacts", "action_cost", key, 4, a, dlc,
                       _sentence(f"¿Cuántos artefactos menores cuesta «{n['es']}»?",
                                 f"How many Minor Artifacts does {n['en']} cost?",
                                 f"「{n['jp']}」に必要な小型アーティファクトは何個？"),
                       gq.same(str(cost)), [gq.same(str(v)) for v in wrong],
                       _sentence(f"«{n['es']}» cuesta {cost} artefactos menores.",
                                 f"{n['en']} costs {cost} Minor Artifacts.",
                                 f"「{n['jp']}」のコストは{cost}個です。"), resource="minor_artifacts")


class Shroud(Content):
    RANKS = {"great_patron": ("un gran patrón", "a Great Patron", "大いなる後援者"),
             "major_patron": ("un patrón mayor", "a Major Patron", "主要な後援者"),
             "minor_patron": ("un patrón menor", "a Minor Patron", "下位の後援者")}
    DLC = ["Shadows of the Shroud"]

    def patrons(self):
        patrons = {p["id"]: p for p in self.d.items("patrons")}
        names = self.unique("patrons", list(patrons))
        for key, n in names.items():
            p = patrons[key]
            rank = self.RANKS.get(p["category"])
            if not rank:
                continue
            self.ask("shroud", "patron_rank", key, 2 if p["category"] == "minor_patron" else 3, p, self.DLC,
                     _sentence(f"¿Cuál de estos patrones del Velo es {rank[0]}?",
                               f"Which of these Shroud patrons is {rank[1]}?",
                               f"次のシュラウドの後援者のうち{rank[2]}はどれ？"),
                     n, [(k, v) for k, v in names.items() if patrons[k]["category"] != p["category"]],
                     _sentence(f"«{n['es']}» es {rank[0]}.", f"{n['en']} is {rank[1]}.",
                               f"「{n['jp']}」は{rank[2]}です。"), pool=14)
        accords = {a["id"]: a for a in self.d.items("patron_accords")
                   if patrons.get(a["patron"], {}).get("category") != "minor_patron"}
        anames = self.unique("patron_accords", list(accords))
        for key, an in anames.items():
            a = accords[key]
            pid = a["patron"]
            if pid not in names or gq.gives_away(an, names[pid]):
                continue
            n = names[pid]
            why = _sentence(f"El acuerdo «{an['es']}» es del patrón «{n['es']}».",
                            f"The accord {an['en']} belongs to the patron {n['en']}.",
                            f"協定「{an['jp']}」は後援者「{n['jp']}」のものです。")
            powerful = [(k, v) for k, v in names.items() if k != pid and patrons[k]["category"] != "minor_patron"]
            self.ask("shroud", "accord_patron", key, 4, a, self.DLC,
                     _sentence(f"¿Qué patrón del Velo ofrece el acuerdo «{an['es']}»?",
                               f"Which Shroud patron offers the accord {an['en']}?",
                               f"協定「{an['jp']}」を提示するシュラウドの後援者はどれ？"),
                     n, powerful, why)
            others = [(k, v) for k, v in anames.items() if accords[k]["patron"] != pid]
            self.ask("shroud", "patron_accord", key, 5, a, self.DLC,
                     _sentence(f"¿Cuál de estos acuerdos ofrece el patrón «{n['es']}»?",
                               f"Which of these accords does the patron {n['en']} offer?",
                               f"後援者「{n['jp']}」が提示する協定はどれ？"),
                     an, others, why, pool=60)
            kind = (("activo", "an active", "能動的な協定") if a["kind"] == "active"
                    else ("pasivo", "a passive", "受動的な協定"))
            self.ask("shroud", "accord_kind", key, 5, a, self.DLC,
                     _sentence(f"¿Cuál de estos acuerdos con patrones es {kind[0]}?",
                               f"Which of these patron accords is {kind[1]} one?",
                               f"次の後援者の協定のうち{kind[2]}はどれ？"),
                     an, [(k, v) for k, v in anames.items() if accords[k]["kind"] != a["kind"]],
                     _sentence(f"«{an['es']}» es un acuerdo {kind[0]}.", f"{an['en']} is {kind[1]} accord.",
                               f"「{an['jp']}」は{kind[2]}です。"), pool=60)

    def events(self):
        """Which choice a Shroud event offers: only titles and choices of one event each."""
        events = self.d.items("shroud_events")
        titles = self.unique("shroud_events", [e["id"] for e in events])
        labels = {o["id"]: self.d.label("shroud_events", o["id"]) for e in events for o in e["options"]}
        used = {}
        for e in events:
            for o in e["options"]:
                if labels[o["id"]]:
                    used.setdefault(labels[o["id"]]["en"].casefold(), set()).add(e["id"])
        # a choice of its own: a sentence or phrase said in one event only, and not a bare "OK"
        own = {}
        for e in events:
            for o in e["options"]:
                n = labels[o["id"]]
                if n and used[n["en"].casefold()] == {e["id"]} and 12 <= len(n["en"]) <= 80:
                    own.setdefault(e["id"], []).append((o["id"], n))
        for e in events:
            key = e["id"]
            if key not in titles or key not in own or len(titles[key]["en"]) > 50:
                continue
            rng = self.b.rng("shroud", "event_choice", key)
            oid, choice = rng.choice(sorted(own[key], key=lambda x: x[0]))
            title = titles[key]
            if gq.gives_away(title, choice):
                continue
            file = e["file"].split("/")[-1][:-len(".txt")]
            dlc = [EVENT_DLC.get(file, "Shadows of the Shroud")]
            why = _sentence(f"«{choice['es']}» es una opción del evento «{title['es']}».",
                            f"“{choice['en']}” is a choice of the event {title['en']}.",
                            f"「{choice['jp']}」はイベント「{title['jp']}」の選択肢です。")
            others = [(i, n) for k, v in own.items() if k != key for i, n in v[:1]]
            self.ask("shroud", "event_choice", key, 5, e, dlc,
                     _sentence(f"¿Cuál de estas opciones ofrece el evento del Velo «{title['es']}»?",
                               f"Which of these choices does the Shroud event {title['en']} offer?",
                               f"シュラウドのイベント「{title['jp']}」にある選択肢はどれ？"),
                     choice, others, why, pool=200)
            cands = [(k, n) for k, n in titles.items() if k != key and len(n["en"]) <= 50
                     and not gq.gives_away(n, choice)]
            self.ask("shroud", "choice_event", key, 5, e, dlc,
                     _sentence(f"¿En qué evento del Velo aparece la opción «{choice['es']}»?",
                               f"In which Shroud event does the choice “{choice['en']}” appear?",
                               f"選択肢「{choice['jp']}」が出るシュラウドのイベントはどれ？"),
                     title, cands, why, pool=200)


class Agreements(Content):
    DLC = ["Overlord"]

    def generate(self):
        presets = {p["id"]: p for p in self.d.items("agreement_presets")
                   if re.search(r"/(00_agreement_presets|07_agreement_presets_astral_planes)\.txt$", p["file"])
                   and p["terms"] and p["id"] not in SKIPPED_PRESETS}
        names = self.unique("agreement_presets", list(presets))
        values = {v["id"]: v for v in self.d.items("agreement_term_values")}
        terms = {t: self.d.label("agreement_terms", t) for t in TERMS}
        # the player reads one name for a preset and its war variants (the AI ones are not shown)
        shown = {}
        for p in self.d.items("agreement_presets"):
            label = self.d.label("agreement_presets", p["id"])
            if label and "_ai" not in p["file"] and not p["id"].endswith("_ai") and p["id"] not in SKIPPED_PRESETS:
                shown.setdefault(label["en"], []).append(p["terms"])
        for term, tname in terms.items():
            if not tname:
                continue
            vnames = {k: self.d.label("agreement_term_values", k) for k, v in values.items() if v["term"] == term}
            vnames = {k: n for k, n in vnames.items() if n}
            for key, n in names.items():
                p = presets[key]
                value = p["terms"].get(term)
                options = {t.get(term) for t in shown.get(n["en"], [])} - {None}
                if value not in vnames or options != {value}:
                    continue
                v = vnames[value]
                dlc = list(dict.fromkeys(p["dlc"] + self.DLC + (["Astral Planes"] if "astral" in p["file"] else [])))
                why = _sentence(f"El acuerdo predefinido «{n['es']}» tiene «{tname['es']}: {v['es']}».",
                                f"The {n['en']} preset has “{tname['en']}: {v['en']}”.",
                                f"「{n['jp']}」の基本協定は「{tname['jp']}：{v['jp']}」です。")
                without = [(k, x) for k, x in names.items() if presets[k]["terms"].get(term) is not None
                           and all(t.get(term) != value for t in shown.get(x["en"], []))]
                self.ask("subjects", "preset_term", f"{key}.{term}", 4, p, dlc,
                         _sentence(f"¿Cuál de estos acuerdos de subordinación empieza con «{tname['es']}: {v['es']}»?",
                                   f"Which of these subject agreements starts with “{tname['en']}: {v['en']}”?",
                                   f"初期状態が「{tname['jp']}：{v['jp']}」の属国協定はどれ？"),
                         n, without, why, pool=20)
                self.ask("subjects", "preset_option", f"{key}.{term}", 3, p, dlc,
                         _sentence(f"¿Qué opción de «{tname['es']}» tiene al empezar el acuerdo «{n['es']}»?",
                                   f"Which option of “{tname['en']}” does the {n['en']} agreement start with?",
                                   f"「{n['jp']}」協定の「{tname['jp']}」の初期設定はどれ？"),
                         v, [(k, x) for k, x in vnames.items() if k != value], why)


def generate(b):
    r = Relics(b)
    r.basics()
    r.effects()
    r.rifts()
    r.actions()
    s = Shroud(b)
    s.patrons()
    s.events()
    Agreements(b).generate()
