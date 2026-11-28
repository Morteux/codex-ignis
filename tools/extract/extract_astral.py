"""Astral rifts of common/astral_rifts, with the relic each one can give (T4108):
python tools/extract/extract_astral.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, loc, strings


def extract(game):
    warnings, items = [], []
    for file, key, r in game.folder("common/astral_rifts"):
        if not isinstance(r, Block):
            continue
        name = str(r.get("name") or key)
        flags = strings(r.get("flags"))
        relic = None
        if "can_reward_relic" in flags:
            relic = next((f for f in flags if f.startswith("r_")), None)
        item = {
            "id": key,
            "file": file,
            **loc(game, name),
            "event": str(r.get("event")) if r.get("event") is not None else None,
            "relic": relic,
            "randomized": r.get("randomized") is not False,
            "event_weight": cond(r.get("event_weight")),
            "dlc": dlc(game, r.get("event_weight")),
        }
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        items.append(item)
    return DataSet("astral_rifts", ["common/astral_rifts"], items, warnings)


if __name__ == "__main__":
    main(extract, __doc__)
