"""Deterministic A/B experiment bucketing and conversion lift analytics for recommenders."""

import hashlib
from collections import defaultdict

from models import RecommendationFeedback, RecommendationLog


EXPERIMENT_VARIANTS = ("hybrid", "content", "collaborative")


def assign_experiment_variant(user_id: int, experiment_name: str = "rec_algo_v2") -> str:
    """Deterministically assign a user to an experiment arm via SHA-256 hashing."""
    digest = hashlib.sha256(f"{experiment_name}:{user_id}".encode("utf-8")).hexdigest()
    bucket = int(digest[:8], 16) % len(EXPERIMENT_VARIANTS)
    return EXPERIMENT_VARIANTS[bucket]


def compute_ab_experiment_metrics() -> dict:
    """Aggregate impressions, positive engagements, dismissals, and CTR per algorithm arm."""
    impressions = defaultdict(int)
    positives = defaultdict(int)
    dismissals = defaultdict(int)

    for log in RecommendationLog.query.all():
        impressions[log.algorithm] += 1

    for fb in RecommendationFeedback.query.all():
        if fb.action in {"clicked", "saved", "liked", "watched"}:
            positives[fb.algorithm] += 1
        elif fb.action == "dismissed":
            dismissals[fb.algorithm] += 1

    arms = sorted(set(impressions.keys()) | set(positives.keys()) | set(dismissals.keys()))
    report = []
    for arm in arms:
        imp = impressions[arm]
        pos = positives[arm]
        dis = dismissals[arm]
        ctr = round((pos / imp) * 100, 2) if imp else 0.0
        dismiss_rate = round((dis / imp) * 100, 2) if imp else 0.0
        report.append(
            {
                "algorithm": arm,
                "impressions": imp,
                "positive_engagements": pos,
                "dismissals": dis,
                "ctr_percent": ctr,
                "dismiss_rate_percent": dismiss_rate,
            }
        )
    return {"arms": report}
