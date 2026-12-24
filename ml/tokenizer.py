"""Text tokenization, stopword filtering, and movie feature extraction."""

import re


STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
        "can", "could", "did", "do", "does", "doing", "done", "for", "from",
        "had", "has", "have", "having", "he", "her", "here", "hers", "him",
        "his", "how", "i", "if", "in", "into", "is", "it", "its", "just",
        "made", "make", "me", "more", "most", "my", "no", "not", "of", "on",
        "one", "only", "or", "other", "our", "out", "over", "own", "same",
        "she", "should", "so", "some", "such", "than", "that", "the", "their",
        "them", "then", "there", "these", "they", "this", "those", "through",
        "to", "too", "under", "up", "very", "was", "we", "were", "what",
        "when", "where", "which", "while", "who", "whom", "why", "will",
        "with", "would", "you", "your",
    }
)

TOKEN_RE = re.compile(r"[a-z0-9]+")


def simple_stem(token: str) -> str:
    """Apply lightweight suffix stripping without external NLP dependencies."""
    if len(token) <= 4:
        return token
    for suffix in ("ingly", "edly", "iness", "ation", "ment", "ness", "able", "ible", "ing", "ies", "ied", "ers", "es", "ed", "ly", "s"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            if suffix == "ies":
                return token[:-3] + "y"
            if suffix == "ied":
                return token[:-3] + "y"
            return token[: -len(suffix)]
    return token


def tokenize(text: str, use_bigrams: bool = False) -> list[str]:
    """Tokenize, lowercase, remove stopwords, and stem a text string."""
    if not isinstance(text, str) or not text:
        return []
    raw_tokens = TOKEN_RE.findall(text.lower())
    unigrams = [
        simple_stem(tok)
        for tok in raw_tokens
        if tok not in STOPWORDS and len(tok) >= 2
    ]
    if not use_bigrams or len(unigrams) < 2:
        return unigrams
    bigrams = [f"{unigrams[i]}_{unigrams[i + 1]}" for i in range(len(unigrams) - 1)]
    return unigrams + bigrams


def movie_to_tokens(movie) -> list[str]:
    """Extract a weighted token bag from a Movie's genres, director, cast, keywords, and overview."""
    tokens: list[str] = []
    # Genres carry strong topical signal (3x weight)
    for genre in getattr(movie, "genre", None) or []:
        slug = str(genre).strip().lower().replace(" ", "_")
        if slug:
            tokens.extend([f"genre:{slug}"] * 3)

    # Director carries strong stylistic signal (2x weight)
    director = (getattr(movie, "director", None) or "").strip().lower()
    if director:
        tokens.extend([f"dir:{director.replace(' ', '_')}"] * 2)

    # Top cast members
    for actor in (getattr(movie, "cast_members", None) or [])[:5]:
        slug = str(actor).strip().lower().replace(" ", "_")
        if slug:
            tokens.append(f"cast:{slug}")

    # Explicit keywords (2x weight)
    for kw in getattr(movie, "keywords", None) or []:
        slug = str(kw).strip().lower().replace(" ", "_")
        if slug:
            tokens.extend([f"kw:{slug}"] * 2)

    # Overview and tagline text
    tokens.extend(tokenize(getattr(movie, "tagline", "") or ""))
    tokens.extend(tokenize(getattr(movie, "overview", "") or ""))
    return tokens
