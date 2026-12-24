"""Tests for ML text tokenizer and movie feature extraction."""

from types import SimpleNamespace

from ml.tokenizer import movie_to_tokens, simple_stem, tokenize


def test_tokenize_removes_stopwords_and_stems():
    tokens = tokenize("The explorers are discovering mysterious worlds quickly")
    assert "the" not in tokens
    assert "are" not in tokens
    assert "explor" in tokens
    assert "world" in tokens
    assert simple_stem("stories") == "story"


def test_tokenize_with_bigrams():
    tokens = tokenize("space travel adventure", use_bigrams=True)
    assert "space_travel" in tokens
    assert "travel_adventure" in tokens


def test_movie_to_tokens_weights_genres_director_and_keywords():
    movie = SimpleNamespace(
        genre=["Science Fiction", "Drama"],
        director="Denis Villeneuve",
        cast_members=["Amy Adams", "Jeremy Renner"],
        keywords=["linguistics", "first contact"],
        tagline="Why are they here?",
        overview="A linguist communicates with alien spacecraft.",
    )
    tokens = movie_to_tokens(movie)
    assert tokens.count("genre:science_fiction") == 3
    assert tokens.count("dir:denis_villeneuve") == 2
    assert "cast:amy_adams" in tokens
    assert tokens.count("kw:linguistics") == 2
