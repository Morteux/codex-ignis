"""Small saved games for the save import tests (T5615), cut from a real 4.6.2 save:

python tests/fixtures/save-import/build_fixture.py "<path to the owner's 4.6.2 .sav>"

The source save is only read. Writes, next to this script:
  - empire-4.6.2.sav: `meta` as it is and a gamestate with only what the reader needs: the header lines, `player`, the
    founder species of `species_db` and the player's `country` entry. The save was made at the game start (2200.01.01),
    so the player has no traditions or edicts yet; to test them, the fixture ADDS to that country (test data, not game
    data): every Discovery tradition (a completed tree), the Expansion adoption only (a tree not completed), the edict
    research_subsidies (needs Discovery in Architect) and fleet_supremacy (not in Architect), and the ascension perk
    ap_technological_ascendancy (not modelled). Their format is the one of the owner's 4.4.6 saves.
  - empire-4.4.6.sav: the same with the game version changed to 4.4.6 (a version without a reader).
T5616: empire-4.6.2.sav also keeps the player's colonies as they are: their `colony` and `planets` entries and the
`districts`, `zone_slots`, `zones`, `buildings` and `pop_jobs` entries they name (same ids as in the save).
"""
import os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER_KEYS = ("version", "version_control_revision", "name", "date")


def close_of(text, open_at):
    depth, i = 0, open_at
    while i < len(text):
        c = text[i]
        if c == '"':
            i = text.index('"', i + 1)
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("unclosed block")


def top_level(text, key):
    m = re.search(rf"(?m)^{key}=\s*\{{", text)
    if not m:
        return None
    return text[m.start():close_of(text, m.end() - 1)]


def child(block, key):
    m = re.search(rf"(?m)^\t{key}=\s*\{{", block)
    return block[m.start():close_of(block, m.end() - 1)]


def entries(block, ids):
    """`<id> = { … }` entries of a top-level block, only the ids asked (in the block's order)."""
    out = []
    for m in re.finditer(r"(?m)^\t(\d+)=\s*\{", block):
        if m.group(1) in ids:
            out.append(block[m.start():close_of(block, m.end() - 1)])
    return out


def ids_in(block, key):
    m = re.search(rf"(?m)^\t\t{key}=\s*\{{([^{{}}]*)\}}", block)
    return m.group(1).split() if m else []


def wrap(key, items, inner=None):
    body = "\n".join(items)
    if inner:
        body = f"\t{inner}=\n\t{{\n" + "\n".join("\t" + line for line in body.split("\n")) + "\n\t}"
    return f"{key}=\n{{\n{body}\n}}\n"


def planet_sections(state, country):
    colony_ids = list(dict.fromkeys(ids_in(country, "owned_planets") + ids_in(country, "controlled_colonies")))
    colonies = entries(top_level(state, "colony"), set(colony_ids))
    planet_ids = {re.search(r"reference=(\d+)", re.search(r"carrier=\s*\{[^}]*\}", c).group(0)).group(1) for c in colonies}
    planets_block = top_level(state, "planets")
    inner = planets_block[planets_block.index("{") + 1:planets_block.rindex("}")]
    planet_block = re.search(r"(?m)^\tplanet=\s*\{", inner)
    planet_text = inner[planet_block.start():close_of(inner, planet_block.end() - 1)]
    planets = entries("\n".join(line[1:] for line in planet_text.split("\n")), planet_ids)
    district_ids = {i for c in colonies for i in ids_in(c, "districts")}
    districts = entries(top_level(state, "districts"), district_ids)
    slot_ids = {i for d in districts for i in ids_in(d, "zone_slots")}
    slots = entries(top_level(state, "zone_slots"), slot_ids)
    zone_ids = {m for s in slots for m in re.findall(r"zone=(\d+)", s)}
    zones = entries(top_level(state, "zones"), zone_ids)
    building_ids = {i for z in zones for i in ids_in(z, "buildings")}
    jobs = entries(top_level(state, "pop_jobs"), {i for c in colonies for i in ids_in(c, "pop_jobs")})
    return (wrap("colony", colonies) + wrap("planets", planets, inner="planet") + wrap("districts", districts)
            + wrap("zone_slots", slots) + wrap("zones", zones) + wrap("buildings", entries(top_level(state, "buildings"), building_ids))
            + wrap("pop_jobs", jobs))


def player_country(text):
    return re.search(r"country=(\d+)", top_level(text, "player")).group(1)


ADDED = """
		traditions=
		{
			"tr_discovery_adopt"
			"tr_discovery_databank_uplinks"
			"tr_discovery_science_division"
			"tr_discovery_polytechnic_education"
			"tr_discovery_to_boldly_go"
			"tr_discovery_faith_in_science"
			"tr_discovery_finish"
			"tr_expansion_adopt"
		}
		ascension_perks=
		{
			"ap_technological_ascendancy"
		}
		edicts=
		{
			{
				edict="research_subsidies"
				perpetual=yes
			}
			{
				edict="fleet_supremacy"
				perpetual=yes
			}
		}
"""


def build(source):
    with zipfile.ZipFile(source) as z:
        meta = z.read("meta").decode("utf-8")
        state = z.read("gamestate").decode("utf-8")
    header = "".join(m.group(0) for key in HEADER_KEYS for m in [re.search(rf"(?m)^{key}=.*\n", state)] if m)
    country_id = player_country(state)
    country = child(top_level(state, "country"), country_id)
    founder = re.search(r"(?m)^\t\tfounder_species_ref=(\d+)", country).group(1)
    planets = planet_sections(state, country)
    country = country[:-1].rstrip() + ADDED + "\t}"
    species = child(top_level(state, "species_db"), founder)
    gamestate = (header + top_level(state, "player") + "\n" + f"species_db=\n{{\n{species}\n}}\n"
                 + f"country=\n{{\n{country}\n}}\n" + planets)
    for name, version in (("empire-4.6.2.sav", None), ("empire-4.4.6.sav", "Pegasus v4.4.6")):
        m, g = meta, gamestate
        if version:
            m = re.sub(r'(?m)^version=".*"', f'version="{version}"', m)
            g = re.sub(r'(?m)^version=".*"', f'version="{version}"', g)
        with zipfile.ZipFile(os.path.join(HERE, name), "w", zipfile.ZIP_DEFLATED) as out:
            out.writestr("meta", m)
            out.writestr("gamestate", g)
        print("wrote", name)


if __name__ == "__main__":
    build(sys.argv[1])
