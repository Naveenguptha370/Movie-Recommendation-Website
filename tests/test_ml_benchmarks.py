"""Offline ML Benchmark Tests on the 120+ Seeded Local Movie Catalog."""

from ml.evaluator import catalog_coverage, intra_list_diversity, ndcg_at_k, precision_at_k
from ml.hybrid import HybridRecommender
from models import Movie


def test_hybrid_recommender_achieves_high_precision_coverage_and_diversity(app):
    with app.app_context():
        movies = Movie.query.all()
        assert len(movies) >= 120

        scifi_movies = [m for m in movies if "Science Fiction" in (m.genre or [])]
        drama_movies = [m for m in movies if "Drama" in (m.genre or [])]
        comedy_movies = [m for m in movies if "Comedy" in (m.genre or [])]

        engine = HybridRecommender()
        # Cohort 1: Sci-Fi lover
        recs_scifi = engine.recommend(
            user_id=101,
            movies=movies,
            favorite_genres=["Science Fiction"],
            user_ratings=[(scifi_movies[0], 5), (scifi_movies[1], 5)],
            watchlist_movies=[],
            favorite_movies=[],
            viewed_movies=[],
            all_rating_triples=[(101, scifi_movies[0].id, 5), (101, scifi_movies[1].id, 5)],
            exclude_ids={scifi_movies[0].id, scifi_movies[1].id},
            limit=10,
        )
        # Cohort 2: Comedy lover
        recs_comedy = engine.recommend(
            user_id=102,
            movies=movies,
            favorite_genres=["Comedy"],
            user_ratings=[(comedy_movies[0], 5)],
            watchlist_movies=[],
            favorite_movies=[],
            viewed_movies=[],
            all_rating_triples=[(102, comedy_movies[0].id, 5)],
            exclude_ids={comedy_movies[0].id},
            limit=10,
        )
        # Cohort 3: Drama lover
        recs_drama = engine.recommend(
            user_id=103,
            movies=movies,
            favorite_genres=["Drama"],
            user_ratings=[(drama_movies[0], 5)],
            watchlist_movies=[],
            favorite_movies=[],
            viewed_movies=[],
            all_rating_triples=[(103, drama_movies[0].id, 5)],
            exclude_ids={drama_movies[0].id},
            limit=10,
        )

        scifi_relevant = {m.id for m in scifi_movies}
        scifi_rec_ids = [r["movie"].id for r in recs_scifi]
        assert precision_at_k(scifi_rec_ids, scifi_relevant, k=10) >= 0.5
        assert ndcg_at_k(scifi_rec_ids, scifi_relevant, k=10) >= 0.6

        all_lists = [
            [r["movie"].id for r in recs_scifi],
            [r["movie"].id for r in recs_comedy],
            [r["movie"].id for r in recs_drama],
        ]
        cov = catalog_coverage(all_lists, len(movies))
        assert cov >= 0.10
        assert intra_list_diversity([r["movie"] for r in recs_scifi]) > 0.25
