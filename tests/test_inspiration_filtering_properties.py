"""Property-based tests for inspiration filtering functionality.

This module tests the correctness properties of tag-based inspiration filtering
to ensure that filtering logic works correctly across all valid inputs.

Feature: web-ui-enhancements
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from datetime import datetime
from typing import List, Set
import uuid

from src.models import Inspiration
from src.storage import JSONStorage
from src.exceptions import StorageError
import tempfile
import shutil
from pathlib import Path


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture
def temp_storage():
    """Create a temporary storage for testing."""
    temp_dir = tempfile.mkdtemp()
    storage = JSONStorage(temp_dir)
    yield storage
    # Cleanup
    shutil.rmtree(temp_dir)


# ============================================================================
# Hypothesis Strategies
# ============================================================================

def inspiration_strategy(
    min_tags: int = 0,
    max_tags: int = 10,
    tag_pool: List[str] = None
) -> st.SearchStrategy[Inspiration]:
    """Strategy for generating Inspiration objects.
    
    Args:
        min_tags: Minimum number of tags
        max_tags: Maximum number of tags
        tag_pool: Optional pool of tags to choose from
        
    Returns:
        Strategy that generates Inspiration objects
    """
    if tag_pool is None:
        tag_pool = ["AI", "healthcare", "technology", "education", "science", 
                    "business", "finance", "sports", "entertainment", "travel"]
    
    return st.builds(
        Inspiration,
        id=st.text(
            alphabet=st.characters(whitelist_categories=("Ll", "Nd")),
            min_size=8,
            max_size=12
        ).map(lambda s: f"insp_{s}"),
        content=st.text(min_size=10, max_size=500),
        tags=st.lists(
            st.sampled_from(tag_pool),
            min_size=min_tags,
            max_size=max_tags,
            unique=True
        ),
        created_at=st.datetimes(
            min_value=datetime(2020, 1, 1),
            max_value=datetime(2024, 12, 31)
        )
    )


# ============================================================================
# Property 2: Tag-based inspiration filtering
# Feature: web-ui-enhancements, Property 2
# Validates: Requirements 3.5
# ============================================================================

@settings(
    max_examples=20,
    deadline=5000,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspirations=st.lists(
        inspiration_strategy(min_tags=0, max_tags=5),
        min_size=1,
        max_size=10
    ),
    filter_tags=st.lists(
        st.sampled_from(["AI", "healthcare", "technology", "education", "science"]),
        min_size=1,
        max_size=3,
        unique=True
    )
)
def test_property_2_tag_based_inspiration_filtering(temp_storage, inspirations, filter_tags):
    """Property 2: Tag-based inspiration filtering.
    
    For any set of filter tags, all returned inspirations must contain at least one
    of the specified tags, and no inspirations with those tags should be excluded.
    
    This property verifies that:
    1. All returned inspirations have at least one tag from the filter set
    2. No inspirations with matching tags are excluded
    3. Inspirations without any matching tags are excluded
    4. Empty filter returns all inspirations
    
    Feature: web-ui-enhancements, Property 2
    Validates: Requirements 3.5
    """
    # Save all inspirations to storage
    for inspiration in inspirations:
        temp_storage.save_inspiration(inspiration)
    
    # Apply tag filter
    filtered_inspirations = temp_storage.list_inspirations(tags=filter_tags)
    
    # Property 1: All returned inspirations must have at least one matching tag
    for inspiration in filtered_inspirations:
        has_matching_tag = any(tag in filter_tags for tag in inspiration.tags)
        assert has_matching_tag, \
            f"Inspiration {inspiration.id} returned but has no matching tags. " \
            f"Inspiration tags: {inspiration.tags}, Filter tags: {filter_tags}"
    
    # Property 2: No inspirations with matching tags should be excluded
    for inspiration in inspirations:
        has_matching_tag = any(tag in filter_tags for tag in inspiration.tags)
        is_in_results = any(i.id == inspiration.id for i in filtered_inspirations)
        
        if has_matching_tag:
            assert is_in_results, \
                f"Inspiration {inspiration.id} has matching tags but was excluded. " \
                f"Inspiration tags: {inspiration.tags}, Filter tags: {filter_tags}"
    
    # Property 3: Inspirations without matching tags should be excluded
    for inspiration in inspirations:
        has_matching_tag = any(tag in filter_tags for tag in inspiration.tags)
        is_in_results = any(i.id == inspiration.id for i in filtered_inspirations)
        
        if not has_matching_tag:
            assert not is_in_results, \
                f"Inspiration {inspiration.id} has no matching tags but was included. " \
                f"Inspiration tags: {inspiration.tags}, Filter tags: {filter_tags}"


@settings(
    max_examples=20,
    deadline=5000,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspirations=st.lists(
        inspiration_strategy(min_tags=0, max_tags=5),
        min_size=1,
        max_size=10
    )
)
def test_property_2_empty_filter_returns_all(temp_storage, inspirations):
    """Property 2 (empty filter): Empty filter returns all inspirations.
    
    For any set of inspirations, when no filter tags are provided (None),
    all inspirations should be returned.
    
    Feature: web-ui-enhancements, Property 2
    Validates: Requirements 3.5
    """
    # Save all inspirations to storage
    for inspiration in inspirations:
        temp_storage.save_inspiration(inspiration)
    
    # Get all inspirations without filter
    all_inspirations = temp_storage.list_inspirations(tags=None)
    
    # Property: All saved inspirations should be returned
    assert len(all_inspirations) == len(inspirations), \
        f"Expected {len(inspirations)} inspirations, got {len(all_inspirations)}"
    
    # Property: Every saved inspiration should be in the results
    saved_ids = {insp.id for insp in inspirations}
    returned_ids = {insp.id for insp in all_inspirations}
    
    assert saved_ids == returned_ids, \
        f"Mismatch in inspiration IDs. Missing: {saved_ids - returned_ids}, " \
        f"Extra: {returned_ids - saved_ids}"


@settings(
    max_examples=20,
    deadline=5000,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspirations=st.lists(
        inspiration_strategy(min_tags=1, max_tags=5),
        min_size=5,
        max_size=10
    ),
    filter_tag=st.sampled_from(["AI", "healthcare", "technology", "education", "science"])
)
def test_property_2_single_tag_filter(temp_storage, inspirations, filter_tag):
    """Property 2 (single tag): Single tag filter works correctly.
    
    For any single filter tag, all returned inspirations must contain that tag,
    and all inspirations with that tag must be returned.
    
    Feature: web-ui-enhancements, Property 2
    Validates: Requirements 3.5
    """
    # Save all inspirations to storage
    for inspiration in inspirations:
        temp_storage.save_inspiration(inspiration)
    
    # Apply single tag filter
    filtered_inspirations = temp_storage.list_inspirations(tags=[filter_tag])
    
    # Count expected matches
    expected_matches = [insp for insp in inspirations if filter_tag in insp.tags]
    
    # Property: Number of results should match expected
    assert len(filtered_inspirations) == len(expected_matches), \
        f"Expected {len(expected_matches)} matches for tag '{filter_tag}', " \
        f"got {len(filtered_inspirations)}"
    
    # Property: All returned inspirations must have the filter tag
    for inspiration in filtered_inspirations:
        assert filter_tag in inspiration.tags, \
            f"Inspiration {inspiration.id} returned but doesn't have tag '{filter_tag}'. " \
            f"Tags: {inspiration.tags}"


@settings(
    max_examples=20,
    deadline=5000,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspirations=st.lists(
        inspiration_strategy(min_tags=1, max_tags=5),
        min_size=5,
        max_size=10
    ),
    filter_tags=st.lists(
        st.sampled_from(["AI", "healthcare", "technology", "education", "science"]),
        min_size=2,
        max_size=4,
        unique=True
    )
)
def test_property_2_multiple_tags_or_logic(temp_storage, inspirations, filter_tags):
    """Property 2 (OR logic): Multiple tags use OR logic (any tag matches).
    
    For any set of filter tags, an inspiration should be returned if it contains
    ANY of the filter tags (OR logic, not AND logic).
    
    Feature: web-ui-enhancements, Property 2
    Validates: Requirements 3.5
    """
    # Save all inspirations to storage
    for inspiration in inspirations:
        temp_storage.save_inspiration(inspiration)
    
    # Apply multiple tag filter
    filtered_inspirations = temp_storage.list_inspirations(tags=filter_tags)
    
    # Count expected matches (inspirations with ANY of the filter tags)
    expected_matches = [
        insp for insp in inspirations
        if any(tag in filter_tags for tag in insp.tags)
    ]
    
    # Property: Number of results should match expected
    assert len(filtered_inspirations) == len(expected_matches), \
        f"Expected {len(expected_matches)} matches for tags {filter_tags}, " \
        f"got {len(filtered_inspirations)}"
    
    # Property: Each returned inspiration has at least one matching tag
    for inspiration in filtered_inspirations:
        matching_tags = [tag for tag in inspiration.tags if tag in filter_tags]
        assert len(matching_tags) > 0, \
            f"Inspiration {inspiration.id} returned but has no matching tags. " \
            f"Inspiration tags: {inspiration.tags}, Filter tags: {filter_tags}"


@settings(
    max_examples=20,
    deadline=5000,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspirations=st.lists(
        inspiration_strategy(min_tags=0, max_tags=5),
        min_size=1,
        max_size=10
    ),
    nonexistent_tag=st.text(
        alphabet=st.characters(whitelist_categories=("Lu",)),
        min_size=15,
        max_size=30
    )
)
def test_property_2_nonexistent_tag_returns_empty(temp_storage, inspirations, nonexistent_tag):
    """Property 2 (nonexistent tag): Filtering by nonexistent tag returns empty list.
    
    For any tag that doesn't exist in any inspiration, the filter should return
    an empty list.
    
    Feature: web-ui-enhancements, Property 2
    Validates: Requirements 3.5
    """
    # Ensure the tag doesn't exist in any inspiration
    assume(all(nonexistent_tag not in insp.tags for insp in inspirations))
    
    # Save all inspirations to storage
    for inspiration in inspirations:
        temp_storage.save_inspiration(inspiration)
    
    # Apply filter with nonexistent tag
    filtered_inspirations = temp_storage.list_inspirations(tags=[nonexistent_tag])
    
    # Property: Should return empty list
    assert len(filtered_inspirations) == 0, \
        f"Expected empty list for nonexistent tag '{nonexistent_tag}', " \
        f"got {len(filtered_inspirations)} results"


@settings(
    max_examples=20,
    deadline=5000,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspirations=st.lists(
        inspiration_strategy(min_tags=1, max_tags=5),
        min_size=5,
        max_size=10
    ),
    filter_tags=st.lists(
        st.sampled_from(["AI", "healthcare", "technology", "education", "science"]),
        min_size=1,
        max_size=3,
        unique=True
    )
)
def test_property_2_filter_idempotence(temp_storage, inspirations, filter_tags):
    """Property 2 (idempotence): Applying the same filter multiple times yields same results.
    
    For any filter, applying it multiple times should always return the same results.
    
    Feature: web-ui-enhancements, Property 2
    Validates: Requirements 3.5
    """
    # Save all inspirations to storage
    for inspiration in inspirations:
        temp_storage.save_inspiration(inspiration)
    
    # Apply filter multiple times
    results1 = temp_storage.list_inspirations(tags=filter_tags)
    results2 = temp_storage.list_inspirations(tags=filter_tags)
    results3 = temp_storage.list_inspirations(tags=filter_tags)
    
    # Property: All results should be identical
    ids1 = {insp.id for insp in results1}
    ids2 = {insp.id for insp in results2}
    ids3 = {insp.id for insp in results3}
    
    assert ids1 == ids2 == ids3, \
        f"Filter results not idempotent. Results: {ids1}, {ids2}, {ids3}"
    
    # Property: Order should be consistent (by creation date, descending)
    for results in [results1, results2, results3]:
        for i in range(len(results) - 1):
            assert results[i].created_at >= results[i + 1].created_at, \
                f"Results not sorted by creation date (descending)"


@settings(
    max_examples=20,
    deadline=5000,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspirations=st.lists(
        inspiration_strategy(min_tags=0, max_tags=0),  # No tags
        min_size=1,
        max_size=10
    ),
    filter_tags=st.lists(
        st.sampled_from(["AI", "healthcare", "technology"]),
        min_size=1,
        max_size=3,
        unique=True
    )
)
def test_property_2_inspirations_without_tags_excluded(temp_storage, inspirations, filter_tags):
    """Property 2 (no tags): Inspirations without tags are excluded when filtering.
    
    For any filter, inspirations that have no tags at all should never be returned.
    
    Feature: web-ui-enhancements, Property 2
    Validates: Requirements 3.5
    """
    # Save all inspirations (all have empty tags)
    for inspiration in inspirations:
        temp_storage.save_inspiration(inspiration)
    
    # Apply filter
    filtered_inspirations = temp_storage.list_inspirations(tags=filter_tags)
    
    # Property: Should return empty list (no inspirations have any tags)
    assert len(filtered_inspirations) == 0, \
        f"Expected empty list when filtering inspirations without tags, " \
        f"got {len(filtered_inspirations)} results"
