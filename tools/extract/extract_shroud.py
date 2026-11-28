"""The Shroud (T4108): the patrons of common/patrons and their accords, and the events of the Shroud
event files with the official names of their choices:
python tools/extract/extract_shroud.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond, dlc, loc

ACCORDS = ("passive_accord", "active_accord")


def extract(game):
    from extract_events import extract as extract_events
    warnings, patrons, accords, events = [], [], [], []
    for file, key, p in game.folder("common/patrons"):
        if not isinstance(p, Block):
            continue
        covenant = p.get("covenant")
        item = {
            "id": key,
            "file": file,
            **loc(game, key),
            "category": str(p.get("category")),
            "covenant": str(covenant.get("name")) if isinstance(covenant, Block) else None,
            "accords": [],
            "potential": cond(p.get("potential")),
            "dlc": dlc(game, p.get("potential")),
        }
        for kind in ACCORDS:
            for a in p.get_all(kind):
                if not isinstance(a, Block) or a.get("name") is None:
                    continue
                accord = str(a.get("name"))
                item["accords"].append(accord)
                accords.append({"id": accord, "file": file, **loc(game, accord), "patron": key,
                                "kind": kind.split("_")[0]})
        if item["name"] is None:
            warnings.append(f"{key}: no English name")
        patrons.append(item)
    english = game.localisation.language("english")
    for e in extract_events(game).items:
        if "shroud" not in e["file"].split("/")[-1]:
            continue
        events.append({
            "id": e["id"],
            "file": e["file"],
            "name": e["name"],
            "_loc": {"name": e["_loc"]["name"]},
            "options": [{"id": k, **loc(game, k)} for k in e["option_keys"] if k in english],
        })
    return [DataSet("patrons", ["common/patrons"], patrons, warnings),
            DataSet("patron_accords", ["common/patrons"], accords),
            DataSet("shroud_events", ["events"], events)]


if __name__ == "__main__":
    main(extract, __doc__)
