"""Templates of T4110 on the data of 4.6.0: event texts (events/, every event with a window).

Asks which choice an event offers, in which event a choice is made and which DLC adds an event, with
the official es/en/jp title and option names. Only titles used by one event and choices said by one
event (12–80 characters, not a bare "OK") are asked. The DLC comes from the event's own conditions
and from the name of its file (EVENT_FILES; a file that names no pack is base game only if it is in
BASE_FILES, otherwise its events are not asked). Crisis files go to the topic `crises`, fallen empire
files to `fallen_empires`; the Shroud files are asked by q_relics.

Runs only on rulesets that have these data sets (generate_questions.RULESETS)."""
import re

import generate_questions as gq
from q_traditions import Content

CAPS = {"event_option": 40, "option_event": 40, "event_dlc": 25}
# Parts of an event file name and the DLC their content needs (the first that matches)
EVENT_FILES = (
    ("ancient_relics", "Ancient Relics Story Pack"), ("arcsite", "Ancient Relics Story Pack"),
    ("distant_stars", "Distant Stars Story Pack"), ("paragon", "Galactic Paragons"),
    ("nomads", "Nomads"), ("machine_age", "The Machine Age"), ("first_contact", "First Contact Story Pack"),
    ("federations", "Federations"), ("forceofwill", "Willpower"), ("leviathans", "Leviathans Story Pack"),
    ("war_in_heaven", "Leviathans Story Pack"), ("astral", "Astral Planes"), ("overlord", "Overlord"),
    ("biogenesis", "BioGenesis"), ("wilderness", "BioGenesis"), ("nemesis", "Nemesis"),
    ("grand_archive", "Grand Archive"), ("cosmic_storms", "Cosmic Storms"), ("infernals", "Infernals Species Pack"),
    ("toxoids", "Toxoids Species Pack"), ("aquatics", "Aquatics Species Pack"), ("necroids", "Necroids Species Pack"),
    ("plantoid", "Plantoids Species Pack"), ("synthetic_dawn", "Synthetic Dawn Story Pack"),
    ("apocalypse", "Apocalypse"), ("megacorp", "Megacorp"), ("caravaneer", "Megacorp"),
)
# Files (without the trailing numbers) whose events are base game unless their conditions name a DLC
BASE_FILES = {
    "anomaly_events", "colony_events", "precursor_events", "crisis_events", "situation_events", "country_events",
    "observation_events", "story_events", "leader_events", "faction_events", "unrest_events", "crime_events",
    "diplomatic_events", "envoy_events", "uplifting_events", "terraforming_events", "planet_destruction_events",
    "galactic_community_events", "failures_events", "progress_events", "pirate_events", "unique_system_events",
    "fallen_empire_events", "fallen_empire_tasks", "fallen_empire_awakening_events", "strange_worlds_events",
    "strange_worlds_observation_events", "strange_worlds_terraforming_events",
}
CRISIS_PARTS = ("crisis",)
FALLEN_PARTS = ("fallen_empire", "war_in_heaven")
WORDS = {
    "events": ("el evento", "the event", "イベント"),
    "crises": ("el evento de crisis", "the crisis event", "危機のイベント"),
    "fallen_empires": ("el evento de imperio caído", "the fallen empire event", "堕落帝国のイベント"),
}


def _sentence(es, en, jp):
    return {"es": es, "en": en, "jp": jp}


def file_stem(e):
    return re.sub(r"(_\d+)+$", "", e["file"].split("/")[-1][:-len(".txt")])


def topic_of(e):
    stem = file_stem(e)
    if any(p in stem for p in FALLEN_PARTS):
        return "fallen_empires"
    if any(p in stem for p in CRISIS_PARTS):
        return "crises"
    return "events"


def file_dlc(e):
    """DLC named by the file of an event: [pack], [] for a base file, or None for an unknown file."""
    stem = file_stem(e)
    for part, dlc in EVENT_FILES:
        if part in stem:
            return [dlc]
    return [] if stem in BASE_FILES else None


class Events(Content):
    def generate(self):
        events = [e for e in self.d.items("events") if "shroud" not in e["file"].split("/")[-1]]
        known = {}
        for e in events:
            fd = file_dlc(e)
            if fd is None:
                continue
            reliable, dlc = gq.condition_check(e, ("trigger", "pre_triggers"))
            if reliable:
                known[e["id"]] = (e, list(dict.fromkeys(dlc + fd)))
        titles = self.unique("events", [e["id"] for e in self.d.items("events")])
        labels = {o["id"]: self.d.label("events", o["id"]) for e in events for o in e.get("options") or []}
        used = {}
        for e in self.d.items("events"):
            for o in e.get("options") or []:
                n = labels.get(o["id"])
                if n:
                    used.setdefault(n["en"].casefold(), set()).add(e["id"])
        own = {}
        for key, (e, _) in known.items():
            for o in e.get("options") or []:
                n = labels[o["id"]]
                if n and used[n["en"].casefold()] == {key} and 12 <= len(n["en"]) <= 80:
                    own.setdefault(key, []).append((o["id"], n))
        dlc_names = {x["name"]: x["category"] for x in self.d.items("dlc") if x["affects_gameplay"]}
        for key, (e, dlc) in sorted(known.items()):
            if key not in titles or len(titles[key]["en"]) > 50:
                continue
            title = titles[key]
            topic = topic_of(e)
            w = WORDS[topic]
            if key in own:
                rng = self.b.rng(topic, "event_option", key)
                oid, choice = rng.choice(sorted(own[key], key=lambda x: x[0]))
                if not gq.gives_away(title, choice):
                    why = _sentence(f"«{choice['es']}» es una opción d{w[0]} «{title['es']}».",
                                    f"“{choice['en']}” is a choice of {w[1]} {title['en']}.",
                                    f"「{choice['jp']}」は{w[2]}「{title['jp']}」の選択肢です。")
                    others = [(i, n) for k, v in own.items() if k != key and topic_of(known[k][0]) == topic for i, n in v[:1]]
                    self.ask(topic, "event_option", key, 4 if not dlc else 5, e, dlc,
                             _sentence(f"¿Cuál de estas opciones ofrece {w[0]} «{title['es']}»?",
                                       f"Which of these choices does {w[1]} {title['en']} offer?",
                                       f"{w[2]}「{title['jp']}」にある選択肢はどれ？"),
                             choice, others, why, pool=300)
                    cands = [(k, n) for k, n in titles.items() if k != key and k in known and len(n["en"]) <= 50
                             and topic_of(known[k][0]) == topic and not gq.gives_away(n, choice)]
                    self.ask(topic, "option_event", key, 4 if not dlc else 5, e, dlc,
                             _sentence(f"¿En qué evento se puede elegir «{choice['es']}»?",
                                       f"In which event can you choose “{choice['en']}”?",
                                       f"「{choice['jp']}」を選べるイベントはどれ？"),
                             title, cands, why, pool=300)
            # which DLC adds it
            fd = file_dlc(e)
            if len(dlc) == 1 and fd == dlc and dlc[0] in dlc_names:
                pack = dlc[0]
                self.ask(topic, "event_dlc", key, 3, e, dlc,
                         _sentence(f"¿Qué DLC añade {w[0]} «{title['es']}»?",
                                   f"Which DLC adds {w[1]} {title['en']}?",
                                   f"{w[2]}「{title['jp']}」を追加するDLCはどれ？"),
                         gq.same(pack), [(n, gq.same(n)) for n in dlc_names if n != pack],
                         _sentence(f"{title['es']} es un evento de {pack}.", f"{title['en']} is an event of {pack}.",
                                   f"「{title['jp']}」は「{pack}」のイベントです。"),
                         closeness=lambda k: dlc_names[k] != dlc_names[pack], pool=12)


def generate(b):
    Events(b).generate()
