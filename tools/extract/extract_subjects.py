"""Subject empires (T4108): agreement presets, terms and term values, and the specialist subject
types with their perks:
python tools/extract/extract_subjects.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, loc


def blocks(block):
    """The anonymous `{ ... }` entries of a list block."""
    if not isinstance(block, Block):
        return []
    return [v for _, _, v in block.entries if isinstance(v, Block)]


def extract(game):
    warnings = []
    sets = {n: [] for n in ("agreement_presets", "agreement_terms", "agreement_term_values",
                            "specialist_subject_types", "specialist_subject_perks")}
    for file, key, p in game.folder("common/agreement_presets"):
        if not isinstance(p, Block):
            continue
        data = p.get("term_data")
        terms = {}
        if isinstance(data, Block):
            for entry in blocks(data.get("discrete_terms")):
                terms[str(entry.get("key"))] = str(entry.get("value"))
        sets["agreement_presets"].append({
            "id": key, "file": file, **loc(game, key), "terms": terms, "hidden": p.get("hidden") is True,
            "potential": cond(p.get("potential")), "dlc": dlc(game, p.get("potential"))})
    for file, key, t in game.folder("common/agreement_terms"):
        if isinstance(t, Block):
            sets["agreement_terms"].append({"id": key, "file": file, **loc(game, key),
                                            "term_type": str(t.get("term_type")), "hidden": t.get("hidden") is True})
    for file, key, v in game.folder("common/agreement_term_values"):
        if isinstance(v, Block) and v.get("term") is not None:
            sets["agreement_term_values"].append({"id": key, "file": file, **loc(game, key), "term": str(v.get("term"))})
    for file, key, s in game.folder("common/specialist_subject_types"):
        if not isinstance(s, Block) or s.get("preferred_ethic") is None:
            continue
        levels = []
        for level in blocks(s.get("levels")):
            perks = level.get("perks")
            levels.append({"xp_for_next": level.get("experience_needed_for_next_level"),
                           "perks": [str(x) for x in perks.values] if isinstance(perks, Block) else []})
        sets["specialist_subject_types"].append({
            "id": key, "file": file, **loc(game, key), "preferred_ethic": str(s.get("preferred_ethic")),
            "levels": levels})
    for file, key, perk in game.folder("common/specialist_subject_perks"):
        if isinstance(perk, Block):
            sets["specialist_subject_perks"].append({"id": key, "file": file, **loc(game, key),
                                                     "main_perk": perk.get("main_perk") is True})
    return [DataSet(name, ["common/" + name], items, warnings if i == 0 else [])
            for i, (name, items) in enumerate(sets.items())]


if __name__ == "__main__":
    main(extract, __doc__)
