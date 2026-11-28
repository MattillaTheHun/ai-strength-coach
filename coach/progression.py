"""Double-progression engine: turn last session's logged sets into next session's load.

Pure functions, no network, so it can be tested and demoed offline.

Rules (classic double progression):
- every set at the working load hit the TOP of the rep range -> add one increment
- the best set fell BELOW the bottom of the range             -> back off about 10%
- otherwise                                                    -> hold the load and chase reps

The weight actually logged is the new baseline, so an in-gym adjustment is picked up automatically.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    exercise: str
    worked_at: float  # load the lifter actually worked at last time (lb)
    next_load: float  # load to use next session (lb)
    reason: str
    assisted: bool = False

    @property
    def arrow(self) -> str:
        """↑ = harder next time, ↓ = easier, = hold. For assisted lifts less assistance is harder."""
        change = self.next_load - self.worked_at
        if self.assisted:
            change = -change
        return "↑" if change > 0 else ("↓" if change < 0 else "=")


def working_load(sets: list[tuple[float, int]], rep_lo: int, assisted: bool = False) -> float:
    """The heaviest load that still made the rep range, so one failed heavy attempt doesn't
    reset progress. For assisted movements (e.g. assisted pull-up) less assistance is harder,
    so the 'heaviest' set is the one with the LEAST assistance."""
    in_range = [lb for lb, reps in sets if reps >= rep_lo]
    pool = in_range or [lb for lb, _ in sets]
    return round(min(pool) if assisted else max(pool), 1)


def next_load(
    exercise: str,
    sets: list[tuple[float, int]],
    rep_range: tuple[int, int],
    increment: float = 5,
    assisted: bool = False,
    plate_step: float = 5,
) -> Decision:
    """Decide next session's load from last session's sets [(load_lb, reps), ...]."""
    if not sets:
        raise ValueError(f"{exercise}: no sets logged")
    lo, hi = rep_range
    done = working_load(sets, lo, assisted)
    reps = [r for lb, r in sets if round(lb, 1) == done]

    if all(r >= hi for r in reps):
        nxt = done - increment if assisted else done + increment
        why = f"all sets hit {hi}+ reps → {'less assistance' if assisted else 'add load'}"
    elif max(reps) < lo:
        backed = done * (1.1 if assisted else 0.9)
        rounder = math.ceil if assisted else math.floor
        nxt = max(plate_step, rounder(backed / plate_step) * plate_step)
        why = f"best set was {max(reps)} reps, below {lo} → back off ~10%"
    else:
        nxt = done
        why = f"reps {reps} inside {lo}–{hi} → hold load, chase reps"
    return Decision(exercise, done, max(0.0, float(nxt)), why, assisted)


def e1rm(load_lb: float, reps: int) -> float:
    """Epley estimated one-rep max, a simple way to track strength across rep counts."""
    return round(load_lb * (1 + reps / 30), 1)
