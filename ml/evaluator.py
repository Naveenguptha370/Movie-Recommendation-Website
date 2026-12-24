"""Offline recommendation evaluation metrics (Precision@K, Recall@K, NDCG@K, Coverage, Diversity)."""

import math


def precision_at_k(recommended_ids: list[int], relevant_ids: set[int], k: int = 10) -> float:
    """Fraction of top-k recommended items that are relevant."""
    if k <= 0 or not recommended_ids:
        return 0.0
    top_k = recommended_ids[:k]
    hits = sum(1 for item_id in top_k if item_id in relevant_ids)
    return hits / len(top_k)


def recall_at_k(recommended_ids: list[int], relevant_ids: set[int], k: int = 10) -> float:
    """Fraction of all relevant items captured in the top-k recommendations."""
    if not relevant_ids or k <= 0:
        return 0.0
    top_k = recommended_ids[:k]
    hits = sum(1 for item_id in top_k if item_id in relevant_ids)
    return hits / len(relevant_ids)


def ndcg_at_k(recommended_ids: list[int], relevant_ids: set[int], k: int = 10) -> float:
    """Normalized Discounted Cumulative Gain at K for binary relevance."""
    if not relevant_ids or k <= 0 or not recommended_ids:
        return 0.0
    top_k = recommended_ids[:k]
    dcg = 0.0
    for idx, item_id in enumerate(top_k, start=1):
        if item_id in relevant_ids:
            dcg += 1.0 / math.log2(idx + 1)
    ideal_hits = min(len(relevant_ids), len(top_k))
    idcg = sum(1.0 / math.log2(idx + 1) for idx in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0


def catalog_coverage(all_recommended_lists: list[list[int]], total_catalog_size: int) -> float:
    """Fraction of the catalog surfaced across a batch of user recommendation lists."""
    if total_catalog_size <= 0:
        return 0.0
    unique_items = {item_id for recs in all_recommended_lists for item_id in recs}
    return min(1.0, len(unique_items) / total_catalog_size)


def intra_list_diversity(movies: list) -> float:
    """Average pairwise genre dissimilarity (1 - Jaccard) within a recommendation list."""
    if len(movies) < 2:
        return 0.0
    pairs = 0
    total_dissim = 0.0
    for i in range(len(movies)):
        ga = {str(g).lower() for g in (getattr(movies[i], "genre", None) or [])}
        for j in range(i + 1, len(movies)):
            gb = {str(g).lower() for g in (getattr(movies[j], "genre", None) or [])}
            if not ga or not gb:
                dissim = 1.0
            else:
                dissim = 1.0 - (len(ga & gb) / len(ga | gb))
            total_dissim += dissim
            pairs += 1
    return total_dissim / pairs if pairs else 0.0
