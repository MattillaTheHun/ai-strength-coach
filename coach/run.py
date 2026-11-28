"""Weekly coaching loop: read what was logged, decide next loads, push the updated program.

python -m coach.run --demo     # offline: uses examples/sample_log.json (made-up data)
python -m coach.run            # live dry run: reads your Hevy workouts, prints the plan
python -m coach.run --apply    # live: saves loads and updates your Hevy routines
"""
from __future__ import annotations

import json
import pathlib
import sys

from coach import example_program as program
from coach.progression import e1rm, next_load

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOADS = ROOT / "program" / "loads.json"  # git-ignored: your personal working loads
LB_TO_KG = 0.45359237


def load_state() -> dict[str, float]:
    return json.loads(LOADS.read_text()) if LOADS.exists() else {}


def demo_log() -> dict[str, tuple[str, list[tuple[float, int]]]]:
    raw = json.loads((ROOT / "examples" / "sample_log.json").read_text())
    raw.pop("_note", None)
    return {tid: (v["date"], [tuple(s) for s in v["sets"]]) for tid, v in raw.items()}


def plan(logged, loads):
    decisions, new_loads, strength = [], dict(loads), {}
    for _, (tid, name, _n, rep_range, start_lb, *_rest) in program.exercises():
        if tid not in logged:
            continue
        date, sets = logged[tid]
        d = next_load(name, sets, rep_range, program.INCREMENTS.get(tid, 5), tid in program.ASSISTED)
        decisions.append((date, d))
        new_loads[tid] = d.next_load
        if tid not in program.ASSISTED:
            strength[name] = max(e1rm(lb, r) for lb, r in sets)
    return decisions, new_loads, strength


def push_routines(loads: dict[str, float]) -> None:
    from coach import hevy

    folders = hevy.request("GET", "/v1/routine_folders?page=1&pageSize=10").get("routine_folders", [])
    folder = next((f for f in folders if f["title"] == program.FOLDER), None)
    if folder is None:
        folder = hevy.request("POST", "/v1/routine_folders", {"routine_folder": {"title": program.FOLDER}})["routine_folder"]
    existing = {r["title"]: r["id"] for r in hevy.paged("/v1/routines", "routines")}
    for r in program.ROUTINES:
        exercises = []
        for tid, name, n, (lo, hi), start_lb, rest, cue in r["exercises"]:
            kg = round(loads.get(tid, start_lb) * LB_TO_KG, 3)
            sets = [{"type": "normal", "weight_kg": kg, "reps": None, "rep_range": {"start": lo, "end": hi}} for _ in range(n)]
            exercises.append({"exercise_template_id": tid, "rest_seconds": rest, "notes": cue, "sets": sets})
        body = {"routine": {"title": r["title"], "folder_id": folder["id"], "notes": program.NOTE, "exercises": exercises}}
        if r["title"] in existing:
            del body["routine"]["folder_id"]
            hevy.request("PUT", f"/v1/routines/{existing[r['title']]}", body)
        else:
            hevy.request("POST", "/v1/routines", body)
        print("synced", r["title"])


def main(argv: list[str]) -> None:
    demo = "--demo" in argv
    if demo:
        logged = demo_log()
    else:
        from coach import hevy

        titles = {r["title"] for r in program.ROUTINES}
        ids = {r["id"] for r in hevy.paged("/v1/routines", "routines") if r["title"] in titles}
        logged = hevy.latest_sets(ids)

    decisions, new_loads, strength = plan(logged, load_state())
    for date, d in decisions:
        print(f"{d.arrow} {d.exercise:40s} {d.worked_at:6.1f} → {d.next_load:6.1f} lb   ({date}) {d.reason}")
    ups = sum(d.arrow == "↑" for _, d in decisions)
    downs = sum(d.arrow == "↓" for _, d in decisions)
    print(f"\n{ups} increases, {downs} back-off{'' if downs == 1 else 's'}, {len(decisions) - ups - downs} holds")
    print("Estimated 1-rep max (lb):", {k: v for k, v in strength.items()})

    if "--apply" in argv and not demo:
        LOADS.parent.mkdir(exist_ok=True)
        LOADS.write_text(json.dumps(new_loads, indent=1))
        push_routines(new_loads)


if __name__ == "__main__":
    main(sys.argv[1:])
