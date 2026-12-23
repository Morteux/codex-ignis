"""Game ids ↔ planet simulator ids, shared by build_sim_jobs.py and build_sim_buildings.py (T5101).

A job or building the simulator already had keeps its id (saved planets use it); every other one uses its game id.
The other sets (civics, zones, designations...) are read from the simulator data with the T2522 matching.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report_differences as rd  # noqa: E402
from build_origin_data import origin_keys, origin_sim_id  # noqa: E402

ROOT = rd.ROOT
newest_data_dir = rd.newest_data_dir
RESOURCES = {**rd.RESOURCE_ALIASES, "sr_dark_matter": "dark_matter", "sr_zro": "zro", "sr_living_metal": "living_metal"}

# Game job id → simulator id.
JOB_IDS = {
    "foundry": "metallurgist", "logistics_drone": "logistic_drone", "healthcare": "medical_worker", "polytechnic_mentor": "thermotechnic_mentor",
    "patrol_drone": "hunter_seeker_drone", "slave_orderly": "orderly", "shroud_trader": "empathic_marketer", "preacher": "prosperity_preacher",
    "melt_extractor": "thermoforger", "head_researcher": "science_director", "warden": "planetary_warden",
}
# Base job of a swap that two jobs have.
SWAP_BASE = {"educator": "enforcer", "educator_telepath": "telepath"}
# Swaps that are also a job of their own, created by buildings.
STANDALONE_SWAPS = {"bath_attendant"}
# Buildings the simulator already had: game id → [simulator id (saved planets use it), i18n key of its name]. Every other one
# uses its game id and its official name.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim_building_ids.json"), encoding="utf-8") as _f:
    BUILDING_IDS = json.load(_f)
# District specialization of the simulator → game zone (and its variants on other bodies: <zone>_arcology, _ring_world...).
ZONES = {
    "mixedIndustry": "zone_industrial", "heavyIndustry": "zone_foundry", "civilianIndustry": "zone_factory", "militaryDefenses": "zone_fortress",
    "commercialNexus": "zone_trade", "researchEnclave": "zone_research", "engineeringResearch": "zone_research_engineering",
    "physicsResearch": "zone_research_physics", "societyResearch": "zone_research_society", "administrativeHub": "zone_unity",
    "spiritualEnclave": "zone_unity_spiritualist", "urbanExpansion": "zone_urban", "archives": "zone_research_unity", "sanctuaryEnclave": "zone_unity_bio_trophy", "centralSpire": "zone_central_spire",
    "energyGeneration": "zone_energy", "volatileMotesHarvesting": "zone_volatile_motes", "solarFarmingBays": "zone_habitat_hydroponics",
    "mineralExtraction": "zone_minerals", "subterraneanUrbanization": "zone_subterranean_urban", "gravitonicMines": "zone_minerals_physics",
    "rareCrystalExtraction": "zone_rare_crystals", "betharianProcessing": "zone_betharian", "agriculturalFocus": "zone_food", "aquaculture": "zone_anglers",
    "agrarianVillages": "zone_agrarian_urban", "coastalHamlets": "zone_agrarian_anglers", "exoticGasCapture": "zone_exotic_gases",
    "heartgrove": "zone_urban_wilderness", "moltgut": "zone_foundry_wilderness", "thinkstem": "zone_research_wilderness",
    "singingCliffs": "zone_unity_wilderness", "harmonicCore": "zone_research_unity_wilderness", "threadway": "zone_trade_wilderness",
    "commandBulb": "zone_fortress_wilderness", "solarMycolungs": "zone_energy_wilderness", "orespine": "zone_minerals_wilderness",
    "bloomloom": "zone_food_wilderness",
}
ZONE_VARIANTS = ("", "_arcology", "_ring_world", "_nexus", "_hive")


def load(data_dir, name):
    with open(os.path.join(data_dir, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def asset(item):
    icon = item.get("icon")
    return icon.get("asset") if isinstance(icon, dict) else None


class Ids:
    def __init__(self, data_dir):
        self.sim = rd.load_simulator()
        sets = {n: load(data_dir, n) for n in ("buildings", "designations", "civics", "authorities", "ethics", "planet_classes", "planet_modifiers", "static_modifiers", "zones")}
        sims = rd.sim_items(self.sim)
        self.sims = sims
        self.game = {n: {} for n in sets}
        # T5604: the origins the simulator offers (js/origin-data.js), by their game id.
        self.game["origins"] = {gid: origin_sim_id(gid) for gid in origin_keys()}
        # Branch offices: js/branch-office-data.js (the other buildings are in BUILDING_IDS).
        for name in ("buildings", "designations", "authorities", "ethics", "planet_classes", "planet_modifiers"):
            own = [s for s in sims[name] if not getattr(s, "generated", False)]
            pairs, _ = rd.match(name, own, rd.game_items(name, sets[name], sets))
            for s, g, how in pairs:
                if g:
                    self.game["static_modifiers" if g.get("static") else name].setdefault(g["id"], s.id)
        # T5611: deposits the user places on the planet (js/planetary-features-data.js, BLOCKERS with a `game` id).
        with open(os.path.join(ROOT, "js", "planetary-features-data.js"), encoding="utf-8") as f:
            features = f.read()
        self.game["deposits"] = {gid: sid for sid, gid in re.findall(r'(?:tree\(|id: )"(\w+)", (?:game: )?"(d_\w+)"', features)}
        for gid, (sid, _) in BUILDING_IDS.items():
            self.game["buildings"][gid] = sid
        self.zones = {z["id"]: z for z in sets["zones"]["items"]}
        for option, zone in ZONES.items():
            for variant in ZONE_VARIANTS:
                if zone + variant in self.zones:
                    self.game["zones"][zone + variant] = option
        with open(os.path.join(ROOT, "data", "localisation", "game-name-keys.json"), encoding="utf-8") as f:
            keys = json.load(f)["keys"]
        for key, target in keys.items():
            for t in target if isinstance(target, list) else [target]:
                if key.startswith("civic") and t.startswith("civics/"):
                    self.game["civics"][t.split("/", 1)[1]] = key

    @staticmethod
    def job(gid):
        return JOB_IDS.get(gid, gid)

    def building(self, gid):
        return self.game["buildings"].get(gid, gid)
