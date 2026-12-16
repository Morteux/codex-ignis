"""Combat data sets for the Testellaris `combat` topic (T5201):
python tools/extract/extract_combat.py [--game DIR]

- armies: common/armies (damage, health, morale and collateral multipliers, recruit time, cost, upkeep);
- bombardment_stances: common/bombardment_stances (planet and army damage, pop kill chance);
- war_goals and casus_belli: common/war_goals (casus belli, total war, surrender acceptance, war
  exhaustion and threat multipliers, the defender's war goal) and common/casus_belli;
- starbase_levels, starbase_modules, starbase_buildings: common/starbase_* (slots, next level,
  cost, upkeep, station modifiers, technologies);
- ship_designs: common/global_ship_designs (ship size and the components of each premade design,
  so the weapons and defences of the crisis, guardian and fauna ships can be read);
- fleet_traits: the commander traits of common/traits with their fleet and army modifiers, which
  the leader_traits set does not read.
"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, loc, numbers_only, resources, simple_resources, strings

ARMY_FIELDS = ("damage", "health", "morale", "morale_damage", "collateral_damage", "war_exhaustion", "time",
               "defensive", "is_pop_spawned", "occupation", "has_morale", "has_species")
WAR_GOAL_FIELDS = ("casus_belli", "hide", "total_war", "set_defender_wargoal", "surrender_acceptance",
                   "war_exhaustion", "threat_multiplier")
STANCE_FIELDS = ("default", "stop_when_armies_dead", "stop_when_ground_combat", "accept_surrender", "abduct_pops",
                 "planet_damage", "army_damage", "min_pops_to_kill_pop")


def scalar(value):
    if isinstance(value, bool) or isinstance(value, (int, float)):
        return value
    return None if value is None or isinstance(value, Block) else str(value)


def extract_armies(game):
    items = []
    for file, key, a in game.folder("common/armies"):
        if not isinstance(a, Block):
            continue
        res = resources(a.get("resources"))
        items.append({
            "id": key, "file": file, **loc(game, key, desc_keys=[key + "_desc"]),
            **{f: scalar(a.get(f)) for f in ARMY_FIELDS},
            "prerequisites": strings(a.get("prerequisites")),
            "cost": simple_resources(res, "cost"), "upkeep": simple_resources(res, "upkeep"), "resources": res,
            "potential": cond(a.get("potential")), "potential_country": cond(a.get("potential_country")),
            "dlc": dlc(game, a.get("potential"), a.get("potential_country")),
        })
    return DataSet("armies", ["common/armies"], items)


def extract_stances(game):
    items = []
    for file, key, s in game.folder("common/bombardment_stances"):
        if not isinstance(s, Block):
            continue
        chance = s.get("kill_pop_chance")
        amount = s.get("kill_pop_amount")
        items.append({
            "id": key, "file": file, **loc(game, key, keys=["bombardment_" + key, key]),
            **{f: scalar(s.get(f)) for f in STANCE_FIELDS},
            "kill_pop_chance": scalar(chance.get("base")) if isinstance(chance, Block) else scalar(chance),
            "kill_pop_amount": numbers_only(amount),
            "trigger": cond(s.get("trigger")),
            "dlc": dlc(game, s.get("trigger")),
        })
    return DataSet("bombardment_stances", ["common/bombardment_stances"], items)


def extract_war_goals(game):
    items = []
    for file, key, w in game.folder("common/war_goals"):
        if not isinstance(w, Block) or file.endswith("wg_example.txt"):
            continue
        items.append({
            "id": key, "file": file, **loc(game, key, keys=["war_goal_" + key, key],
                                           desc_keys=["war_goal_" + key + "_desc", key + "_desc"]),
            **{f: scalar(w.get(f)) for f in WAR_GOAL_FIELDS},
            "potential": cond(w.get("potential")), "possible": cond(w.get("possible")),
            "dlc": dlc(game, w.get("potential"), w.get("possible")),
        })
    goals = DataSet("war_goals", ["common/war_goals"], items)
    cbs = []
    for file, key, c in game.folder("common/casus_belli"):
        if not isinstance(c, Block):
            continue
        cbs.append({
            "id": key, "file": file, **loc(game, key, keys=["casus_belli_" + key, key],
                                           desc_keys=["casus_belli_" + key + "_desc", key + "_desc"]),
            "show_in_diplomacy": scalar(c.get("show_in_diplomacy")),
            "show_notification": scalar(c.get("show_notification")),
            "potential": cond(c.get("potential")), "is_valid": cond(c.get("is_valid")),
            "dlc": dlc(game, c.get("potential"), c.get("is_valid")),
        })
    return [goals, DataSet("casus_belli", ["common/casus_belli"], cbs)]


def extract_starbases(game):
    levels = []
    for file, key, s in game.folder("common/starbase_levels"):
        if not isinstance(s, Block):
            continue
        size = scalar(s.get("ship_size"))
        levels.append({
            "id": key, "file": file, **loc(game, key, keys=[size, key] if size else [key]),
            "ship_size": size, "next_level": scalar(s.get("next_level")),
            "level_weight": scalar(s.get("level_weight")),
            "module_slots": len(s.get("module_slots").values) if isinstance(s.get("module_slots"), Block) else 0,
            "building_slots": len(s.get("building_slots").values) if isinstance(s.get("building_slots"), Block) else 0,
            "dlc": [],
        })
    out = [DataSet("starbase_levels", ["common/starbase_levels"], levels)]
    for name, folder in (("starbase_modules", "common/starbase_modules"), ("starbase_buildings", "common/starbase_buildings")):
        items = []
        for file, key, s in game.folder(folder, repeated=("inline_script",)):
            if not isinstance(s, Block) or key == "inline_script" or file.endswith("00_example.txt"):
                continue
            res = resources(s.get("resources"))
            items.append({
                "id": key, "file": file, **loc(game, key, keys=["sm_" + key, key], desc_keys=["sm_" + key + "_desc", key + "_desc"]),
                "construction_days": scalar(s.get("construction_days")),
                "category": scalar(s.get("category")), "section": scalar(s.get("section")),
                "prerequisites": strings(s.get("prerequisites")),
                "cost": simple_resources(res, "cost"), "upkeep": simple_resources(res, "upkeep"), "resources": res,
                "station_modifier": numbers_only(s.get("station_modifier")),
                "country_modifier": numbers_only(s.get("country_modifier")),
                "potential": cond(s.get("potential")), "possible": cond(s.get("possible")),
                "dlc": dlc(game, s.get("potential"), s.get("possible")),
            })
        out.append(DataSet(name, [folder], items))
    return out


def extract_designs(game):
    items, seen = [], {}
    for file, key, s in game.folder("common/global_ship_designs", repeated=("ship_design",)):
        if key != "ship_design" or not isinstance(s, Block):
            continue
        name = str(s.get("name") or "")
        components = {}
        for sec in s.get_all("section"):
            if not isinstance(sec, Block):
                continue
            for c in sec.get_all("component"):
                if isinstance(c, Block) and c.get("template"):
                    t = str(c.get("template"))
                    components[t] = components.get(t, 0) + 1
        for c in s.get_all("required_component"):
            components[str(c)] = components.get(str(c), 0) + 1
        seen[name] = seen.get(name, 0) + 1
        items.append({
            "id": name if seen[name] == 1 else f"{name}@{seen[name]}", "file": file,
            **loc(game, name), "ship_size": scalar(s.get("ship_size")),
            "sections": [str(x.get("template")) for x in s.get_all("section") if isinstance(x, Block)],
            "components": components, "dlc": [],
        })
    return DataSet("ship_designs", ["common/global_ship_designs"], items)


def extract_fleet_traits(game):
    items = []
    for file, key, t in game.folder("common/traits"):
        if not isinstance(t, Block) or "commander" not in strings(t.get("leader_class")):
            continue
        fleet, army = numbers_only(t.get("fleet_modifier")), numbers_only(t.get("army_modifier"))
        if not fleet and not army:
            continue
        items.append({
            "id": key, "file": file, **loc(game, key),
            "leader_class": strings(t.get("leader_class")),
            "fleet_modifier": fleet, "army_modifier": army,
            "councilor_modifier": numbers_only(t.get("councilor_modifier")),
            "opposites": strings(t.get("opposites")),
            "potential": cond(t.get("leader_potential_add")),
            "dlc": dlc(game, t.get("leader_potential_add")),
        })
    return DataSet("fleet_traits", ["common/traits"], items)


def extract(game):
    return [extract_armies(game), extract_stances(game), *extract_war_goals(game), *extract_starbases(game),
            extract_designs(game), extract_fleet_traits(game)]


if __name__ == "__main__":
    main(extract, __doc__)
