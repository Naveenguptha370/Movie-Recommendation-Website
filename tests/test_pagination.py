"""Tests for pagination and sorting utilities."""

from services.pagination import paginate_sequence, parse_page_params


def test_parse_page_params_bounds_invalid_and_extreme_values():
    params = parse_page_params({"page": "-3", "per_page": "999"}, default_per_page=12, max_per_page=48)
    assert params.page == 1
    assert params.per_page == 48
    assert params.offset == 0

    bad = parse_page_params({"page": "abc", "per_page": "xyz"})
    assert bad.page == 1
    assert bad.per_page == 12


def test_paginate_sequence_returns_expected_slice_and_metadata():
    items = list(range(1, 26))
    page_two = paginate_sequence(items, page=2, per_page=10)
    assert page_two["items"] == list(range(11, 21))
    assert page_two["total"] == 25
    assert page_two["pages"] == 3
    assert page_two["has_prev"] is True
    assert page_two["has_next"] is True

    empty = paginate_sequence([], page=1, per_page=10)
    assert empty["items"] == []
    assert empty["pages"] == 0
    assert empty["has_next"] is False
    assert empty["has_prev"] is False
