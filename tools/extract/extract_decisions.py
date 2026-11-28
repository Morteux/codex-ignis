"""Planetary decisions of common/decisions (T4107): python tools/extract/extract_decisions.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, loc, resources, simple_resources


def extract(game):
    warnings, items = [], []
    for file, key, d in game.folder("common/decisions"):
        if not isinstance(d, Block):
            continue
        res = resources(d.get("resources"))
        item = {
            "id": key,
            "file": file,
            **loc(game, key),
            "cost": simple_resources(res, "cost"),
            "resources": res,
            "owned_planets_only": d.get("owned_planets_only") is True,
            "potential": cond(d.get("potential")),
            "allow": cond(d.get("allow")),
            "effect": cond(d.get("effect")),
            "dlc": dlc(game, d.get("potential"), d.get("allow")),
        }
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        items.append(item)
    return DataSet("decisions", ["common/decisions"], items, warnings)


if __name__ == "__main__":
    main(extract, __doc__)
