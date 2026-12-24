"""Tests for offline recommendation evaluation metrics."""

from types import SimpleNamespace

from ml.evaluator import (
    catalog_coverage,
    intra_list_diversity,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)


def test_ranking_and_diversity_metrics():
    recs = [10, 20, 30, 40, 50]
    relevant = {10, 30, 60}

    assert precision_at_k(recs, relevant, k=5) == 0.4
    assert round(recall_at_k(recs, relevant, k=5), 4) == round(2 / 3, 4)
    assert 0.0 < ndcg_at_k(recs, relevant, k=5) <= 1.0
    assert catalog_coverage([[1, 2], [2, 3, 4]], total_catalog_size=10) == 0.4

    diverse_movies = [
        SimpleNamespace(genre=["Action"]),
        SimpleNamespace(genre=["Comedy"]),
        SimpleNamespace(genre=["Documentary"]),
    ]
    assert intra_list_diversity(diverse_movies) == 1.0
