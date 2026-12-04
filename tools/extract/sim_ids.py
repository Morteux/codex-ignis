"""Game ids ↔ planet simulator ids, shared by build_sim_jobs.py and build_sim_buildings.py (T5101).

A job or building the simulator already had keeps its id (saved planets use it); every other one uses its game id.
The other sets (civics, zones, designations...) are read from the simulator data with the T2522 matching.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report_differences as rd  # noqa: E402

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
# Buildings the matching cannot pair (other name in the game).
BUILDING_IDS = {"building_colony_shelter": "colony_shelter", "building_hab_capital": "habitat_administration"}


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
        for name in ("buildings", "designations", "authorities", "ethics", "planet_classes", "planet_modifiers"):
            own = [s for s in sims[name] if not getattr(s, "generated", False)]
            pairs, _ = rd.match(name, own, rd.game_items(name, sets[name], sets))
            for s, g, how in pairs:
                if g:
                    self.game["static_modifiers" if g.get("static") else name].setdefault(g["id"], s.id)
        for gid, sid in BUILDING_IDS.items():
            self.game["buildings"][gid] = sid
        with open(os.path.join(ROOT, "data", "localisation", "game-name-keys.json"), encoding="utf-8") as f:
            keys = json.load(f)["keys"]
        for key, target in keys.items():
            for t in target if isinstance(target, list) else [target]:
                if key.startswith("civic") and t.startswith("civics/"):
                    self.game["civics"][t.split("/", 1)[1]] = key
        by_icon = {}
        for z in sets["zones"]["items"]:
            if asset(z):
                by_icon.setdefault(asset(z).lower(), []).append(z["id"])
        pd = self.sim["modules"]["planet-data.js"]
        for group in (pd["DISTRICTS"], pd["WILDERNESS_DISTRICTS"]):
            for d in group.values():
                for o in d.get("specializationOptions") or []:
                    for gid in by_icon.get((o.get("img") or "").lower(), []):
                        self.game["zones"].setdefault(gid, o["id"])

    @staticmethod
    def job(gid):
        return JOB_IDS.get(gid, gid)

    def building(self, gid):
        return self.game["buildings"].get(gid, gid)
