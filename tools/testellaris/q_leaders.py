"""Templates of T4103 on the data the 4.6.0 extractor adds: government types and ruler titles,
council positions, leader subclasses and leader traits.

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import generate_questions as gq
from pdx.parser import Block, parse

CAPS = {
    "gov_authority": 12, "gov_ethic": 10, "gov_civic": 15, "civic_gov": 10, "gov_title": 10, "title_gov": 12,
    "council_civic": 12, "civic_council": 10, "council_class": 10,
    "subclass_of": 12, "subclass_class": 12, "trait_class": 10, "trait_negative": 10, "trait_destiny": 12,
    "trait_opposite": 8, "trait_technology": 8,
}
# Trigger of a government's `possible` → the authority or the ethic it asks for
AUTHORITY_TRIGGERS = {
    "is_democratic_authority": "auth_democratic", "is_oligarchic_authority": "auth_oligarchic",
    "is_dictatorial_authority": "auth_dictatorial", "is_imperial_authority": "auth_imperial",
    "is_megacorp": "auth_corporate", "is_hive_empire": "auth_hive_mind",
    "is_machine_empire": "auth_machine_intelligence",
}
ETHIC_TRIGGERS = {f"is_{e}": f"ethic_{e}" for e in (
    "authoritarian", "egalitarian", "xenophobe", "xenophile", "militarist", "pacifist", "spiritualist", "materialist")}
CIVIC_TRIGGERS = ("has_valid_civic", "has_civic")
# Government and council files whose content comes with a DLC the conditions do not name
FILE_DLC = {"machine_age": "The Machine Age", "biogenesis": "BioGenesis", "cosmic_storms": "Cosmic Storms",
            "shroud": "Shadows of the Shroud", "astral_planes": "Astral Planes", "grand_archive": "Grand Archive",
            "infernals": "Infernals Species Pack", "nomads": "Nomads", "forceofwill": "Willpower"}
# Leader trait files of countries that players do not control, or of single unique leaders
SKIPPED_TRAIT_FILES = ("npc", "enclave", "special", "horizonsignal")
CLASSES = ("official", "commander", "scientist")


def _sentence(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


def file_dlc(item):
    name = item["file"].split("/")[-1]
    return [dlc for part, dlc in FILE_DLC.items() if part in name]


def top_triggers(text):
    """[(trigger, value)] of the lines directly in a condition block (not under OR, NOT…)."""
    try:
        block = parse(text or "")
    except Exception:  # noqa: BLE001 — an unreadable condition makes the item unusable
        return []
    return [(k, v) for k, _, v in block.entries if not isinstance(v, Block)]


class Pool:
    """Shared helpers of a batch: names, choices and the question record."""

    def __init__(self, b):
        self.b, self.d = b, b.d

    def unique(self, set_name, ids):
        """{id: names} of the ids whose name is complete and not shared inside this selection."""
        labels = {i: self.d.label(set_name, i) for i in ids}
        count = {}
        for n in labels.values():
            if n:
                for lang, v in n.items():
                    count[lang, v.casefold()] = count.get((lang, v.casefold()), 0) + 1
        return {i: n for i, n in labels.items() if n and all(count[lang, v.casefold()] == 1 for lang, v in n.items())}

    def by_name(self, set_name, field):
        """{English name (casefold): every value `field` takes in the items that share the name},
        so that a wrong answer is wrong for every item the player could read in it."""
        out = {}
        for x in self.d.items(set_name):
            n = self.d.label(set_name, x["id"])
            if n:
                value = x.get(field)
                values = value if isinstance(value, list) else [value]
                out.setdefault(n["en"].casefold(), set()).update(values)
        return out

    def dlc_of(self, set_name, item_id, fields=gq.CIVIC_FIELDS):
        """DLC list of an item, or None if its conditions cannot be trusted."""
        item = self.d.by_id(set_name).get(item_id)
        if not item:
            return None
        reliable, dlc = gq.condition_check(item, fields)
        return dlc if reliable else None

    def ask(self, topic, template, key, tier, item, dlc, text, correct, candidates, why, closeness=lambda k: 0,
            pool=30, icon=None):
        rng = self.b.rng(topic, template, key)
        got = gq.pick(rng, correct, candidates, closeness, pool=pool)
        if got:
            self.b.add(topic, template, key, tier, item, dlc, text, correct, [w[1] for w in got], why, icon)


class Governments(Pool):
    def __init__(self, b):
        super().__init__(b)
        playable = [g for g in self.d.items("governments")
                    if "_ai_" not in g["file"] and "is_ai = yes" not in (g.get("possible") or "") and g.get("possible")]
        self.names = self.unique("governments", [g["id"] for g in playable])
        self.govs = {g["id"]: g for g in playable if g["id"] in self.names}
        self.required = {}
        for key, g in self.govs.items():
            lines = top_triggers(g["possible"])
            self.required[key] = {
                "authority": [AUTHORITY_TRIGGERS[k] for k, v in lines if k in AUTHORITY_TRIGGERS and v is True],
                "ethic": [ETHIC_TRIGGERS[k] for k, v in lines if k in ETHIC_TRIGGERS and v is True],
                "civic": [str(v) for k, v in lines if k in CIVIC_TRIGGERS],
            }

    def gov_dlc(self, key):
        """DLC of a government type: of its file, authority and civics (None if one is unreadable)."""
        out = file_dlc(self.govs[key])
        for kind, set_name in (("authority", "authorities"), ("civic", "civics")):
            for i in self.required[key][kind]:
                dlc = self.dlc_of(set_name, i)
                if dlc is None:
                    return None
                out += dlc
        return out

    def rank(self, key):
        """1 authority, 2 ethic, 3 civic or ascension governments (how deep in the files they are)."""
        name = self.govs[key]["file"].split("/")[-1]
        return 1 if "authority" in name else 2 if "ethic" in name else 3

    def requirements(self):
        auths = {a: self.d.name("authorities", a) for a in AUTHORITY_TRIGGERS.values()}
        ethics = {e: self.d.name("ethics", e) for e in ETHIC_TRIGGERS.values()}
        civics = {c["id"]: self.d.name("civics", c["id"]) for c in self.d.items("civics") if gq.playable(c)}
        civics = {k: v for k, v in civics.items() if v}
        for key, g in self.govs.items():
            names, need, dlc = self.names[key], self.required[key], self.gov_dlc(key)
            if dlc is None:
                continue
            for kind, template, pool_names, es, en, jp in (
                    ("authority", "gov_authority", auths, "qué autoridad", "Which authority", "統治形態"),
                    ("ethic", "gov_ethic", ethics, "qué ética", "Which ethic", "倫理観")):
                if len(need[kind]) != 1 or not pool_names.get(need[kind][0]):
                    continue
                correct = pool_names[need[kind][0]]
                if gq.gives_away(correct, names):
                    continue
                # an ethic government is also open to the fanatic variant, never to another ethic
                cands = [(k, v) for k, v in pool_names.items() if v and k != need[kind][0] and k not in need[kind]]
                tier = self.rank(key) if kind == "authority" else 2
                self.ask("government", template, key, tier, g, dlc,
                         _sentence(f"¿{es[0].upper()}{es[1:]} necesita el tipo de gobierno «{names['es']}»?",
                                   f"{en} does the government type {names['en']} need?",
                                   f"政府形態「{names['jp']}」に必要な{jp}はどれ？"),
                         correct, cands,
                         _sentence(f"El tipo de gobierno «{names['es']}» pide: {correct['es']}.",
                                   f"The government type {names['en']} needs: {correct['en']}.",
                                   f"政府形態「{names['jp']}」の条件：「{correct['jp']}」。"))
            mine = [c for c in need["civic"] if c in civics and not gq.gives_away(civics[c], names)]
            if not mine:
                continue
            cid = self.b.rng("government", "gov_civic", key).choice(sorted(mine))
            civic = civics[cid]
            cdlc = self.dlc_of("civics", cid)
            others = [(c, n) for c, n in civics.items() if c not in g["possible"] and not gq.gives_away(n, names)]
            self.ask("government", "gov_civic", key, 3, g, dlc,
                     _sentence(f"¿Qué principio necesita el tipo de gobierno «{names['es']}»?",
                               f"Which civic does the government type {names['en']} need?",
                               f"政府形態「{names['jp']}」に必要な国是はどれ？"),
                     civic, others,
                     _sentence(f"El tipo de gobierno «{names['es']}» necesita el principio {civic['es']}.",
                               f"The government type {names['en']} needs the civic {civic['en']}.",
                               f"政府形態「{names['jp']}」には国是「{civic['jp']}」が必要です。"),
                     closeness=lambda c: c.startswith("civic_machine") != cid.startswith("civic_machine"), pool=60)
            unrelated = [(k, self.names[k]) for k, x in self.govs.items()
                         if cid not in x["possible"] and not gq.gives_away(self.names[k], civic)]
            self.ask("government", "civic_gov", key, 4, g, dlc + (cdlc or []),
                     _sentence(f"¿Cuál de estos tipos de gobierno necesita el principio {civic['es']}?",
                               f"Which of these government types needs the civic {civic['en']}?",
                               f"国是「{civic['jp']}」が必要な政府形態はどれ？"),
                     names, unrelated,
                     _sentence(f"El tipo de gobierno «{names['es']}» necesita el principio {civic['es']}.",
                               f"The government type {names['en']} needs the civic {civic['en']}.",
                               f"政府形態「{names['jp']}」には国是「{civic['jp']}」が必要です。"),
                     closeness=lambda k: self.rank(k) != 3, pool=60)

    def titles(self):
        used = {}  # title name (en) → government ids
        for key, g in self.govs.items():
            for field in ("ruler_title", "ruler_title_female"):
                n = self.d.label("ruler_titles", g.get(field))
                if n:
                    used.setdefault(n["en"], set()).add(key)
        titles = {g["ruler_title"]: self.d.label("ruler_titles", g["ruler_title"]) for g in self.govs.values()}
        titles = {k: v for k, v in titles.items() if v}
        for key, g in self.govs.items():
            names, title, dlc = self.names[key], titles.get(g.get("ruler_title")), self.gov_dlc(key)
            if not title or dlc is None or gq.gives_away(title, names):
                continue
            female = self.d.label("ruler_titles", g.get("ruler_title_female"))
            own = {title["en"], (female or title)["en"]}
            others = [(k, v) for k, v in titles.items() if v["en"] not in own]
            why = _sentence(f"Con el tipo de gobierno «{names['es']}», quien gobierna tiene el título «{title['es']}».",
                            f"The ruler of the government type {names['en']} holds the title {title['en']}.",
                            f"政府形態「{names['jp']}」の統治者の称号は「{title['jp']}」です。")
            self.ask("government", "gov_title", key, self.rank(key) + 1, g, dlc,
                     _sentence(f"¿Qué título tiene quien gobierna con el tipo de gobierno «{names['es']}»?",
                               f"Which title does the ruler of the government type {names['en']} hold?",
                               f"政府形態「{names['jp']}」の統治者の称号は？"),
                     title, others, why, pool=100)
            if used.get(title["en"]) == {key}:
                cands = [(k, self.names[k]) for k in self.govs if k not in used[title["en"]]
                         and not gq.gives_away(self.names[k], title)]
                self.ask("government", "title_gov", key, 5, g, dlc,
                         _sentence(f"¿En qué tipo de gobierno tiene quien gobierna el título «{title['es']}»?",
                                   f"In which government type does the ruler hold the title {title['en']}?",
                                   f"統治者の称号が「{title['jp']}」の政府形態はどれ？"),
                         names, cands, why, closeness=lambda k: self.rank(k) != self.rank(key), pool=60)


class Council(Pool):
    def positions(self):
        items = [c for c in self.d.items("councilors") if not c["is_enclave_councilor"] and c.get("civic")]
        # the nomadic copy of a position shares its name: one position per name and civic
        seen, kept = set(), []
        for c in items:
            n = self.d.label("councilors", c["id"])
            if n and (n["en"], c["civic"]) not in seen:
                seen.add((n["en"], c["civic"]))
                kept.append(c)
        names = self.unique("councilors", [c["id"] for c in kept])
        positions = {}
        for c in kept:
            civic = self.d.name("civics", c["civic"])
            dlc = self.dlc_of("civics", c["civic"])
            if c["id"] in names and civic and dlc is not None and gq.playable(self.d.by_id("civics")[c["civic"]]):
                positions[c["id"]] = (c, names[c["id"]], civic, dlc + file_dlc(c))
        classes = self.by_name("councilors", "leader_class")
        for key, (c, names_, civic, dlc) in positions.items():
            why = _sentence(f"El principio {civic['es']} añade el puesto de consejo «{names_['es']}».",
                            f"The civic {civic['en']} adds the council position {names_['en']}.",
                            f"国是「{civic['jp']}」は評議会の役職「{names_['jp']}」を追加します。")
            if not gq.gives_away(civic, names_):
                civics = [(v[0]["civic"], v[2]) for v in positions.values() if v[0]["civic"] != c["civic"]]
                self.ask("government", "council_civic", key, 3, c, dlc,
                         _sentence(f"¿Qué principio añade el puesto de consejo «{names_['es']}»?",
                                   f"Which civic adds the council position {names_['en']}?",
                                   f"評議会の役職「{names_['jp']}」を追加する国是はどれ？"),
                         civic, civics, why, pool=80)
                cands = [(k, v[1]) for k, v in positions.items() if v[0]["civic"] != c["civic"]]
                self.ask("government", "civic_council", key, 4, c, dlc,
                         _sentence(f"¿Qué puesto de consejo añade el principio {civic['es']}?",
                                   f"Which council position does the civic {civic['en']} add?",
                                   f"国是「{civic['jp']}」が追加する評議会の役職はどれ？"),
                         names_, cands, why, pool=80)
            if len(c["leader_class"]) == 1 and c["leader_class"][0] in CLASSES:
                cls = c["leader_class"][0]
                label = self.d.label("leader_classes", cls)
                cands = [(k, v[1]) for k, v in positions.items() if cls not in classes[v[1]["en"].casefold()]]
                self.ask("government", "council_class", key, 4, c, dlc,
                         _sentence(f"¿Cuál de estos puestos de consejo solo puede ocupar un líder de la clase {label['es']}?",
                                   f"Which of these council positions can only a leader of the {label['en']} class hold?",
                                   f"「{label['jp']}」クラスの指導者だけが就ける評議会の役職はどれ？"),
                         names_, cands,
                         _sentence(f"«{names_['es']}» es solo para la clase {label['es']}.",
                                   f"{names_['en']} is only for the {label['en']} class.",
                                   f"「{names_['jp']}」は「{label['jp']}」専用の役職です。"), pool=80)


class Leaders(Pool):
    def __init__(self, b):
        super().__init__(b)
        self.classes = {c: self.d.label("leader_classes", c) for c in (x["id"] for x in self.d.items("leader_classes"))}
        base = [t for t in self.d.items("leader_traits")
                if not t["replace_traits"] and not any(p in t["file"].split("/")[-1] for p in SKIPPED_TRAIT_FILES)
                and "has_paragon_dlc = no" not in (t.get("potential") or "")]
        names = self.unique("leader_traits", [t["id"] for t in base])
        self.traits = {}
        for t in base:
            dlc = self.dlc_of("leader_traits", t["id"], ("potential",))
            if t["id"] in names and dlc is not None:
                self.traits[t["id"]] = (t, names[t["id"]], dlc)

    def subclasses(self):
        subs = {k: v for k, v in self.traits.items() if v[0]["type"] == "subclass" and len(v[0]["leader_class"]) == 1}
        for key, (t, names, dlc) in subs.items():
            cls = t["leader_class"][0]
            label = self.classes[cls]
            why = _sentence(f"{names['es']} es una subclase de la clase {label['es']}.",
                            f"{names['en']} is a subclass of the {label['en']} class.",
                            f"「{names['jp']}」は「{label['jp']}」のサブクラスです。")
            others = [(k, v[1]) for k, v in subs.items() if cls not in v[0]["leader_class"]]
            self.ask("leaders", "subclass_of", key, 1, t, dlc,
                     _sentence(f"¿Cuál de estas es una subclase de la clase de líder {label['es']}?",
                               f"Which of these is a subclass of the {label['en']} leader class?",
                               f"指導者クラス「{label['jp']}」のサブクラスはどれ？"),
                     names, others, why, pool=12)
            self.ask("leaders", "subclass_class", key, 1, t, dlc,
                     _sentence(f"¿A qué clase de líder pertenece la subclase {names['es']}?",
                               f"Which leader class does the subclass {names['en']} belong to?",
                               f"サブクラス「{names['jp']}」はどの指導者クラス？"),
                     label, [(k, v) for k, v in self.classes.items() if k != cls and v], why)

    def traits_of_classes(self):
        class_of = self.by_name("leader_traits", "leader_class")
        type_of = self.by_name("leader_traits", "type")
        veterans = {k: v for k, v in self.traits.items() if v[0]["type"] == "veteran"}
        kinds = (("negative", "trait_negative", 2, "un rasgo negativo", "a negative trait", "マイナスの特性"),
                 ("destiny", "trait_destiny", 4, "un rasgo de destino", "a destiny trait", "運命の特性"))
        for key, (t, names, dlc) in self.traits.items():
            if t["type"] == "subclass":
                continue
            classes = t["leader_class"]
            if len(classes) == 1 and classes[0] in CLASSES:
                label = self.classes[classes[0]]
                cands = [(k, v[1]) for k, v in self.traits.items()
                         if v[0]["type"] != "subclass" and not {classes[0], "all"} & class_of[v[1]["en"].casefold()]]
                tier = {"destiny": 4, "veteran": 3}.get(t["type"], 2)
                if not gq.gives_away(label, names):
                    self.ask("leaders", "trait_class", key, tier, t, dlc,
                             _sentence(f"¿Cuál de estos rasgos de líder es de la clase {label['es']}?",
                                       f"Which of these leader traits belongs to the {label['en']} class?",
                                       f"「{label['jp']}」クラスの指導者特性はどれ？"),
                             names, cands,
                             _sentence(f"{names['es']} es un rasgo de la clase {label['es']}.",
                                       f"{names['en']} is a trait of the {label['en']} class.",
                                       f"「{names['jp']}」は「{label['jp']}」の特性です。"),
                             closeness=lambda k: self.traits[k][0]["type"] != t["type"], pool=80)
            for kind, template, tier, es, en, jp in kinds:
                if t["type"] != kind:
                    continue
                self.ask("leaders", template, key, tier, t, dlc,
                         _sentence(f"¿Cuál de estos rasgos de líder es {es}?",
                                   f"Which of these leader traits is {en}?",
                                   f"次の指導者特性のうち{jp}はどれ？"),
                         names, [(k, v[1]) for k, v in veterans.items() if kind not in type_of[v[1]["en"].casefold()]],
                         _sentence(f"{names['es']} es {es}; los otros son rasgos de veterano.",
                                   f"{names['en']} is {en}; the others are veteran traits.",
                                   f"「{names['jp']}」は{jp}で、他はベテラン特性です。"), pool=150)

    def opposites_and_technologies(self):
        techs = gq.usable_techs(self.d)
        for key, (t, names, dlc) in self.traits.items():
            opposite = [o for o in t["opposites"] if o in self.traits and not gq.gives_away(self.traits[o][1], names)]
            if opposite and t["type"] != "subclass":
                oid = self.b.rng("leaders", "trait_opposite", key).choice(sorted(opposite))
                other, onames, odlc = self.traits[oid]
                cands = [(k, v[1]) for k, v in self.traits.items()
                         if k not in t["opposites"] and key not in v[0]["opposites"] and k != key]
                self.ask("leaders", "trait_opposite", key, 4, t, dlc + odlc,
                         _sentence(f"¿Cuál de estos rasgos es incompatible con el rasgo de líder {names['es']}?",
                                   f"Which of these traits is incompatible with the leader trait {names['en']}?",
                                   f"指導者特性「{names['jp']}」と両立しない特性はどれ？"),
                         onames, cands,
                         _sentence(f"{names['es']} y {onames['es']} se excluyen.",
                                   f"{names['en']} and {onames['en']} exclude each other.",
                                   f"「{names['jp']}」と「{onames['jp']}」は両立しません。"),
                         closeness=lambda k: not set(self.traits[k][0]["leader_class"]) & set(t["leader_class"]), pool=60)
            if len(t["prerequisites"]) == 1 and t["prerequisites"][0] in techs:
                tid = t["prerequisites"][0]
                tech, tnames, tdlc = techs[tid]
                if gq.gives_away(tnames, names):
                    continue
                cands = [(k, v[1]) for k, v in techs.items() if k != tid and not gq.gives_away(v[1], names)]
                self.ask("leaders", "trait_technology", key, 5, t, dlc + tdlc,
                         _sentence(f"¿Qué tecnología exige el rasgo de líder {names['es']}?",
                                   f"Which technology does the leader trait {names['en']} require?",
                                   f"指導者特性「{names['jp']}」に必要な技術はどれ？"),
                         tnames, cands,
                         _sentence(f"{names['es']} requiere la tecnología {tnames['es']}.",
                                   f"{names['en']} requires the technology {tnames['en']}.",
                                   f"「{names['jp']}」には技術「{tnames['jp']}」が必要です。"),
                         closeness=lambda k: (techs[k][0]["area"] != tech["area"], abs(techs[k][0]["tier"] - tech["tier"])))


def generate(b):
    g = Governments(b)
    g.requirements()
    g.titles()
    Council(b).positions()
    leaders = Leaders(b)
    leaders.subclasses()
    leaders.traits_of_classes()
    leaders.opposites_and_technologies()
