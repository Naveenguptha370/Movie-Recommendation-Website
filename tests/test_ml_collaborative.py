"""Tests for Item-Item and User-User Collaborative Filtering."""

from ml.collaborative import CollaborativeFilter


def test_item_and_user_collaborative_filtering():
    # User 1 and User 2 have similar taste (like movies 10, 11; dislike 12)
    # User 2 also loved movie 13 (5 stars) and disliked movie 14 (1 star)
    triples = [
        (1, 10, 5), (1, 11, 4), (1, 12, 1),
        (2, 10, 5), (2, 11, 5), (2, 12, 1), (2, 13, 5), (2, 14, 1),
        (3, 10, 1), (3, 11, 2), (3, 12, 5), (3, 13, 1), (3, 14, 5),
    ]
    cf = CollaborativeFilter(shrinkage=1.0).fit(triples)

    item_preds = cf.predict_item_based(1, [13, 14])
    assert item_preds[13] > item_preds[14]

    user_preds = cf.predict_user_based(1, [13, 14])
    assert user_preds[13] > user_preds[14]
