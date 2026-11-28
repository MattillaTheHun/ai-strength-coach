"""An example 4-day upper/lower hypertrophy program. Replace it with your own.

Each exercise: (hevy_template_id, name, sets, (rep_lo, rep_hi), start_lb, rest_s, cue)
start_lb for an assisted pull-up is the ASSISTANCE weight (less = harder).
Template IDs are Hevy's public exercise-library IDs.
"""
FOLDER = "Example Block — Upper/Lower"
NOTE = "Double progression: hit the top of the rep range on every set, then add the smallest jump next session. Stop 1–2 reps short of failure."

ROUTINES = [
    {
        "title": "A · Upper (Chest + Back + Arms)",
        "exercises": [
            ("07B38369", "Incline Bench Press (Dumbbell)", 2, (6, 10), 35, 150, "Low incline, shoulder blades pinned, 2s down."),
            ("6A6C31A5", "Lat Pulldown (Cable)", 2, (8, 12), 100, 120, "Drive elbows to hips, full stretch at the top."),
            ("914F3A96", "Chest Supported Incline Row (Dumbbell)", 2, (8, 12), 30, 120, "Row to the lower ribs, pause."),
            ("37FCC2BB", "Bicep Curl (Dumbbell)", 2, (8, 12), 25, 90, "Elbows pinned, 2s down."),
        ],
    },
    {
        "title": "B · Lower (Glutes + Quads)",
        "exercises": [
            ("D04AC939", "Squat (Barbell)", 2, (6, 10), 135, 180, "Brace, sit between the hips, drive up."),
            ("68CE0B9B", "Hip Thrust (Machine)", 2, (8, 12), 135, 150, "Chin tucked, full lockout, 1s squeeze."),
            ("B8127AD1", "Lying Leg Curl (Machine)", 2, (10, 15), 90, 90, "Hips down, 2s down."),
        ],
    },
    {
        "title": "C · Upper (Bench + Shoulders)",
        "exercises": [
            ("79D0BB3A", "Bench Press (Barbell)", 2, (5, 8), 115, 180, "Feet planted, bar to lower chest."),
            ("2C37EC5E", "Pull Up (Assisted)", 2, (6, 10), 80, 120, "Load = assistance. Full hang, chest to bar."),
            ("DE68C825", "Single Arm Lateral Raise (Cable)", 2, (10, 15), 10, 90, "Out to the wall, not up."),
        ],
    },
    {
        "title": "D · Lower (Hinge + Glutes)",
        "exercises": [
            ("2B4B7310", "Romanian Deadlift (Barbell)", 2, (6, 10), 115, 150, "Hips back until the hamstrings stop you."),
            ("F4B4C6EE", "Hip Abduction (Machine)", 2, (10, 15), 85, 90, "Lean forward slightly, pause at the end."),
            ("C7973E0E", "Leg Press (Machine)", 2, (8, 12), 180, 120, "Full depth without the low back rounding."),
        ],
    },
]

# Bigger jumps for heavy lower-body lifts; 5 lb for everything else.
INCREMENTS = {"D04AC939": 10, "2B4B7310": 10, "68CE0B9B": 10}
ASSISTED = {"2C37EC5E"}


def exercises():
    for r in ROUTINES:
        for ex in r["exercises"]:
            yield r["title"], ex
