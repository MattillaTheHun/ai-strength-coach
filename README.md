# 🏋️ AI Strength Coach

**An AI agent that acts as my personal trainer. It writes my program into my workout app, reads what I actually lifted, and adjusts every weight for next week, so I walk into the gym with zero decisions to make.**

![How the AI coach works: a weekly loop of lift, read, decide, update](media/how_it_works.png)

## The problem

I know how to train. What I don't do reliably is the bookkeeping: deciding today's weights, noticing when a lift has stalled, and keeping a plan current when life gets busy. My results have always tracked how consistently I log, so I built a coach that does the bookkeeping for me.

## What it does, in plain English

1. **Plans.** The agent writes the training program (exercises, sets, rep targets, weights, rest times, form cues) straight into my workout app, and puts the sessions on my calendar.
2. **Watches.** I just lift and log on my watch. The agent pulls every logged set through the app's API.
3. **Adjusts.** Each week it applies one simple, proven rule to every exercise:
   - hit the top of the rep range on every set → add weight next time
   - fell short of the range → back off about 10%
   - anything in between → keep the weight and chase more reps
4. **Checks in.** It writes a short weekly note: what happened, what changes, and what needs my input.

```mermaid
flowchart LR
    A["Coaching brief<br/>(goals, schedule, rules)"] --> B["Claude agent<br/>(Claude Code)"]
    B -- "writes program" --> C["Hevy workout app<br/>(logged on Apple Watch)"]
    C -- "logged sets via API" --> D["Progression engine<br/>(Python)"]
    D -- "next week's weights" --> C
    B -- "schedules sessions" --> E["Google Calendar"]
    F["Smart scale → Apple Health"] -- "weight trend" --> C
    B -- "weekly check-in note" --> G["Notion"]
```

## What happened in the first five weeks

- **14 program sessions logged in 5 weeks**, each with the weights already filled in.
- **First automatic adjustment:** the engine read every logged set and pushed **10 weight increases and 2 back-offs** into the app, with a one-line reason for each.
- **It learned from my behavior.** Where I kept swapping an exercise for a different machine in the gym, the agent made my swap the official exercise.
- **It flagged gaps.** It spotted the session I was skipping most and proposed moving it to a day I'm more likely to train.
- **The honest lesson: automate the data, or it decays.** Weight tracking stayed perfect because it flows automatically (smart scale → Apple Health → workout app). Nutrition logging lapsed because that app has no API and needed a manual export. Same lesson as any operation: a process that depends on a manual hand-off step will eventually miss it.

*My personal goals, health details and body data stay private. This repo has the engine, an example program and made-up demo data.*

## Try it (no account needed)

```bash
python3 -m coach.run --demo
```

```
↑ Incline Bench Press (Dumbbell)             35.0 →   40.0 lb   (2026-01-12) all sets hit 10+ reps → add load
= Lat Pulldown (Cable)                      100.0 →  100.0 lb   (2026-01-12) reps [12, 11] inside 8–12 → hold load, chase reps
↓ Single Arm Lateral Raise (Cable)           20.0 →   15.0 lb   (2026-01-15) best set was 8 reps, below 10 → back off ~10%
↑ Pull Up (Assisted)                         80.0 →   75.0 lb   (2026-01-15) all sets hit 10+ reps → less assistance
...
6 increases, 1 back-off, 6 holds
```

Run the tests: `python3 -m pip install pytest && python3 -m pytest`.

## Use it with your own Hevy account

1. Get an API key (Hevy Pro: Settings → Developer) and put `HEVY_API_KEY=...` in a `.env` file (git-ignored).
2. Edit `coach/example_program.py` with your own program.
3. `python3 -m coach.run` shows the plan from your real workouts; `python3 -m coach.run --apply` updates your Hevy routines.
4. Copy `COACH_BRIEF.template.md` to `CLAUDE.md`, fill it in, and open the folder in [Claude Code](https://claude.com/claude-code). The brief becomes the agent's standing instructions.

## How it's built

| Piece | File |
|---|---|
| Progression rule (pure function, fully tested) | [coach/progression.py](coach/progression.py) |
| Hevy API client (key from env, never printed) | [coach/hevy.py](coach/hevy.py) |
| Weekly loop: read → decide → push | [coach/run.py](coach/run.py) |
| Example 4-day upper/lower program | [coach/example_program.py](coach/example_program.py) |
| The agent's instructions, as a template | [COACH_BRIEF.template.md](COACH_BRIEF.template.md) |

Design choice: **the agent decides, but the arithmetic is deterministic code.** The language model handles planning, judgment and communication; the progression rule is plain Python with unit tests, so every weight change is explainable and repeatable.

Built with Claude (Anthropic), Python standard library, and the [Hevy API](https://api.hevyapp.com/docs/). Not medical advice.

---

*Built by [Matt Janas](https://www.linkedin.com/in/mattjanas), a chemical engineer and Michigan Ross MBA candidate. More projects: [github.com/MattillaTheHun](https://github.com/MattillaTheHun).*
