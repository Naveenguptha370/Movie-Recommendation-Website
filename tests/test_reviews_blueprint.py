"""Tests for movie reviews, voting, and reporting API blueprint."""

from blueprints.reviews_api import reviews_bp
from tests.conftest import register


def test_reviews_blueprint_crud_vote_and_report(app):
    app.register_blueprint(reviews_bp)
    author_client = app.test_client()
    register(author_client, username="rev_bp_1", email="rev_bp_1@example.com")

    created = author_client.post(
        "/api/movies/1/reviews",
        json={
            "title": "A modern classic",
            "body": "Layered storytelling with unforgettable score and visuals.",
            "contains_spoilers": False,
        },
    )
    assert created.status_code == 201
    review_id = created.get_json()["review"]["id"]

    voter_client = app.test_client()
    register(voter_client, username="rev_bp_2", email="rev_bp_2@example.com")
    voted = voter_client.post(f"/api/reviews/{review_id}/vote", json={"is_helpful": True})
    assert voted.status_code == 200
    assert voted.get_json()["review"]["helpful_count"] == 1

    reported = voter_client.post(
        f"/api/reviews/{review_id}/report", json={"reason": "Spoiler warning missing"}
    )
    assert reported.status_code == 201

    listing = author_client.get("/api/movies/1/reviews")
    assert listing.status_code == 200
    assert len(listing.get_json()["items"]) == 1

    assert author_client.delete(f"/api/reviews/{review_id}").status_code == 200
