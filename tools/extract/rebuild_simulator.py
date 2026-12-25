"""Builds again, in order, every generated file that depends on the extracted data and the simulator data (section 51):

python tools/extract/rebuild_simulator.py

Jobs, buildings and tradition trees of the simulator, official names, tech tree data and its simulator links, build times, difference report
and final data. Run it after extract_all.py or after a change in the generators.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY, TOOLS = [sys.executable], "tools/extract/"
STEPS = [
    PY + [TOOLS + "build_sim_jobs.py"],
    PY + [TOOLS + "build_sim_buildings.py"],
    PY + [TOOLS + "build_tradition_data.py"],
    PY + [TOOLS + "build_game_names.py", "--game-folder"],
    # T5615: game keys of the current version's save reader (an older version's file is never rewritten).
    PY + [TOOLS + "build_save_keys.py"],
    PY + [TOOLS + "build_tech_data.py", "--data", "data/generated/stellaris-pc-4.5.4", "--out", "js/tech-data/stellaris-pc-4.5.4.js"],
    PY + [TOOLS + "build_tech_data.py", "--data", "data/generated/stellaris-pc-4.6.0", "--out", "js/tech-data/stellaris-pc-4.6.0.js"],
    PY + [TOOLS + "build_tech_data.py", "--data", "data/generated/stellaris-pc-4.6.2", "--out", "js/tech-data/stellaris-pc-4.6.2.js"],
    ["node", "tools/build-tech-links.mjs"],
    PY + [TOOLS + "build_build_times.py"],
    PY + [TOOLS + "report_differences.py"],
    ["node", TOOLS + "deliver_final_data.mjs"],
]

if __name__ == "__main__":
    for step in STEPS:
        run = subprocess.run(step, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        print(" ".join(step[1:]), "->", (run.stdout.strip().splitlines() or ["ok"])[-1])
        if run.returncode:
            sys.exit(run.stderr)
