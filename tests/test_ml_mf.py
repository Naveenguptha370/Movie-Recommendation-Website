"""Tests for SGD Matrix Factorization latent factor model."""

from ml.matrix_factorization import MatrixFactorizationModel


def test_matrix_factorization_learns_user_item_preferences():
    triples = [
        (1, 100, 5.0), (1, 101, 5.0), (1, 102, 1.0),
        (2, 100, 5.0), (2, 101, 4.5), (2, 102, 1.0), (2, 103, 5.0),
        (3, 100, 1.0), (3, 101, 1.5), (3, 102, 5.0), (3, 103, 1.0),
    ]
    model = MatrixFactorizationModel(n_factors=8, n_epochs=40, seed=7).fit(triples)
    pred_like = model.predict(1, 103)
    pred_dislike = model.predict(1, 102)
    assert pred_like > pred_dislike
    assert 1.0 <= pred_like <= 5.0
