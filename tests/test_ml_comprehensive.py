"""Comprehensive property and edge-case tests for all ml/ modules."""

from datetime import date
from types import SimpleNamespace

from ml.collaborative import CollaborativeFilter
from ml.cold_start import ColdStartQuizAnswers, recommend_cold_start
from ml.content_based import ContentBasedRecommender
from ml.evaluator import catalog_coverage, intra_list_diversity, ndcg_at_k, precision_at_k, recall_at_k
from ml.explainability import build_natural_explanation, summarize_signal_attribution
from ml.hybrid import HybridRecommender
from ml.matrix_factorization import MatrixFactorizationModel
from ml.tfidf import TfidfSimilarityIndex
from ml.tokenizer import movie_to_tokens, tokenize
from ml.trending import bayesian_average, compute_trending_score


def test_ml_edge_cases_empty_inputs():
    assert tokenize("") == []
    assert tokenize(None) == []

    idx = TfidfSimilarityIndex().fit([])
    assert idx.most_similar(1) == []
    assert idx.cosine_similarity(1, 2) == 0.0

    cf = CollaborativeFilter().fit([])
    assert cf.predict_item_based(1, [10]) == {}
    assert cf.predict_user_based(1, [10]) == {}

    mf = MatrixFactorizationModel().fit([])
    assert mf.predict(1, 10) == 3.0

    assert HybridRecommender().recommend(1, [], [], [], [], [], [], []) == []
    assert recommend_cold_start([], ColdStartQuizAnswers()) == []


def test_evaluator_edge_cases():
    assert precision_at_k([], {1}, k=5) == 0.0
    assert recall_at_k([1, 2], set(), k=5) == 0.0
    assert ndcg_at_k([], {1}, k=5) == 0.0
    assert catalog_coverage([], 0) == 0.0
    assert intra_list_diversity([]) == 0.0


def test_trending_and_explainability_edge_cases():
    assert bayesian_average(0.0, 0, prior_mean=3.5, prior_weight=5.0) == 3.5
    assert compute_trending_score(0.0, 0.0) >= 0.0
    empty_attr = summarize_signal_attribution({})
    assert empty_attr["dominant_signal"] == "popularity"
    movie = SimpleNamespace(id=1, title="Test", rating=8.0, release_date=date(2020, 1, 1), genre=["Drama"])
    assert "8.0/10" in build_natural_explanation(movie, {}, [])
    assert isinstance(movie_to_tokens(movie), list)
