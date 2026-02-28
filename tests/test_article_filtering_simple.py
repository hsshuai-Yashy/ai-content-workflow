"""Simple test to debug article filtering."""

import tempfile
from datetime import datetime

from src.models import Article, ArticleStatus
from src.storage import JSONStorage


def test_simple_filtering():
    """Simple test to verify filtering works."""
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Create a few articles
        draft = Article(
            id="art_1",
            title="Draft Article",
            inspiration_id="insp_1",
            outline=None,
            content=None,
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        review = Article(
            id="art_2",
            title="Review Article",
            inspiration_id="insp_2",
            outline=None,
            content=None,
            content_versions=[],
            status=ArticleStatus.REVIEW,
            created_at=datetime.now(),
            published_at=None
        )
        
        published = Article(
            id="art_3",
            title="Published Article",
            inspiration_id="insp_3",
            outline=None,
            content=None,
            content_versions=[],
            status=ArticleStatus.PUBLISHED,
            created_at=datetime.now(),
            published_at=datetime.now()
        )
        
        # Save articles
        storage.save_article(draft)
        storage.save_article(review)
        storage.save_article(published)
        
        # Test filtering
        draft_articles = storage.list_articles(status=ArticleStatus.DRAFT)
        assert len(draft_articles) == 1
        assert draft_articles[0].id == "art_1"
        
        review_articles = storage.list_articles(status=ArticleStatus.REVIEW)
        assert len(review_articles) == 1
        assert review_articles[0].id == "art_2"
        
        published_articles = storage.list_articles(status=ArticleStatus.PUBLISHED)
        assert len(published_articles) == 1
        assert published_articles[0].id == "art_3"
        
        all_articles = storage.list_articles(status=None)
        assert len(all_articles) == 3
        
        print("Simple filtering test passed!")


if __name__ == "__main__":
    test_simple_filtering()
