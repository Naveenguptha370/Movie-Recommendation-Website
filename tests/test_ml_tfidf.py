"""Tests for pure-Python TF-IDF similarity index."""

from types import SimpleNamespace

from ml.tfidf import TfidfSimilarityIndex


def _movie(mid, title, genres, director, overview, keywords=None):
    return SimpleNamespace(
        id=mid,
        title=title,
        genre=genres,
        director=director,
        cast_members=[],
        keywords=keywords or [],
        tagline="",
        overview=overview,
    )


def test_tfidf_groups_similar_scifi_movies_above_unrelated_comedy():
    m1 = _movie(1, "Arrival", ["Science Fiction", "Drama"], "Denis Villeneuve", "Linguist communicates with alien spacecraft.", ["aliens", "linguistics"])
    m2 = _movie(2, "Contact", ["Science Fiction", "Drama"], "Robert Zemeckis", "Scientist receives alien radio signal from space.", ["aliens", "space"])
    m3 = _movie(3, "Superbad", ["Comedy"], "Greg Mottola", "High school friends plan a wild weekend party.", ["high school", "party"])

    index = TfidfSimilarityIndex().fit([m1, m2, m3])
    sim_1_2 = index.cosine_similarity(1, 2)
    sim_1_3 = index.cosine_similarity(1, 3)
    assert sim_1_2 > sim_1_3
    assert index.most_similar(1, top_k=2)[0][0] == 2
