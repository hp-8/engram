"""Forgetting policies.

Forgetting here means demotion, never deletion. Every record keeps existing in the
graph; salience only decides whether it is surfaced automatically.

Supersession (a newer fact contradicting an older one) is handled by Graphiti,
which sets invalid_at on the old edge. This module adds decay and reinforcement.
"""

import math
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Policy:
    half_life_days: float | None  # None means no time decay
    base: float = 1.0


POLICIES: dict[str, Policy] = {
    # Decisions only go away when explicitly superseded.
    "Decision": Policy(half_life_days=None, base=1.0),
    # Learnings about tools and versions go stale.
    "Learning": Policy(half_life_days=90, base=0.9),
    "Preference": Policy(half_life_days=365, base=0.8),
}
DEFAULT_POLICY = Policy(half_life_days=60, base=0.5)

SURFACE_THRESHOLD = 0.25


def salience(
    record_type: str,
    last_used: datetime,
    uses: int,
    invalid: bool,
    now: datetime | None = None,
) -> float:
    """Score in [0, 1+). Superseded records score 0 but are not deleted."""
    if invalid:
        return 0.0
    now = now or datetime.now(timezone.utc)
    policy = POLICIES.get(record_type, DEFAULT_POLICY)
    decay = 1.0
    if policy.half_life_days is not None:
        age_days = max((now - last_used).total_seconds() / 86400, 0.0)
        decay = 0.5 ** (age_days / policy.half_life_days)
    reinforcement = 1.0 + math.log1p(uses) * 0.25
    return policy.base * decay * reinforcement


def should_surface(score: float) -> bool:
    return score >= SURFACE_THRESHOLD
