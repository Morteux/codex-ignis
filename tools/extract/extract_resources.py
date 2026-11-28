"""Resources of common/strategic_resources with their official names (T4107):
python tools/extract/extract_resources.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import loc


def extract(game):
    warnings, items = [], []
    for file, key, r in game.folder("common/strategic_resources"):
        if not isinstance(r, Block):
            continue
        item = {"id": key, "file": file, **loc(game, key), "tradable": r.get("tradable") is True}
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        items.append(item)
    return DataSet("resources", ["common/strategic_resources"], items, warnings)


if __name__ == "__main__":
    main(extract, __doc__)
