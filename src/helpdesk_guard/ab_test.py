"""A/B Experimentation & Statistical Significance Calculator for PM Rollout Decisions."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass


@dataclass
class ABTestResult:
    """Statistical evaluation comparing Control vs. HelpDesk Guard Treatment."""

    control_rate_pct: float
    treatment_rate_pct: float
    absolute_lift_pct: float
    relative_lift_pct: float
    z_score: float
    p_value: float
    ci_95_low_pct: float
    ci_95_high_pct: float
    statistically_significant: bool
    decision: str

    def to_dict(self) -> dict:
        return asdict(self)


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def evaluate_ab_experiment(
    control_users: int,
    control_conversions: int,
    treatment_users: int,
    treatment_conversions: int,
    alpha: float = 0.05,
    guardrail_ok: bool = True,
) -> ABTestResult:
    """Run a two-sided two-proportion z-test and emit a PM Ship/Hold recommendation."""
    if control_users <= 0 or treatment_users <= 0:
        raise ValueError("Sample sizes must be positive integers.")
    if not (0 <= control_conversions <= control_users) or not (
        0 <= treatment_conversions <= treatment_users
    ):
        raise ValueError("Conversions cannot exceed group size.")

    p1 = control_conversions / control_users
    p2 = treatment_conversions / treatment_users
    diff = p2 - p1

    pooled = (control_conversions + treatment_conversions) / (control_users + treatment_users)
    se_pooled = math.sqrt(max(pooled * (1.0 - pooled) * (1.0 / control_users + 1.0 / treatment_users), 1e-12))
    z_score = diff / se_pooled
    p_value = 2.0 * (1.0 - _norm_cdf(abs(z_score)))

    se_unpooled = math.sqrt(
        max((p1 * (1.0 - p1)) / control_users + (p2 * (1.0 - p2)) / treatment_users, 1e-12)
    )
    margin = 1.96 * se_unpooled
    significant = p_value < alpha

    if not guardrail_ok:
        decision = "HOLD — Guardrail Metric Violated"
    elif significant and diff > 0:
        decision = "SHIP — Statistically Significant Improvement"
    elif significant and diff < 0:
        decision = "ROLLBACK — Significant Negative Impact"
    else:
        decision = "ITERATE — Not Statistically Significant Yet"

    rel_lift = ((p2 - p1) / p1 * 100.0) if p1 > 0 else 0.0
    return ABTestResult(
        control_rate_pct=round(p1 * 100.0, 2),
        treatment_rate_pct=round(p2 * 100.0, 2),
        absolute_lift_pct=round(diff * 100.0, 2),
        relative_lift_pct=round(rel_lift, 2),
        z_score=round(z_score, 3),
        p_value=round(p_value, 4),
        ci_95_low_pct=round((diff - margin) * 100.0, 2),
        ci_95_high_pct=round((diff + margin) * 100.0, 2),
        statistically_significant=significant,
        decision=decision,
    )
