"""Leader classes of common/leader_classes and leader traits of common/traits (the ones with a
leader_class; species traits are extract_species_traits.py) (T4103):
python tools/extract/extract_leaders.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, loc, modifier, strings


def extract(game):
    warnings, classes, traits = [], [], []
    for file, key, c in game.folder("common/leader_classes"):
        if not isinstance(c, Block):
            continue
        item = {
            "id": key,
            "file": file,
            **loc(game, str(c.get("name") or key)),
            "can_govern_planet": c.get("can_govern_planet") is True,
            "can_have_traits": c.get("can_have_traits") is True,
            "max_trait_points": c.get("max_trait_points"),
            "leader_capacity": c.get("leader_capacity"),
        }
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        classes.append(item)
    for file, key, t in game.folder("common/traits"):
        if not isinstance(t, Block) or t.get("leader_class") is None:
            continue
        item = {
            "id": key,
            "file": file,
            **loc(game, key),
            "leader_class": strings(t.get("leader_class")),
            "type": str(t.get("leader_trait_type")) if t.get("leader_trait_type") is not None else None,
            "replace_traits": strings(t.get("replace_traits")),
            "prerequisites": strings(t.get("prerequisites")),
            "opposites": strings(t.get("opposites")),
            "modifier": modifier(t.get("modifier")),
            "councilor_modifier": modifier(t.get("councilor_modifier")),
            "potential": cond(t.get("leader_potential_add")),
            "dlc": dlc(game, t.get("leader_potential_add")),
        }
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        traits.append(item)
    return [DataSet("leader_classes", ["common/leader_classes"], classes, warnings),
            DataSet("leader_traits", ["common/traits"], traits)]


if __name__ == "__main__":
    main(extract, __doc__)
