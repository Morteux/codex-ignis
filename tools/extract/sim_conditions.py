"""Game conditions → rules of the planet simulator (T5101, PLANET_SIM_GDD.md §6.3).

Translator.node(text) reads a condition of the generated data sets (Paradox text), expands its scripted triggers
(scripted_triggers.json) and gives a node:
  True / False, a rule of js/building-requirements.js or js/job-swaps.js (a dict), ("and", [nodes]), ("or", [nodes])
  or ("not", node).
What the simulator does not model is an {"type": "unmodelled"} rule, with the i18n key of the thing it names
("gn:<set>/<game id>", an official game name) when it has one.

as_effect(node) is the condition of something the game gives: what is not modelled is absent (false).
as_swap(node) is the same, but keeps the named unmodelled conditions, so the interface can list them.
as_requirements(node) is the list of requirements of a building: unmodelled ones are shown and never block.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdx.parser import Block, parse  # noqa: E402

# Scopes the simulator has nothing in: every condition inside them is absent.
ABSENT_SCOPES = {
    "federation", "owner.federation", "overlord", "owner.overlord", "owner.overlord.species", "ruler", "owner.ruler", "leader", "governor",
    "branch_office_owner", "ideology", "owner.ideology", "solar_system", "sector", "capital_scope", "capital_scope.solar_system",
    "owner.capital_scope.solar_system", "growing_species", "colony.growing_species", "colony.orbital_defence", "colony.orbital_defence.starbase",
    "planet.orbital_defence", "starbase", "ship.starbase", "fleet.starbase", "ship.orbit", "any_owned_leader", "any_owned_pop_group",
    "any_owned_species", "any_owned_planet", "any_system_planet", "any_starbase_in_system", "controller", "owner_or_space_owner", "country",
}
# Blocks whose content is the condition itself.
PLAIN_SCOPES = {
    "owner", "planet", "colony", "root", "root.owner", "planet.owner", "colony.owner", "prev", "prev.owner", "from", "this", "space_owner",
    "hidden_trigger", "custom_tooltip", "species", "owner_species", "founder_species", "owner_main_species", "AND", "carrier",
}
TEXT_KEYS = {"fail_text", "success_text", "text", "tooltip"}
# Body type ids of js/celestial-data.js (PLANET_TYPES) for the ring worlds (T5610).
RINGWORLDS = ["ringworld", "shatteredRingworld"]
# Scripted triggers with a direct meaning (their own text counts empire expenses, AI needs...).
TRIGGERS = {
    "country_uses_consumer_goods": {"type": "notGestalt"},
    "country_uses_food": True,
    "country_uses_bio_ships": False,
    "has_any_tradition": False,
    "is_lithoid": {"type": "species", "ids": ["lithoid"]},
    "is_infernal": {"type": "species", "ids": ["infernal"]},
    "is_robotic": {"type": "species", "ids": ["machine"]},
    "has_upgraded_capital": {"type": "capitalTier", "min": 2},
    "has_major_upgraded_capital": {"type": "capitalTier", "min": 3},
    "has_fully_upgraded_capital": {"type": "capitalTier", "min": 4},
    "ringworld_output_boost": {"type": "celestial", "ids": RINGWORLDS},
}
ARCHETYPES = {"MACHINE": ["machine"], "LITHOID": ["lithoid"], "INFERNAL": ["infernal"], "BIOLOGICAL": ["organic"], "ROBOT": []}
TRAITS = {"trait_machine_unit": ["machine"], "trait_mechanical": [], "trait_lithoid": ["lithoid"], "trait_infernal": ["infernal"]}
# key → value the simulator always has.
ALWAYS = {
    "exists": True, "is_country_type": None, "is_ai": False, "is_sapient": True, "host_has_dlc": True,
    "is_primitive": False, "days_passed": False, "is_same_value": True, "carrier_is_type": None, "is_being_purged": False,
    "is_being_assimilated": False, "has_owner": True, "is_terraforming": False, "num_uncleared_blockers": True, "is_hostile": False,
    "has_branch_office": True,
}
# `has_modifier` written by a colony designation.
DESIGNATION_MODIFIERS = {"resort_colony": "col_resort", "slave_colony": "col_slave", "penal_colony": "col_penal"}
# `has_climate` → celestial bodies of that climate.
CLIMATES = {"wet": ["ocean", "continental", "tropical"], "dry": ["arid", "desert", "savannah"], "frozen": ["alpine", "arctic", "tundra"]}
BODIES = {"pc_ringworld_habitable": RINGWORLDS[0], "pc_shattered_ring_habitable": RINGWORLDS[1]}
# Bodies with `is_artificial_planet` in the game.
ARTIFICIAL = [*RINGWORLDS, "habitat", "synapticLathe"]
# Edicts whose effect is written in a job (the other edicts are whole in js/edict-data.js): game id → simulator id.
EDICTS = {"thought_enforcement": "thoughtEnforcement", "thought_enforcement_gestalt": "thoughtPreEmption"}
# Unmodelled things with an official name: key of the condition → data set.
NAMED = {
    "has_origin": "origins", "has_ascension_perk": "ascension_perks",
    "has_trait": "species_traits", "has_valid_civic": "civics", "has_civic": "civics", "has_edict": "edicts", "has_deposit": "deposits",
    "has_building": "buildings", "has_active_building": "buildings", "has_authority": "authorities", "has_zone": "zones", "zone": "zones",
    "has_modifier": "static_modifiers", "has_policy_flag": "policies", "has_designation": "designations", "has_ethic": "ethics",
    "is_planet_class": "planet_classes", "has_district": "districts",
}


def tree_id(category):
    """Simulator id of a tradition tree (T5614): the game id without its "tradition_" prefix."""
    return category[len("tradition_"):] if category.startswith("tradition_") else category


def load(data_dir, name):
    with open(os.path.join(data_dir, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def neg(node):
    if isinstance(node, bool):
        return not node
    if isinstance(node, tuple) and node[0] == "not":
        return node[1]
    return ("not", node)


def _key(node):
    return json.dumps(node, sort_keys=True)


def combine(op, nodes):
    """and / or with constants folded, nested groups flattened, repeated nodes dropped and same-type rules joined."""
    unit = op == "and"
    flat = []
    for n in nodes:
        for m in (n[1] if isinstance(n, tuple) and n[0] == op else [n]):
            if m is unit:
                continue
            if m is (not unit):
                return not unit
            if _key(m) not in map(_key, flat):
                flat.append(m)
    if any(_key(neg(m)) in map(_key, flat) for m in flat):
        return not unit
    if not unit:
        joined = {}
        for m in list(flat):
            field = isinstance(m, dict) and next((f for f in ("ids", "keys") if f in m), None)
            if not field:
                continue
            k = m["type"]
            if k in joined:
                joined[k][field] = list(dict.fromkeys(joined[k][field] + m[field]))
                flat.remove(m)
            else:
                joined[k] = copy = {**m, field: list(m[field])}
                flat[flat.index(m)] = copy
    # a or (a and b) = a ; a and (a or b) = a
    inner = "or" if unit else "and"
    flat = [m for m in flat if not (isinstance(m, tuple) and m[0] == inner and any(_key(x) in [_key(o) for o in flat if o is not m] for x in m[1]))]
    if not flat:
        return unit
    return flat[0] if len(flat) == 1 else (op, flat)


class Translator:
    def __init__(self, data_dir, sim, game_ids):
        """game_ids: {set: {game id: simulator id}} of what the simulator has."""
        self.triggers = {t["id"]: t["trigger"] for t in load(data_dir, "scripted_triggers")["items"]}
        self.values = {t["id"]: t["value"] for t in load(data_dir, "script_values")["items"]}
        self.names = load(data_dir, "localisation/english")["sets"]
        self.ids = game_ids
        # T5614: a tradition is met when the user marks its whole tree (js/tradition-data.js, id without "tradition_").
        self.tradition_tree = {t["id"]: tree_id(t["category"]) for t in load(data_dir, "traditions")["items"] if t.get("category")}
        self.techs = {t["id"]: t for t in load(data_dir, "technologies")["items"]}
        self._tech_path = set()
        self.unknown = {}
        self.swap_rules = {}  # scripted trigger → rule of the job swap it is the condition of (build_sim_jobs.py)
        self._cache = {}

    # -- names
    def unmodelled(self, set_name=None, gid=None):
        rule = {"type": "unmodelled"}
        name = (self.names.get(set_name) or {}).get(str(gid)) if set_name else None
        if name and "$" not in name:
            rule["i18nKey"] = f"gn:{set_name}/{gid}"
        return rule

    # -- conditions
    def node(self, text, path=()):
        if text is None or text == "":
            return True
        if text not in self._cache:
            self._cache[text] = self.block(parse(text), path)
        return self._cache[text]

    def block(self, block, path=(), op="and"):
        nodes, chain = [], None  # chain: conditions of the if / else_if blocks before this one, negated
        for key, operator, value in block.entries:
            if key is None or key in TEXT_KEYS:
                continue
            name = str(key).rstrip("?")
            if name in ("if", "else_if", "else"):
                if name == "if" or chain is None:
                    chain = []
                limit = value.get("limit")
                cond = self.block(limit, path) if isinstance(limit, Block) else True
                body = self.block(Block([e for e in value.entries if e[0] != "limit"]), path)
                chain_met = combine("and", [neg(c) for c in chain] + [cond])
                nodes.append(combine("or", [neg(chain_met), body]))
                chain.append(cond)
                continue
            nodes.append(self.entry(name, operator, value, path))
        return combine(op, nodes)

    def entry(self, name, operator, value, path):
        if name in ("OR", "any_of"):
            return self.block(value, path, "or")
        if name in ("NOT", "NOR"):
            return neg(self.block(value, path, "or"))
        if name == "NAND":
            return neg(self.block(value, path))
        if name in self.swap_rules and isinstance(value, bool):
            return self.swap_rules[name] if value else neg(self.swap_rules[name])
        if name in TRIGGERS and isinstance(value, bool):
            return TRIGGERS[name] if value else neg(TRIGGERS[name])
        if name in self.triggers and isinstance(value, bool):
            if name in path:
                return False
            node = self.node(self.triggers[name], path + (name,))
            return node if value else neg(node)
        if isinstance(value, Block):
            # "in the system of the empire capital": the simulator only knows whether this planet is the capital
            if name.startswith(("capital_scope", "owner.capital_scope")) and [k for k, _, _ in value.entries] == ["is_same_value"]:
                return {"type": "empireCapital"}
            # the ruler's home planet is read as the capital of the empire; an imperial ruler always has the heir trait
            keys = [(k, str(v)) for k, _, v in value.entries]
            if name in ("ruler", "owner.ruler") and keys and keys[0][0] == "is_background_planet":
                return {"type": "empireCapital"}
            if name == "ruler" and keys == [("has_trait", "trait_imperial_heir")]:
                return {"type": "authority", "ids": ["imperial"]}
            if name == "has_zone":
                return self.leaf("zone", "=", value.get("zone"))
            if name in PLAIN_SCOPES:
                return self.block(value, path)
            if name == "has_holding":  # a branch office building or an overlord holding
                return self.leaf("has_building", "=", value.get("holding"))
            if name == "habitability":
                return {"type": "unmodelled", "i18nKey": "swapReqPlanetHabitabilityForMainSpeciesIs"}
            if name not in ABSENT_SCOPES:
                self.unknown.setdefault("{} " + name, 0)
                self.unknown["{} " + name] += 1
            return self.unmodelled()
        if "." in name and name.rsplit(".", 1)[0] in PLAIN_SCOPES:
            name = name.rsplit(".", 1)[1]
        return self.leaf(name, operator, value)

    def known(self, set_name, gid):
        return self.ids.get(set_name, {}).get(str(gid))

    def leaf(self, name, operator, value):
        v = str(value)
        if name == "always":
            return bool(value)
        if name == "exists":
            return v in ("owner", "planet", "colony", "this", "root", "from", "carrier", "space_owner", "solar_system", "prev", "owner_species", "founder_species",
                         "colony.owner", "planet.owner") or (self.unmodelled() if v == "ideology" else False)
        if name == "is_country_type":
            return v == "default"
        if name == "carrier_is_type":
            return v == "planet"
        if name == "is_nomadic":  # T5612: the "Imperio nómada" box of the Empire tab
            node = {"type": "nomadic"}
            return node if value is not False else neg(node)
        if name in ALWAYS:
            met = ALWAYS[name]
            return met if value is not False else not met
        if name == "has_ethic":
            ethic = self.known("ethics", v)
            if ethic == "gestaltConsciousness":
                return {"type": "gestalt"}
            return {"type": "ethicExact", "ids": [ethic]} if ethic else False
        if name == "has_authority":
            authority = self.known("authorities", v)
            return {"type": "authority", "ids": [authority]} if authority else self.unmodelled("authorities", v)
        if name in ("has_valid_civic", "has_civic"):
            civic = self.known("civics", v)
            return {"type": "civic", "keys": [civic]} if civic else self.unmodelled("civics", v)
        if name == "has_origin":
            # T5604: every origin the simulator offers (js/origin-data.js) is a real rule; Wilderness keeps its own text.
            origin = self.known("origins", v)
            if not origin:
                return self.unmodelled("origins", v)
            return {"type": "origin", "ids": [origin], **({"i18nKey": "reqWildernessOrigin"} if origin == "wilderness" else {})}
        if name in ("has_active_building", "has_building"):
            return {"type": "building", "ids": [self.known("buildings", v) or v]}
        if name == "has_edict" and v in EDICTS:
            return {"type": "edict", "ids": [EDICTS[v]]}
        if name == "zone":
            zone = self.known("zones", v)
            return {"type": "zone", "ids": [zone]} if zone else self.unmodelled("zones", v)
        if name == "is_planet_class":
            body = BODIES.get(v) or self.known("planet_classes", v)
            return {"type": "celestial", "ids": [body]} if body else self.unmodelled("planet_classes", v)
        if name == "has_climate" and v in CLIMATES:
            return {"type": "celestial", "ids": CLIMATES[v]}
        if name == "is_capital":
            node = {"type": "empireCapital"}
            return node if value else neg(node)
        if name == "is_artificial":
            node = {"type": "celestial", "ids": ARTIFICIAL}
            return node if value else neg(node)
        if name == "is_ringworld":
            node = {"type": "celestial", "ids": RINGWORLDS}
            return node if value else neg(node)
        if name in ("has_designation", "has_modifier"):
            gid = v if name == "has_designation" else DESIGNATION_MODIFIERS.get(v)
            if gid:
                designation = self.known("designations", gid)
                return {"type": "designation", "ids": [designation]} if designation else self.unmodelled("designations", gid)
            modifier = self.known("planet_modifiers", v) or self.known("static_modifiers", v)
            return {"type": "planetModifier", "ids": [modifier]} if modifier else self.unmodelled("static_modifiers", v)
        if name == "is_archetype":
            ids = ARCHETYPES.get(v)
            return {"type": "species", "ids": ids} if ids else False
        if name == "has_trait" and v in TRAITS:
            return {"type": "species", "ids": TRAITS[v]} if TRAITS[v] else False
        if name == "is_species_class":
            ids = ARCHETYPES.get(v)
            return {"type": "species", "ids": ids} if ids else self.unmodelled()
        if name == "capital_tier" and isinstance(value, (int, float)):
            n = int(value)
            if operator in (">=", ">"):
                return {"type": "capitalTier", "min": n + (operator == ">")}
            if operator in ("<", "<="):
                return neg({"type": "capitalTier", "min": n + (operator == "<=")})
            return combine("and", [{"type": "capitalTier", "min": n}, neg({"type": "capitalTier", "min": n + 1})])
        if name == "has_deposit" and self.known("deposits", v):
            return {"type": "blocker", "ids": [self.known("deposits", v)]}  # T5611: a deposit the user places on the planet
        if name in ("has_tradition", "has_active_tradition"):
            tree = self.tradition_tree.get(v)
            node = {"type": "tradition", "ids": [tree]} if tree else self.unmodelled("traditions", v)
            return neg(node) if value is False else node
        if name == "has_technology":
            node = self.technology(v)
            return neg(node) if value is False else node
        if name in NAMED:
            return self.unmodelled(NAMED[name], v)
        self.unknown.setdefault(name, 0)
        self.unknown[name] += 1
        node = self.unmodelled()
        return neg(node) if value is False else node

    def technology(self, gid):
        """T5614 (owner, 2026-12-24, T5607): every technology counts as researched, but the repeatable ones and the ones only an
        event gives (unmodelled: shown, never met in what the game gives); a technology whose `potential` the empire may not meet
        is researched when its potential holds."""
        tech = self.techs.get(gid)
        if not tech or tech["flags"].get("repeatable") or tech["flags"].get("event") or tech.get("levels"):
            return self.unmodelled("technologies", gid)
        if not tech.get("potential") or gid in self._tech_path:
            return True
        self._tech_path.add(gid)
        try:
            return self.block(parse(tech["potential"]))
        finally:
            self._tech_path.discard(gid)

    # -- results
    def as_effect(self, node):
        """Rule of an effect (True = always, False = never): nothing unmodelled is there."""
        return to_rule(drop_unmodelled(node, named=False))

    def as_swap(self, node):
        return to_rule(drop_unmodelled(node, named=True))

    def as_requirements(self, node):
        """`requires` of a building and whether the simulator could ever meet them (False = only obtained another way)."""
        node = requirement(node)
        if isinstance(node, bool):
            return [], node
        return [to_rule(n) for n in (node[1] if isinstance(node, tuple) and node[0] == "and" else [node])], True


def is_unmodelled(node):
    return isinstance(node, dict) and node["type"] == "unmodelled"


def drop_unmodelled(node, named, positive=True):
    if is_unmodelled(node):
        return node if named and positive and node.get("i18nKey") else False
    if isinstance(node, tuple):
        if node[0] == "not":
            return neg(drop_unmodelled(node[1], named, not positive))
        return combine(node[0], [drop_unmodelled(n, named, positive) for n in node[1]])
    return node


def requirement(node, positive=True):
    """Negations pushed down; named unmodelled requirements kept, the other ones met."""
    if isinstance(node, tuple) and node[0] == "not":
        return requirement(node[1], not positive)
    if isinstance(node, tuple):
        op = node[0] if positive else ("or" if node[0] == "and" else "and")
        nodes = [requirement(n, positive) for n in node[1]]
        if op == "or":
            modelled = [n for n, raw in zip(nodes, node[1]) if not (is_unmodelled(raw) and positive)]
            if any(n is not False for n in modelled):
                nodes = modelled
        return combine(op, nodes)
    if is_unmodelled(node):
        return node if positive and node.get("i18nKey") else True
    return node if positive else neg(node)


OPPOSITE = {"gestalt": "notGestalt", "notGestalt": "gestalt", "civic": "notCivic", "authority": "notAuthority", "celestial": "notCelestial",
            "designation": "notDesignation", "species": "notSpecies", "nomadic": "notNomadic", "notNomadic": "nomadic"}


def to_rule(node):
    if isinstance(node, bool) or isinstance(node, dict):
        return node
    if node[0] == "not":
        inner = node[1]
        if isinstance(inner, dict) and inner["type"] in OPPOSITE:
            return {**inner, "type": OPPOSITE[inner["type"]]}
        if isinstance(inner, dict) and inner["type"] == "origin":
            return {"type": "notOrigin", "ids": inner["ids"], **({"i18nKey": "reqNotWildernessOrigin"} if inner["ids"] == ["wilderness"] else {})}
        return {"type": "not", "rule": to_rule(inner)}
    return {"type": "all" if node[0] == "and" else "anyOf", "rules": [to_rule(n) for n in node[1]]}


_VALUE = re.compile(r"^(?:[\w.?]+\.)?value:(\w+)((?:\|[^|]*)*)$")


def script_value_call(text):
    """`value:name|PARAM|x|` → (name, {PARAM: x}) or None."""
    m = _VALUE.match(str(text).strip())
    if not m:
        return None
    parts = m.group(2).strip("|").split("|") if m.group(2).strip("|") else []
    return m.group(1), dict(zip(parts[::2], parts[1::2]))
