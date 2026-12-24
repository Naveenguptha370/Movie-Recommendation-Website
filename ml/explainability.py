"""Structured explainability and signal attribution for recommendations."""


SIGNAL_LABELS = {
    "content": "Content & Genre Match",
    "item_cf": "Similar to Films You Rated",
    "user_cf": "Viewers With Similar Taste",
    "latent": "Latent Taste Pattern",
    "popularity": "Community Popularity",
}


def summarize_signal_attribution(signals: dict[str, float]) -> dict:
    """Convert raw normalized signal scores into percentage contributions and dominant driver."""
    if not signals:
        return {"dominant_signal": "popularity", "dominant_label": SIGNAL_LABELS["popularity"], "breakdown": []}
    total = sum(max(0.0, float(v)) for v in signals.values())
    if total <= 0.0:
        return {"dominant_signal": "popularity", "dominant_label": SIGNAL_LABELS["popularity"], "breakdown": []}

    breakdown = []
    for key, val in signals.items():
        clean_val = max(0.0, float(val))
        pct = round((clean_val / total) * 100, 1)
        breakdown.append(
            {
                "signal": key,
                "label": SIGNAL_LABELS.get(key, key),
                "score": round(clean_val, 3),
                "percent": pct,
            }
        )
    breakdown.sort(key=lambda item: -item["percent"])
    dominant = breakdown[0]
    return {
        "dominant_signal": dominant["signal"],
        "dominant_label": dominant["label"],
        "breakdown": breakdown,
    }


def build_natural_explanation(movie, signals: dict[str, float], reasons: list[str]) -> str:
    """Compose a concise, human-friendly explanation string for a recommendation card."""
    attribution = summarize_signal_attribution(signals)
    parts = list(reasons or [])
    if attribution["breakdown"] and attribution["breakdown"][0]["percent"] >= 35.0:
        top_label = attribution["dominant_label"]
        if not any(top_label.lower() in p.lower() for p in parts):
            parts.append(f"Driven by {top_label}")
    if not parts:
        return f"Highly rated ({movie.rating}/10) across CineMatch"
    return " • ".join(parts[:2])
