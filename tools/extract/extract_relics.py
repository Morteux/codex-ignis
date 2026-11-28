"""Relics of common/relics and the actions paid with Minor Artifacts of common/artifact_actions
(T4108): python tools/extract/extract_relics.py [--game DIR] [--icons [DIR]]"""
import os

from pdx.localisation import parse_yml
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, icon, loc, modifier, resources, simple_resources, triggered_modifiers

RELIC_ICONS = "gfx/interface/icons/relics/"


def name_files(game, keys):
    """{key: name of the English localisation file that defines it} (which content a name comes with)."""
    out = {}
    for path in game.localisation.files("english"):
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            _, texts = parse_yml(f.read())
        stem = os.path.basename(path).replace("_l_english.yml", "")
        out.update({k: stem for k in keys if k in texts})
    return out


def extract(game):
    warnings, relics, actions = [], [], []
    for file, key, r in game.folder("common/relics"):
        if not isinstance(r, Block):
            continue
        res = resources(r.get("resources"))
        relics.append({
            "id": key,
            "file": file,
            **loc(game, key),
            "cost": simple_resources(res, "cost"),
            "activation_duration": r.get("activation_duration"),
            "score": r.get("score"),
            "passive": triggered_modifiers(r, "triggered_country_modifier"),
            "active_effect": cond(r.get("active_effect")),
            "possible": cond(r.get("possible")),
            "dlc": dlc(game, r.get("possible")),
            "icon": icon(game, "relics", sprite=str(r.get("portrait") or ""), textures=[RELIC_ICONS + key + ".dds"]),
        })
    files = name_files(game, {r["id"] for r in relics})
    for r in relics:
        r["name_file"] = files.get(r["id"])
        if r["name"] is None:
            warnings.append(f"{r['id']}: no English name")
    for file, key, a in game.folder("common/artifact_actions"):
        if not isinstance(a, Block):
            continue
        res = resources(a.get("resources"))
        item = {
            "id": key,
            "file": file,
            **loc(game, key),
            "cost": simple_resources(res, "cost"),
            "modifier": modifier(a.get("modifier")),
            "potential": cond(a.get("potential")),
            "allow": cond(a.get("allow")),
            "dlc": dlc(game, a.get("potential"), a.get("allow")),
        }
        actions.append(item)
    return [DataSet("relics", ["common/relics"], relics, warnings),
            DataSet("artifact_actions", ["common/artifact_actions"], actions)]


if __name__ == "__main__":
    main(extract, __doc__)
