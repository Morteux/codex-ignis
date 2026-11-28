"""Government types of common/governments, the ruler titles they give and the council positions of
common/governments/councilors (T4103): python tools/extract/extract_governments.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, loc, modifier, strings, triggered_modifiers

TITLES = ("ruler_title", "ruler_title_female", "heir_title", "heir_title_female")


def extract(game):
    warnings, governments, titles, councilors = [], [], {}, []
    for file, key, g in game.folder("common/governments"):
        if not isinstance(g, Block):
            continue
        weight = g.get("weight")
        item = {
            "id": key,
            "file": file,
            **loc(game, key),
            **{t: str(g.get(t)) if g.get(t) is not None else None for t in TITLES},
            "weight": weight.get("base") if isinstance(weight, Block) else None,
            "possible": cond(g.get("possible")),
            "dlc": dlc(game, g.get("possible")),
        }
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        governments.append(item)
        for field in TITLES:
            title = item[field]
            if title and title not in titles:
                titles[title] = {"id": title, "file": file, **loc(game, title)}
                if titles[title]["name"] is None:
                    warnings.append(f"{title}: ruler title without an English name")
    for file, key, c in game.folder("common/governments/councilors"):
        if not isinstance(c, Block):
            continue
        item = {
            "id": key,
            "file": file,
            **loc(game, key),
            "civic": str(c.get("civic")) if c.get("civic") is not None else None,
            "leader_class": strings(c.get("leader_class")),
            "modifier": modifier(c.get("modifier")),
            "triggered_modifier": triggered_modifiers(c, "triggered_country_modifier"),
            "is_enclave_councilor": c.get("is_enclave_councilor") is True,
            "possible": cond(c.get("possible")),
            "dlc": dlc(game, c.get("possible")),
        }
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        councilors.append(item)
    return [DataSet("governments", ["common/governments"], governments, warnings),
            DataSet("ruler_titles", ["common/governments"], list(titles.values())),
            DataSet("councilors", ["common/governments/councilors"], councilors)]


if __name__ == "__main__":
    main(extract, __doc__)
