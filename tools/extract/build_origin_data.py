"""Origins of the planet simulator (js/origin-data.js ORIGIN_DATA) from the extracted origins (T5604):
python tools/extract/build_origin_data.py [--data DIR] [--out FILE] [--check]

Every origin with a name key in data/localisation/game-name-keys.json (`origin…` keys: the playable origins with an
official name) becomes an entry: simulator id (`origin_tree_of_life` → `treeOfLife`), name key, icon, DLC, whether it
is nomadic (`is_nomadic = yes` in `possible`) and its requirement groups in the format of js/civic-rules.js. The groups
come from the `ethics` / `authority` / `civics` blocks of its `potential` and `possible` (same parser as
build_civic_rules.py), plus one excluding group with the civics whose own `possible` forbids the origin
(`origin = { NOT/NOR = { value = … } }`). Species, graphical culture, homeworld class and DLC conditions are not
modelled and left out. `effects`: the planet effects of its `modifier`, translated as the civic effects
(build_civic_effects.py MODIFIERS); the planet modifiers in ORIGIN_NOT_APPLIED are not modelled yet (Architect GDD
§10.1). --check exits 1 if the file is not up to date and writes nothing."""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdx.parser import Block, parse  # noqa: E402
import build_civic_rules as bcr  # noqa: E402
import build_civic_effects as bce  # noqa: E402

ROOT = bcr.ROOT
OUT = os.path.join(ROOT, "js", "origin-data.js")


# Origin planet modifiers with no equivalent in the simulator yet (the build speed is applied by
# js/planet-sim-build-time.js; the Wilderness building slots come with its own capitals, GDD §5).
ORIGIN_NOT_APPLIED = {
    "planet_building_capacity_add", "planet_orbital_bombardment_damage", "planet_storm_devastation_mult",
    "planet_non_artificial_max_districts_add", "planet_districts_hab_cost_mult", "planet_jobs_upkeep_mult",
    "planet_buildings_upkeep_mult", "habitat_district_jobs_mult",
}


def origin_effects(origin):
    """Planet effects of the origin's own modifier, in the format of js/civic-effects-data.js."""
    modifier = {k: v for k, v in (origin.get("modifier") or {}).items() if k not in ORIGIN_NOT_APPLIED}
    return bce.effects_of(modifier, {}, origin["id"])


def origin_sim_id(gid):
    """origin_tree_of_life → treeOfLife (the id the simulator, its saved planets and its rules use)."""
    return bcr.camel(gid[len("origin_"):] if gid.startswith("origin_") else gid)


def origin_keys(keys=None):
    """{game origin id: name key} of the origins the simulator offers."""
    if keys is None:
        keys = json.load(open(bcr.KEYS_FILE, encoding="utf-8"))["keys"]
    out = {}
    for key, target in keys.items():
        for t in target if isinstance(target, list) else [target]:
            if key.startswith("origin") and t.startswith("origins/"):
                out[t.split("/", 1)[1]] = key
    return out


def civics_forbidding(civics, mapper):
    """{game origin id: [simulator civic keys]} of the civics whose `possible` forbids that origin."""
    out = {}
    for c in civics:
        key = mapper.civic.get(c["id"])
        if not key or not c.get("possible"):
            continue
        for k, _, v in parse(c["possible"]).entries:
            if k != "origin" or not isinstance(v, Block):
                continue
            for kk, _, vv in v.entries:
                if kk in ("NOT", "NOR") and isinstance(vv, Block):
                    for origin in bcr.plain_values(vv) or []:
                        out.setdefault(origin, [])
                        if key not in out[origin]:
                            out[origin].append(key)
    return out


def build(data_dir):
    keys = json.load(open(bcr.KEYS_FILE, encoding="utf-8"))["keys"]
    mapper = bcr.Mapper(keys)
    raw = json.load(open(os.path.join(data_dir, "origins.json"), encoding="utf-8"))
    civics = json.load(open(os.path.join(data_dir, "civics.json"), encoding="utf-8"))["items"]
    forbidding = civics_forbidding(civics, mapper)
    names = origin_keys(keys)
    out = []
    for o in sorted(raw["items"], key=lambda o: o.get("game_order", 0)):
        if o["id"] not in names:
            continue
        groups, seen = [], set()
        for g in bcr.groups_of(o.get("potential"), mapper, None) + bcr.groups_of(o.get("possible"), mapper, None):
            if bcr.canon(g) not in seen:
                seen.add(bcr.canon(g))
                groups.append(g)
        excluded = {c for g in groups if g["exclude"] for c in g["civics"]}
        extra = sorted(c for c in forbidding.get(o["id"], []) if c not in excluded)
        if extra:
            groups.append({"exclude": True, "ethics": [], "authorities": [], "civics": extra})
        icon = o.get("icon") or {}
        out.append({
            "id": origin_sim_id(o["id"]), "gameId": o["id"], "i18nKey": names[o["id"]], "img": icon.get("asset"),
            "dlc": o.get("dlc") or [], "nomadic": bool(re.search(r"(?m)^is_nomadic = yes", o.get("possible") or "")), "groups": groups,
            "effects": origin_effects(o),
        })
    return raw.get("rulesetId"), out


HEADER = '''/**
 * Origins of the simulator (T5604).
 *
 * GENERATED by tools/extract/build_origin_data.py from the game origins ({ruleset},
 * data/generated/{ruleset}/origins.json and civics.json); do not edit by hand. Only the origins with an official name
 * key (data/localisation/game-name-keys.json). `groups`: requirements in the format of js/civic-rules.js (every group
 * is required; one option of a group is enough; "exclude: true" = none of them). Species, graphical culture, homeworld
 * class and DLC conditions are not modelled. `nomadic`: the origin needs a nomadic empire. `effects`: the planet
 * effects of its modifier, in the format of js/civic-effects-data.js.
 */
export const ORIGIN_DATA = [
'''


def render(ruleset, origins):
    q = lambda xs: "[" + ", ".join(json.dumps(x) for x in xs) + "]"
    item = lambda e: "{ " + ", ".join(f"{k}: {json.dumps(v)}" for k, v in e.items()) + " }"
    lines = []
    for o in origins:
        groups = ", ".join(bcr.js_group(g) for g in o["groups"])
        effects = ", ".join(item(e) for e in o["effects"])
        lines.append(f'  {{ id: {json.dumps(o["id"])}, gameId: {json.dumps(o["gameId"])}, i18nKey: {json.dumps(o["i18nKey"])}, '
                     f'img: {json.dumps(o["img"])}, dlc: {q(o["dlc"])}, nomadic: {"true" if o["nomadic"] else "false"}, groups: [{groups}], '
                     f'effects: [{effects}] }},\n')
    return HEADER.format(ruleset=ruleset) + "".join(lines) + "];\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="data/generated/<rulesetId>/ folder (default: the newest)")
    ap.add_argument("--out", default=OUT, help="output file (default: js/origin-data.js)")
    ap.add_argument("--check", action="store_true", help="exit 1 if the file is not up to date; write nothing")
    args = ap.parse_args()
    ruleset, origins = build(args.data or bcr.newest_data_dir())
    text = render(ruleset, origins)
    if args.check:
        current = open(args.out, encoding="utf-8").read() if os.path.exists(args.out) else ""
        print("up to date" if current == text else f"{args.out} is not up to date")
        sys.exit(0 if current == text else 1)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"{len(origins)} origins; wrote {args.out}")


if __name__ == "__main__":
    main()
