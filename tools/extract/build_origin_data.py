"""Origins of the planet simulator (js/origin-data.js ORIGIN_DATA) from the extracted origins (T5604):
python tools/extract/build_origin_data.py [--data DIR] [--out FILE] [--check]

Every origin with a name key in data/localisation/game-name-keys.json (`origin…` keys: the playable origins with an
official name) becomes an entry; T5609: so do the origins without one that are playable or act on a planet (machine
versions, Planetary Purgers, Separatists...), named "gn:origins/<id>" (official name of js/game-names/), except the
alternate versions of an offered origin (same name and icon: Under One Rule after its leader). Entry: simulator id
(`origin_tree_of_life` → `treeOfLife`), name key, icon, DLC, whether it needs a nomadic (`is_nomadic = yes` in
`possible`) or a settled empire (`is_nomadic = no`) and its requirement groups in the format of js/civic-rules.js. The groups
come from the `ethics` / `authority` / `civics` blocks of its `potential` and `possible` (same parser as
build_civic_rules.py), plus one excluding group with the civics whose own `possible` forbids the origin
(`origin = { NOT/NOR = { value = … } }`). Species, graphical culture, homeworld class and DLC conditions are not
modelled and left out. `effects`: the planet effects of its `modifier`, translated as the civic effects
(build_civic_effects.py MODIFIERS, plus ORIGIN_MODIFIERS); `planet`: its own district, housing and habitability
modifiers (ORIGIN_PLANET, T5609); the planet modifiers in ORIGIN_NOT_APPLIED are not modelled (Architect GDD §10.1). --check exits 1 if the file is not up to date and writes nothing."""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdx.parser import Block, parse  # noqa: E402
import build_civic_rules as bcr  # noqa: E402
import build_civic_effects as bce  # noqa: E402

ROOT = bcr.ROOT
OUT = os.path.join(ROOT, "js", "origin-data.js")


# Origin planet modifiers with no equivalent in the simulator yet (the build speed is applied by
# js/planet-sim-build-time.js; the Wilderness building slots come with its own capitals, GDD §5).
# T5609: the minor habitat districts (`habitat_districts_minor_add`, a tooltip modifier) are not modelled either.
ORIGIN_NOT_APPLIED = {
    "planet_building_capacity_add", "planet_orbital_bombardment_damage", "planet_storm_devastation_mult",
    "habitat_districts_minor_add",
}
# T5609: origin modifiers in the civic effect format that no civic has (Planetary Purgers).
ORIGIN_MODIFIERS = {
    "planet_jobs_upkeep_mult": [("jobUpkeep", {"job": "all"})],
    "planet_buildings_upkeep_mult": [("buildingUpkeep", {})],
}
# T5609: origin modifiers of the districts, housing and habitability → (field of `planet`, key or None).
#  - maxDistricts { natural | habitat }: more max districts on every planet that is not artificial (`is_artificial_planet`
#    in common/planet_classes: habitats, ring worlds...) / on habitats;
#  - miningDistrictHousing: housing of each mining district (district_mining, district_melting) and mining zone (×100);
#  - habitatDistrictJobsMult: jobs of the habitat districts; habitatDistrictCostMult: cost of the habitat districts;
#  - habitability { planet class }: habitability of that climate for the empire's species (shown, not computed).
ORIGIN_PLANET = {
    "planet_non_artificial_max_districts_add": ("maxDistricts", "natural"),
    "habitat_max_districts_add": ("maxDistricts", "habitat"),
    "mining_district_housing_add": ("miningDistrictHousing", None),
    "habitat_district_jobs_mult": ("habitatDistrictJobsMult", None),
    "planet_districts_hab_cost_mult": ("habitatDistrictCostMult", None),
    "pc_volcanic_habitability": ("habitability", "volcanic"),
}


def origin_effects(origin):
    """Planet effects of the origin's own modifier, in the format of js/civic-effects-data.js."""
    modifier = origin.get("modifier") or {}
    own = [{"type": t, **target, "value": v} for k, v in modifier.items() for t, target in ORIGIN_MODIFIERS.get(k, [])]
    rest = {k: v for k, v in modifier.items() if k not in ORIGIN_NOT_APPLIED and k not in ORIGIN_MODIFIERS and k not in ORIGIN_PLANET}
    return bce.effects_of(rest, {}, origin["id"]) + own


def origin_planet(origin):
    """T5609: district, housing and habitability modifiers of the origin (ORIGIN_PLANET)."""
    out = {}
    for k, v in (origin.get("modifier") or {}).items():
        if k in ORIGIN_PLANET:
            field, key = ORIGIN_PLANET[k]
            if key:
                out.setdefault(field, {})[key] = v
            else:
                out[field] = v
    return out


def origin_sim_id(gid):
    """origin_tree_of_life → treeOfLife (the id the simulator, its saved planets and its rules use)."""
    return bcr.camel(gid[len("origin_"):] if gid.startswith("origin_") else gid)


def named_origin_keys(keys=None):
    """{game origin id: name key} of the origins with a hand-written name key."""
    if keys is None:
        keys = json.load(open(bcr.KEYS_FILE, encoding="utf-8"))["keys"]
    out = {}
    for key, target in keys.items():
        for t in target if isinstance(target, list) else [target]:
            if key.startswith("origin") and t.startswith("origins/"):
                out[t.split("/", 1)[1]] = key
    return out


def not_playable(origin):
    return any((origin.get(k) or "").strip() == "always = no" for k in ("playable", "potential"))


def origin_keys(keys=None, items=None):
    """{game origin id: name key} of the origins the simulator offers: the named ones, then (T5609) the unnamed ones that
    are playable or act on a planet, as "gn:origins/<id>", without the alternate versions of a named one."""
    out = named_origin_keys(keys)
    if items is None:
        items = json.load(open(os.path.join(bcr.newest_data_dir(), "origins.json"), encoding="utf-8"))["items"]
    by_id = {o["id"]: o for o in items}
    named_icons = {(by_id[g].get("icon") or {}).get("asset") for g in out if g in by_id}
    for o in items:
        acts = bool(origin_effects(o) or origin_planet(o))
        # An alternate version has the icon of a named origin and either no requirements of its own (the machine versions
        # ask for a machine species) or the origin itself as one (Under One Rule: reached only by changing the origin).
        potential = o.get("potential") or ""
        alternate = (o.get("icon") or {}).get("asset") in named_icons and (
            not (potential or o.get("possible")) or re.search(r"(?m)^origin = ", potential))
        if o["id"] in out or (alternate and not acts) or (not_playable(o) and not acts):
            continue
        out[o["id"]] = f"gn:origins/{o['id']}"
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
    names = origin_keys(keys, raw["items"])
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
            "dlc": o.get("dlc") or [], "nomadic": bool(re.search(r"(?m)^is_nomadic = yes", o.get("possible") or "")),
            "settled": bool(re.search(r"(?m)^is_nomadic = no", o.get("possible") or "")), "groups": groups,
            "effects": origin_effects(o), "planet": origin_planet(o),
        })
    return raw.get("rulesetId"), out


HEADER = '''/**
 * Origins of the simulator (T5604).
 *
 * GENERATED by tools/extract/build_origin_data.py from the game origins ({ruleset},
 * data/generated/{ruleset}/origins.json and civics.json); do not edit by hand. The origins with an official name key
 * (data/localisation/game-name-keys.json) and, named "gn:origins/<id>", the other playable ones and those that act on a
 * planet (T5609). `groups`: requirements in the format of js/civic-rules.js (every group is required; one option of a
 * group is enough; "exclude: true" = none of them). Species, graphical culture, homeworld class and DLC conditions are
 * not modelled. `nomadic` / `settled`: the origin needs a nomadic / a settled empire. `effects`: the planet effects of
 * its modifier, in the format of js/civic-effects-data.js (plus jobUpkeep "all" and buildingUpkeep). `planet` (T5609):
 * maxDistricts {{ natural (planets that are not artificial) | habitat }}, miningDistrictHousing (×100 per mining district
 * or mining zone), habitatDistrictJobsMult, habitatDistrictCostMult and habitability {{ planet class }} (shown only).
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
                     f'img: {json.dumps(o["img"])}, dlc: {q(o["dlc"])}, nomadic: {"true" if o["nomadic"] else "false"}, '
                     f'settled: {"true" if o["settled"] else "false"}, groups: [{groups}], effects: [{effects}], planet: {json.dumps(o["planet"])} }},\n')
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
