"""Tests for recommendation signal attribution and natural explanation builder."""

from types import SimpleNamespace

from ml.explainability import build_natural_explanation, summarize_signal_attribution


def test_explainability_attribution_and_text():
    signals = {"content": 0.8, "item_cf": 0.4, "popularity": 0.2}
    summary = summarize_signal_attribution(signals)
    assert summary["dominant_signal"] == "content"
    assert sum(item["percent"] for item in summary["breakdown"]) > 99.0

    movie = SimpleNamespace(rating=8.4)
    text = build_natural_explanation(movie, signals, ["Matches Science Fiction"])
    assert "Matches Science Fiction" in text
