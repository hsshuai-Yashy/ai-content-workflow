"""Property-based tests for article filtering.

This module tests the correctness properties related to article filtering,
specifically status-based filtering.

Feature: web-ui-enhancements
"""

import pytest
from hypothesis import given, strategies as st, settings
from datetime import datetime
from typing import List

from src.models import Article, ArticleStatus, Outline, Content, OutlineSection
from src.storage import JSONStorage
from src.web.routers.articles import _article_to_response
from src.web.models import ArticleStatusEnum


# Strategy for generating article statuses
article_status_strategy = st.sampled_from([
    ArticleStatus.DRAFT,
    ArticleStatus.REVIEW,
    ArticleStatus.PUBLISHED
])


# Strategy for generating articles
@st.composite
def article_strategy(draw, status=None):
    """Generate a random Article object.
    
    Args:
        draw: Hypothesis draw function
        status: Optional fixed status, otherwise random
        
    Returns:
        Article object
    """
    article_id = f"art_{draw(st.integers(min_value=1000, max_value=9999))}"
    title = draw(st.text(min_size=1, max_size=50, alphabet=st.characters(blacklist_categories=('Cs',))))
    inspiration_id = f"insp_{draw(st.integers(min_value=1000, max_value=9999))}"
    
    # Simplify: no outline or content for faster testing
    outline = None
    content = None
    content_versions = []
    
    # Use provided status or generate random one
    article_status = status if status is not None else draw(article_status_strategy)
    
    # Generate timestamps
    created_at = datetime.now()
    published_at = datetime.now() if article_status == ArticleStatus.PUBLISHED else None
    
    return Article(
        id=article_id,
        title=title,
        inspiration_id=inspiration_id,
        outline=outline,
        content=content,
        content_versions=content_versions,
        status=article_status,
        created_at=created_at,
        published_at=published_at
    )


# Feature: web-ui-enhancements, Property 3: Status-based article filtering
@settings(max_examples=50)
@given(
    articles=st.lists(article_strategy(), min_size=0, max_size=10),
    filter_status=st.one_of(st.none(), article_status_strategy)
)
def test_status_based_article_filtering_property(articles, filter_status):
    """Property 3: Status-based article filtering
    
    **Validates: Requirements 3.6**
    
    For any article status filter, all returned articles must have exactly that status,
    and no articles with that status should be excluded.
    
    This property ensures that:
    1. When a status filter is applied, only articles with that status are returned
    2. All articles with that status are included in the results
    3. No articles with different statuses are included
    4. When no filter is applied, all articles are returned
    """
    # Create temporary storage for this test
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_storage = JSONStorage(tmpdir)
        
        # Save all articles to storage
        for article in articles:
            temp_storage.save_article(article)
    
    # Retrieve articles with optional status filter
    filtered_articles = temp_storage.list_articles(status=filter_status)
    
    if filter_status is None:
        # Property: When no filter is applied, all articles should be returned
        assert len(filtered_articles) == len(articles), \
            "Without filter, all articles should be returned"
        
        # Verify all articles are present
        article_ids = {a.id for a in articles}
        filtered_ids = {a.id for a in filtered_articles}
        assert filtered_ids == article_ids, \
            "Without filter, all article IDs should be present"
    else:
        # Property: All returned articles must have exactly the filter status
        for article in filtered_articles:
            assert article.status == filter_status, \
                f"Filtered article {article.id} has status {article.status.value}, " \
                f"expected {filter_status.value}"
        
        # Property: No articles with the filter status should be excluded
        expected_articles = [a for a in articles if a.status == filter_status]
        expected_ids = {a.id for a in expected_articles}
        filtered_ids = {a.id for a in filtered_articles}
        
        assert filtered_ids == expected_ids, \
            f"Missing articles with status {filter_status.value}: " \
            f"{expected_ids - filtered_ids}"
        
        # Property: No articles with different statuses should be included
        for article in filtered_articles:
            assert article.status == filter_status, \
                f"Article {article.id} with status {article.status.value} " \
                f"should not be in results filtered by {filter_status.value}"


# Feature: web-ui-enhancements, Property 3: Status-based article filtering (edge cases)
@settings(max_examples=50)
@given(
    num_draft=st.integers(min_value=0, max_value=10),
    num_review=st.integers(min_value=0, max_value=10),
    num_published=st.integers(min_value=0, max_value=10)
)
def test_status_filtering_with_known_distribution(num_draft, num_review, num_published):
    """Property 3: Status-based article filtering with known distribution
    
    **Validates: Requirements 3.6**
    
    Test status filtering with a known distribution of article statuses.
    This ensures the filtering works correctly when we know exactly how many
    articles of each status exist.
    """
    # Create temporary storage for this test
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_storage = JSONStorage(tmpdir)
        
        # Create articles with specific statuses
        all_articles = []
        
        # Create draft articles
        for i in range(num_draft):
            article = Article(
                id=f"draft_{i}",
                title=f"Draft Article {i}",
                inspiration_id=f"insp_{i}",
                outline=None,
                content=None,
                content_versions=[],
                status=ArticleStatus.DRAFT,
                created_at=datetime.now(),
                published_at=None
            )
            all_articles.append(article)
            temp_storage.save_article(article)
        
        # Create review articles
        for i in range(num_review):
            article = Article(
                id=f"review_{i}",
                title=f"Review Article {i}",
                inspiration_id=f"insp_{i}",
                outline=None,
                content=None,
                content_versions=[],
                status=ArticleStatus.REVIEW,
                created_at=datetime.now(),
                published_at=None
            )
            all_articles.append(article)
            temp_storage.save_article(article)
        
        # Create published articles
        for i in range(num_published):
            article = Article(
                id=f"published_{i}",
                title=f"Published Article {i}",
                inspiration_id=f"insp_{i}",
                outline=None,
                content=None,
                content_versions=[],
                status=ArticleStatus.PUBLISHED,
                created_at=datetime.now(),
                published_at=datetime.now()
            )
            all_articles.append(article)
            temp_storage.save_article(article)
        
        # Test filtering by each status
        draft_articles = temp_storage.list_articles(status=ArticleStatus.DRAFT)
        assert len(draft_articles) == num_draft, \
            f"Expected {num_draft} draft articles, got {len(draft_articles)}"
        assert all(a.status == ArticleStatus.DRAFT for a in draft_articles), \
            "All filtered articles should have DRAFT status"
        
        review_articles = temp_storage.list_articles(status=ArticleStatus.REVIEW)
        assert len(review_articles) == num_review, \
            f"Expected {num_review} review articles, got {len(review_articles)}"
        assert all(a.status == ArticleStatus.REVIEW for a in review_articles), \
            "All filtered articles should have REVIEW status"
        
        published_articles = temp_storage.list_articles(status=ArticleStatus.PUBLISHED)
        assert len(published_articles) == num_published, \
            f"Expected {num_published} published articles, got {len(published_articles)}"
        assert all(a.status == ArticleStatus.PUBLISHED for a in published_articles), \
            "All filtered articles should have PUBLISHED status"
        
        # Test no filter returns all articles
        all_filtered = temp_storage.list_articles(status=None)
        assert len(all_filtered) == len(all_articles), \
            f"Expected {len(all_articles)} total articles, got {len(all_filtered)}"


# Feature: web-ui-enhancements, Property 3: Empty result set handling
@settings(max_examples=50)
@given(
    articles=st.lists(article_strategy(), min_size=1, max_size=10),
    filter_status=article_status_strategy
)
def test_status_filtering_empty_results(articles, filter_status):
    """Property 3: Status-based article filtering with empty results
    
    **Validates: Requirements 3.6**
    
    Test that filtering returns an empty list when no articles match the filter,
    and that this is handled correctly without errors.
    """
    # Create temporary storage for this test
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_storage = JSONStorage(tmpdir)
        
        # Ensure no articles have the filter status
        for article in articles:
            # Change all articles to a different status
            if article.status == filter_status:
                # Pick a different status
                other_statuses = [s for s in ArticleStatus if s != filter_status]
                article.status = other_statuses[0]
            temp_storage.save_article(article)
        
        # Filter by the status that no articles have
        filtered_articles = temp_storage.list_articles(status=filter_status)
        
        # Property: Should return empty list, not None or error
        assert filtered_articles is not None, "Filtered results should not be None"
        assert isinstance(filtered_articles, list), "Filtered results should be a list"
        assert len(filtered_articles) == 0, \
            f"Expected 0 articles with status {filter_status.value}, got {len(filtered_articles)}"
