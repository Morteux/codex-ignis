"""Civic requirements of the simulator (js/civic-rules.js CIVIC_REQUIREMENTS) from the `potential`
and `possible` conditions of the extracted civics (T2535):
python tools/extract/build_civic_rules.py [--data DIR] [--out FILE] [--check]

Each simulator civic key (data/localisation/game-name-keys.json, `civic…` keys) gets the groups of
its game civic: `ethics` / `authority` / `civics` blocks become groups of the simulator format
(`value = X` and `OR = { … }` → one option needed; `NOT` / `NOR` → none allowed), and a top-level
`OR` of such blocks (`authority = { value = auth_corporate } civics = { value = … }`) becomes one
mixed group. Values the simulator has no id for (civics it does not list, other authorities) are
dropped: they cannot be chosen there. The Absolute ethics are kept (T2537: the simulator offers them). Everything else (origins, species, traits,
planet classes, nomads, DLC, nested conditions) is not modelled and left out. A key that groups
several game civics (Anglers / Marine Machines) keeps only the groups every one of them has.
--check prints the keys whose groups change and writes nothing."""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdx.parser import Block, parse  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEYS_FILE = os.path.join(ROOT, "data", "localisation", "game-name-keys.json")
OUT = os.path.join(ROOT, "js", "civic-rules.js")

ETHICS = ("xenophile", "fanaticXenophile", "xenophobe", "fanaticXenophobe", "pacifist", "fanaticPacifist",
          "militarist", "fanaticMilitarist", "materialist", "fanaticMaterialist", "spiritualist", "fanaticSpiritualist",
          "egalitarian", "fanaticEgalitarian", "authoritarian", "fanaticAuthoritarian", "gestaltConsciousness",
          # T2537: the Absolute ethics of 4.6.0
          "absoluteXenophile", "absoluteXenophobe", "absolutePacifist", "absoluteMilitarist", "absoluteMaterialist",
          "absoluteSpiritualist", "absoluteEgalitarian", "absoluteAuthoritarian")
AUTHORITIES = {"auth_democratic": "democratic", "auth_oligarchic": "oligarchic", "auth_dictatorial": "dictatorial",
               "auth_imperial": "imperial", "auth_corporate": "corporate", "auth_hive_mind": "hiveMind",
               "auth_machine_intelligence": "machineIntelligence",
               # the Hive Mind of a Wilderness empire: the simulator picks Hive Mind and shows this variant (P10.6)
               "auth_mutualistic_intelligence": "hiveMind"}
FIELD = {"ethics": "ethics", "authority": "authorities", "civics": "civics"}


def camel(text):
    return re.sub(r"_([a-z])", lambda m: m.group(1).upper(), text)


def ethic_id(value):
    """ethic_fanatic_xenophile → fanaticXenophile, ethic_absolute_… → absolute… (None for unknown ones)."""
    v = camel(value[len("ethic_"):]) if value.startswith("ethic_") else None
    return v if v in ETHICS else None


def newest_data_dir():
    base = os.path.join(ROOT, "data", "generated")
    dirs = sorted(d for d in os.listdir(base) if d.startswith("stellaris-pc-"))
    return os.path.join(base, dirs[-1])


class Mapper:
    def __init__(self, keys):
        self.civic = {}
        for key, ids in keys.items():
            if key.startswith("civic"):
                for item in ids if isinstance(ids, list) else [ids]:
                    self.civic[item.split("/", 1)[1]] = key

    def value(self, field, value):
        if field == "ethics":
            return ethic_id(value)
        if field == "authorities":
            return AUTHORITIES.get(value)
        return self.civic.get(value)


def group(exclude, field_values, mapper, own_key):
    """A simulator group from {field: [game values]}, or None if no value is known to the simulator."""
    g = {"exclude": exclude, "ethics": [], "authorities": [], "civics": []}
    for field, values in field_values.items():
        for v in values:
            mapped = mapper.value(field, v)
            if mapped and mapped != own_key and mapped not in g[field]:
                g[field].append(mapped)
    return g if g["ethics"] or g["authorities"] or g["civics"] else None


def plain_values(block):
    """The `value = X` entries of a block, or None if it holds anything else (but `text`)."""
    out = []
    for k, _, v in block.entries:
        if k == "value" and not isinstance(v, Block):
            out.append(str(v))
        elif k != "text":
            return None
    return out


def groups_of(text, mapper, own_key):
    out = []
    if not text:
        return out
    for k, _, v in parse(text).entries:
        if not isinstance(v, Block):
            continue
        if k in FIELD:
            field = FIELD[k]
            for kk, _, vv in v.entries:
                if kk == "value" and not isinstance(vv, Block):
                    out.append(group(False, {field: [str(vv)]}, mapper, own_key))
                elif kk in ("OR", "NOT", "NOR") and isinstance(vv, Block):
                    values = plain_values(vv)
                    if values is not None:
                        out.append(group(kk != "OR", {field: values}, mapper, own_key))
        elif k == "OR":
            options = {}
            for kk, _, vv in v.entries:
                values = plain_values(vv) if kk in FIELD and isinstance(vv, Block) else None
                if values is None:
                    options = None
                    break
                options.setdefault(FIELD[kk], []).extend(values)
            if options:
                out.append(group(False, options, mapper, own_key))
    return [g for g in out if g]


def canon(g):
    return (g["exclude"], tuple(sorted(g["ethics"])), tuple(sorted(g["authorities"])), tuple(sorted(g["civics"])))


def build(data_dir):
    keys = json.load(open(KEYS_FILE, encoding="utf-8"))["keys"]
    raw = json.load(open(os.path.join(data_dir, "civics.json"), encoding="utf-8"))
    civics = {c["id"]: c for c in (raw["items"] if isinstance(raw, dict) else raw)}
    mapper = Mapper(keys)
    rules = {}
    for key in sorted(k for k in keys if k.startswith("civic")):
        ids = [i.split("/", 1)[1] for i in (keys[key] if isinstance(keys[key], list) else [keys[key]])]
        variants = []
        for gid in ids:
            c = civics.get(gid)
            if c is None:
                continue
            gs = groups_of(c.get("potential"), mapper, key) + groups_of(c.get("possible"), mapper, key)
            seen, unique = set(), []
            for g in gs:
                if canon(g) not in seen:
                    seen.add(canon(g))
                    unique.append(g)
            variants.append(unique)
        if not variants:
            continue
        common = [g for g in variants[0] if all(canon(g) in {canon(x) for x in other} for other in variants[1:])]
        if common:
            rules[key] = common
    return raw.get("rulesetId") if isinstance(raw, dict) else None, rules


def js_group(g):
    q = lambda xs: "[" + ", ".join(json.dumps(x) for x in xs) + "]"
    return f'{{ exclude: {"true" if g["exclude"] else "false"}, ethics: {q(g["ethics"])}, authorities: {q(g["authorities"])}, civics: {q(g["civics"])} }}'


def read_current(path):
    """(CIVIC_REQUIREMENTS, CIVIC_AUTHORITIES) of the current file, evaluated with node."""
    import subprocess
    code = ("import('./" + os.path.relpath(path, ROOT).replace("\\", "/") + "').then(m=>console.log(JSON.stringify("
            "[m.CIVIC_REQUIREMENTS,m.CIVIC_AUTHORITIES])))")
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    return json.loads(out.stdout)


ALL_AUTHORITIES = ("democratic", "oligarchic", "dictatorial", "imperial", "corporate", "hiveMind", "machineIntelligence")
NON_GESTALT = ALL_AUTHORITIES[:5]
GESTALT_AUTHORITIES = ("hiveMind", "machineIntelligence")


def type_group(g):
    """A group that only says which kind of empire may take the civic (authority, gestalt ethic,
    `corporate / Galactic Sovereign`): compared as the allowed authorities, not as a group."""
    others = [c for c in g.get("civics", []) if not c.startswith("civicGalacticSovereign")]
    if g["exclude"]:
        return not others and set(g.get("ethics", [])) <= {"gestaltConsciousness"} and (g.get("ethics") or g.get("authorities"))
    return not g.get("ethics") and not others and bool(g.get("authorities"))


def allowed_authorities(groups, fallback):
    """Authorities civicAvailable lets the civic have (the gestalt ethic exclusion removes the gestalt ones)."""
    explicit = [g for g in groups if not g["exclude"] and (g.get("authorities") or g.get("nonGestalt"))]
    allowed = set(ALL_AUTHORITIES)
    for g in explicit or [{"authorities": fallback}]:
        allowed &= set(g.get("authorities", [])) | (set(NON_GESTALT) if g.get("nonGestalt") else set())
    for g in groups:
        if g["exclude"]:
            allowed -= set(g.get("authorities", []))
            if "gestaltConsciousness" in g.get("ethics", []):
                allowed -= set(GESTALT_AUTHORITIES)
        elif g.get("ethics") == ["gestaltConsciousness"]:
            allowed &= set(GESTALT_AUTHORITIES)
    return [a for a in ALL_AUTHORITIES if a in allowed]


HEADER = '''/**
 * Civic requirements: ethics, authority and incompatible civics (T2535).
 *
 * GENERATED by tools/extract/build_civic_rules.py from the `potential` and `possible`
 * conditions of the game civics ({ruleset}, data/generated/{ruleset}/civics.json); do not
 * edit by hand. Every civic is a list of groups that are ALL required; inside a group ONE
 * option is enough (ethics / authorities / civics). "exclude: true" inverts the group: the
 * civic requires NONE of those options. Ethics match exactly (a fanatic or Absolute ethic
 * does not count as its base one: the game lists every tier that is allowed).
 *
 * Not modelled (left out, never invented): origins, species and traits, planet classes,
 * nomads, DLC and nested conditions; authorities and civics the simulator does not have
 * are dropped from their groups (they cannot be chosen here). The Absolute ethics are kept (T2537). A key that
 * groups several game civics keeps only the groups all of them have. A civic without an
 * entry has no known requirement.
 * Incompatibilities between civics are treated as symmetric: if A excludes B, B cannot be
 * chosen with A either (see civicAvailable).
 */
export const CIVIC_REQUIREMENTS = {{
'''


AUTHORITIES_HEADER = """/**
 * Authorities a civic needs when CIVIC_REQUIREMENTS names none (fallback of civicAvailable).
 * Only the civics without game conditions keep an entry (from the 4.5.2 wiki pages Civics,
 * Hive mind civics, Machine intelligence civics and Corporate civics): the generated groups
 * above already say which empires may take the others. Civics NOT listed here are "regular":
 * any non-gestalt authority.
 */
export const CIVIC_AUTHORITIES = {
"""


def fallback_authorities(rules, old_authorities):
    """CIVIC_AUTHORITIES entries still needed: the civics without generated groups."""
    return {k: v for k, v in old_authorities.items() if k not in rules}


def write(path, ruleset, rules, authorities):
    body = "".join(f"  {k}: [{', '.join(js_group(g) for g in rules[k])}],\n" for k in sorted(rules))
    auth = "".join(f"  {k}: [{', '.join(json.dumps(a) for a in v)}],\n" for k, v in sorted(authorities.items()))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER.format(ruleset=ruleset) + body + "};\n\n" + AUTHORITIES_HEADER + auth + "};\n")


def meaning(groups):
    """What a list of groups requires, independent of how it is split: the positive groups and the
    union of every excluded option."""
    needs = frozenset(canon(g)[1:] for g in groups if not g["exclude"])
    banned = frozenset(x for g in groups if g["exclude"] for x in g.get("ethics", []) + g.get("authorities", []) + g.get("civics", []))
    return needs, banned


def describe_meaning(groups):
    needs, banned = meaning(groups)
    parts = [" / ".join(e + a + c) for e, a, c in sorted(needs)]
    if banned:
        parts.append("not " + ", ".join(sorted(banned)))
    return "; ".join(parts) or "none"


def changes(old, old_authorities, new, new_authorities=None):
    """[(key, old authorities, new authorities, old groups, new groups)] of the civics that change:
    allowed authorities, or the other groups (ethics and civics)."""
    new_authorities = old_authorities if new_authorities is None else new_authorities
    out = []
    for key in sorted(set(old) | set(new)):
        og = [{"ethics": [], "authorities": [], "civics": [], **g} for g in old.get(key, [])]
        ng = new.get(key, [])
        oa = allowed_authorities(og, old_authorities.get(key, NON_GESTALT))
        na = allowed_authorities(ng, new_authorities.get(key, NON_GESTALT))
        rest_o = [g for g in og if not type_group(g)]
        rest_n = [g for g in ng if not type_group(g)]
        if oa != na or meaning(rest_o) != meaning(rest_n):
            out.append((key, oa, na, rest_o, rest_n))
    return out


def report(diff, ruleset, new_keys):
    lines = [f"# Civic requirements — simulator (4.5.2 wiki) vs {ruleset}", "",
             "Generated by `tools/extract/build_civic_rules.py` (T2535). Authorities: the ones `civicAvailable` lets the civic "
             "have; groups: the ethics and civics groups (`not` = none of them allowed; civics the simulator does not "
             "list are left out; Absolute ethics kept since T2537).", "",
             f"{len(diff)} civics change ({len([d for d in diff if d[1] != d[2]])} in their authorities).", "",
             "| Civic | Authorities | Other requirements |", "|---|---|---|"]
    for key, oa, na, ro, rn in diff:
        auth = "same" if oa == na else f"{', '.join(oa) or 'none'} → {', '.join(na) or 'none'}"
        rest = "same" if meaning(ro) == meaning(rn) else f"{describe_meaning(ro)} → {describe_meaning(rn)}"
        lines.append(f"| `{key}`{' (new)' if key in new_keys else ''} | {auth} | {rest} |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="data/generated/<rulesetId>/ folder (default: the newest)")
    ap.add_argument("--out", default=OUT, help="output file (default: js/civic-rules.js)")
    ap.add_argument("--report", help="also write the changes as a markdown table to this file")
    ap.add_argument("--check", action="store_true", help="only list the keys whose groups change")
    args = ap.parse_args()
    ruleset, rules = build(args.data or newest_data_dir())
    old, old_authorities = read_current(args.out)
    new_authorities = fallback_authorities(rules, old_authorities)
    diff = changes(old, old_authorities, rules, new_authorities)
    impossible = [k for k in rules if not allowed_authorities(rules[k], new_authorities.get(k, NON_GESTALT))]
    if impossible:
        print("WARNING: no authority can take", ", ".join(impossible))
    for key, oa, na, ro, rn in diff:
        print(f"{key}: [{', '.join(oa)}] {describe_meaning(ro)}  ->  [{', '.join(na)}] {describe_meaning(rn)}")
    print(f"{len(rules)} civics with requirements, {len(diff)} changed")
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="") as f:
            f.write(report(diff, ruleset, [k for k in rules if k not in old]))
        print("report:", args.report)
    if not args.check:
        write(args.out, ruleset, rules, new_authorities)
        print("wrote", args.out)


if __name__ == "__main__":
    main()
