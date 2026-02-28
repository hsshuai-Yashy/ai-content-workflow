"""Unit tests for article CRUD API endpoints.

This module tests the article API endpoints for listing, retrieving,
updating, and exporting articles.

Requirements: 13.3, 13.4, 13.8, 13.9, 13.10
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime
import tempfile
import os

from src.web.app import create_app
from src.web.config import Settings
from src.web.routers import articles
from src.models import Article, ArticleStatus, Content, Outline, OutlineSection
from src.storage import JSONStorage


@pytest.fixture
def test_settings(tmp_path):
    """Create test settings with temporary data directory."""
    return Settings(
        data_dir=str(tmp_path),
        log_level="ERROR",  # Reduce log noise in tests
        ai_provider="mock"
    )


@pytest.fixture
def test_storage(test_settings):
    """Create test storage instance."""
    storage = JSONStorage(test_settings.data_dir)
    # Initialize the router's storage
    articles.init_storage(test_settings)
    return storage


@pytest.fixture
def test_client(test_settings, test_storage):
    """Create test client with initialized storage."""
    app = create_app(test_settings)
    return TestClient(app)


@pytest.fixture
def sample_articles(test_storage):
    """Create sample articles for testing."""
    articles_list = []
    
    # Draft article
    draft = Article(
        id="art_draft_1",
        title="Draft Article",
        inspiration_id="insp_1",
        outline=Outline(sections=[
            OutlineSection(title="Introduction", subsections=["Background"])
        ]),
        content=Content(sections={"Introduction": "This is a draft article."}),
        content_versions=[Content(sections={"Introduction": "This is a draft article."})],
        status=ArticleStatus.DRAFT,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(draft)
    articles_list.append(draft)
    
    # Review article
    review = Article(
        id="art_review_1",
        title="Review Article",
        inspiration_id="insp_2",
        outline=Outline(sections=[
            OutlineSection(title="Main Content", subsections=[])
        ]),
        content=Content(sections={"Main Content": "This is under review."}),
        content_versions=[Content(sections={"Main Content": "This is under review."})],
        status=ArticleStatus.REVIEW,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(review)
    articles_list.append(review)
    
    # Published article
    published = Article(
        id="art_published_1",
        title="Published Article",
        inspiration_id="insp_3",
        outline=Outline(sections=[
            OutlineSection(title="Conclusion", subsections=[])
        ]),
        content=Content(sections={"Conclusion": "This is published."}),
        content_versions=[Content(sections={"Conclusion": "This is published."})],
        status=ArticleStatus.PUBLISHED,
        created_at=datetime.now(),
        published_at=datetime.now()
    )
    test_storage.save_article(published)
    articles_list.append(published)
    
    return articles_list


# Test GET /api/articles - List all articles
def test_list_articles_all(test_client, sample_articles):
    """Test GET /api/articles returns all articles.
    
    Requirement: 13.3 - GET /api/articles endpoint to list articles
    """
    response = test_client.get("/api/articles")
    
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list)
    assert len(data) == 3
    
    # Verify article IDs are present
    article_ids = {article["id"] for article in data}
    expected_ids = {a.id for a in sample_articles}
    assert article_ids == expected_ids


# Test GET /api/articles with status filter
def test_list_articles_filtered_by_status(test_client, sample_articles):
    """Test GET /api/articles with status filter.
    
    Requirement: 3.6 - Support filtering articles by status
    """
    # Filter by draft
    response = test_client.get("/api/articles?status=draft")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "draft"
    assert data[0]["id"] == "art_draft_1"
    
    # Filter by review
    response = test_client.get("/api/articles?status=review")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "review"
    assert data[0]["id"] == "art_review_1"
    
    # Filter by published
    response = test_client.get("/api/articles?status=published")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "published"
    assert data[0]["id"] == "art_published_1"


# Test GET /api/articles/{id} - Get article details
def test_get_article_details(test_client, sample_articles):
    """Test GET /api/articles/{id} returns article details.
    
    Requirement: 13.4 - GET /api/articles/{id} endpoint to retrieve article details
    """
    response = test_client.get("/api/articles/art_draft_1")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["id"] == "art_draft_1"
    assert data["title"] == "Draft Article"
    assert data["status"] == "draft"
    assert data["inspiration_id"] == "insp_1"
    assert data["outline"] is not None
    assert data["content"] is not None
    assert "Introduction" in data["content"]
    assert data["version_count"] == 1


# Test GET /api/articles/{id} - Article not found
def test_get_article_not_found(test_client):
    """Test GET /api/articles/{id} returns 404 for non-existent article.
    
    Requirement: 13.4 - GET /api/articles/{id} endpoint to retrieve article details
    """
    response = test_client.get("/api/articles/nonexistent_id")
    
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert data["error"] == "NotFoundError"


# Test PUT /api/articles/{id}/content - Update article content
def test_update_article_content(test_client, sample_articles):
    """Test PUT /api/articles/{id}/content updates article content.
    
    Requirement: 13.8 - PUT /api/articles/{id}/content endpoint to update article content
    Requirement: 4.2 - Persist content changes to storage
    """
    new_content = {
        "Introduction": "Updated introduction content",
        "New Section": "This is a new section"
    }
    
    response = test_client.put(
        "/api/articles/art_draft_1/content",
        json={"sections": new_content}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["id"] == "art_draft_1"
    assert data["content"] == new_content
    
    # Verify persistence by retrieving the article again
    get_response = test_client.get("/api/articles/art_draft_1")
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data["content"] == new_content


# Test PUT /api/articles/{id}/content - Article not found
def test_update_content_article_not_found(test_client):
    """Test PUT /api/articles/{id}/content returns 404 for non-existent article.
    
    Requirement: 13.8 - PUT /api/articles/{id}/content endpoint to update article content
    """
    response = test_client.put(
        "/api/articles/nonexistent_id/content",
        json={"sections": {"Test": "Content"}}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert data["error"] == "NotFoundError"


# Test PUT /api/articles/{id}/content - Invalid request
def test_update_content_invalid_request(test_client, sample_articles):
    """Test PUT /api/articles/{id}/content validates request data.
    
    Requirement: 13.8 - PUT /api/articles/{id}/content endpoint to update article content
    """
    # Empty sections dictionary
    response = test_client.put(
        "/api/articles/art_draft_1/content",
        json={"sections": {}}
    )
    
    assert response.status_code == 422  # Validation error


# Test PUT /api/articles/{id}/status - Update article status
def test_update_article_status(test_client, sample_articles):
    """Test PUT /api/articles/{id}/status updates article status.
    
    Requirement: 13.9 - PUT /api/articles/{id}/status endpoint to update article status
    """
    response = test_client.put(
        "/api/articles/art_draft_1/status",
        json={"status": "review"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["id"] == "art_draft_1"
    assert data["status"] == "review"
    
    # Verify persistence
    get_response = test_client.get("/api/articles/art_draft_1")
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data["status"] == "review"


# Test PUT /api/articles/{id}/status - Publish sets timestamp
def test_update_status_to_published_sets_timestamp(test_client, sample_articles):
    """Test that changing status to published sets published_at timestamp.
    
    Requirement: 13.9 - PUT /api/articles/{id}/status endpoint to update article status
    """
    response = test_client.put(
        "/api/articles/art_draft_1/status",
        json={"status": "published"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "published"
    assert data["published_at"] is not None


# Test PUT /api/articles/{id}/status - Article not found
def test_update_status_article_not_found(test_client):
    """Test PUT /api/articles/{id}/status returns 404 for non-existent article.
    
    Requirement: 13.9 - PUT /api/articles/{id}/status endpoint to update article status
    """
    response = test_client.put(
        "/api/articles/nonexistent_id/status",
        json={"status": "published"}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert data["error"] == "NotFoundError"


# Test GET /api/articles/{id}/export - Export article to markdown
def test_export_article_to_markdown(test_client, sample_articles):
    """Test GET /api/articles/{id}/export exports article as markdown.
    
    Requirement: 13.10 - GET /api/articles/{id}/export endpoint to export articles
    """
    response = test_client.get("/api/articles/art_draft_1/export")
    
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/markdown; charset=utf-8"
    
    content = response.text
    
    # Verify markdown structure
    assert "# Draft Article" in content
    assert "**Status:** draft" in content
    assert "**Created:**" in content
    assert "## Outline" in content
    assert "## Content" in content
    assert "Introduction" in content


# Test GET /api/articles/{id}/export - Article not found
def test_export_article_not_found(test_client):
    """Test GET /api/articles/{id}/export returns 404 for non-existent article.
    
    Requirement: 13.10 - GET /api/articles/{id}/export endpoint to export articles
    """
    response = test_client.get("/api/articles/nonexistent_id/export")
    
    assert response.status_code == 404


# Test GET /api/articles/{id}/export - Article without content
def test_export_article_without_content(test_client, test_storage):
    """Test exporting an article that has no content yet.
    
    Requirement: 13.10 - GET /api/articles/{id}/export endpoint to export articles
    """
    # Create article without content
    article = Article(
        id="art_no_content",
        title="Article Without Content",
        inspiration_id="insp_test",
        outline=None,
        content=None,
        content_versions=[],
        status=ArticleStatus.DRAFT,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(article)
    
    response = test_client.get("/api/articles/art_no_content/export")
    
    assert response.status_code == 200
    content = response.text
    
    assert "# Article Without Content" in content
    assert "*No content generated yet*" in content


# Test response model structure
def test_article_response_structure(test_client, sample_articles):
    """Test that article response has correct structure.
    
    Requirement: 13.4 - GET /api/articles/{id} endpoint to retrieve article details
    """
    response = test_client.get("/api/articles/art_draft_1")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify all required fields are present
    required_fields = [
        "id", "title", "inspiration_id", "status",
        "created_at", "version_count"
    ]
    for field in required_fields:
        assert field in data, f"Missing required field: {field}"
    
    # Verify optional fields
    assert "outline" in data
    assert "content" in data
    assert "published_at" in data
    
    # Verify outline structure if present
    if data["outline"]:
        assert "sections" in data["outline"]
        assert isinstance(data["outline"]["sections"], list)
        if len(data["outline"]["sections"]) > 0:
            section = data["outline"]["sections"][0]
            assert "title" in section
            assert "subsections" in section



# ============================================================================
# Generation Endpoints Tests
# Requirements: 13.5, 13.6, 13.7
# ============================================================================

@pytest.fixture
def mock_ai_provider(monkeypatch):
    """Create a mock AI provider for testing generation endpoints."""
    from unittest.mock import Mock
    from src.ai_provider import AIProviderInterface
    
    mock_provider = Mock(spec=AIProviderInterface)
    
    # Mock generate_outline
    mock_provider.generate_outline = Mock(
        return_value="## Section 1\n\n- Subsection 1.1\n- Subsection 1.2\n\n## Section 2\n\n- Subsection 2.1"
    )
    
    # Mock generate_section_content
    mock_provider.generate_section_content = Mock(
        side_effect=lambda section_title, outline, previous_content: 
            f"Generated content for {section_title}. This is a detailed section with multiple paragraphs."
    )
    
    # Mock optimize_content
    mock_provider.optimize_content = Mock(
        side_effect=lambda content, optimization_type:
            f"[OPTIMIZED-{optimization_type}] {content}"
    )
    
    return mock_provider


@pytest.fixture
def sample_inspiration(test_storage):
    """Create a sample inspiration for testing."""
    from src.models import Inspiration
    
    inspiration = Inspiration(
        id="insp_gen_test",
        content="Write an article about AI in healthcare",
        tags=["AI", "healthcare"],
        created_at=datetime.now()
    )
    test_storage.save_inspiration(inspiration)
    return inspiration


@pytest.fixture
def article_with_outline(test_storage, sample_inspiration):
    """Create an article with an outline for testing content generation."""
    article = Article(
        id="art_with_outline",
        title="AI in Healthcare",
        inspiration_id=sample_inspiration.id,
        outline=Outline(sections=[
            OutlineSection(title="Introduction", subsections=["Background", "Motivation"]),
            OutlineSection(title="Main Benefits", subsections=["Efficiency", "Accuracy"]),
            OutlineSection(title="Conclusion", subsections=[])
        ]),
        content=None,
        content_versions=[],
        status=ArticleStatus.DRAFT,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(article)
    return article


@pytest.fixture
def article_with_content(test_storage, sample_inspiration):
    """Create an article with content for testing optimization."""
    article = Article(
        id="art_with_content",
        title="AI in Healthcare",
        inspiration_id=sample_inspiration.id,
        outline=Outline(sections=[
            OutlineSection(title="Introduction", subsections=[]),
            OutlineSection(title="Conclusion", subsections=[])
        ]),
        content=Content(sections={
            "Introduction": "AI is transforming healthcare in many ways.",
            "Conclusion": "The future of healthcare is bright with AI."
        }),
        content_versions=[],
        status=ArticleStatus.DRAFT,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(article)
    return article


# Test POST /api/articles/{id}/generate-outline
def test_generate_outline_creates_outline(test_client, sample_inspiration, test_storage, monkeypatch):
    """Test POST /api/articles/{id}/generate-outline creates an outline.
    
    Requirement: 13.5 - POST /api/articles/{id}/generate-outline endpoint
    """
    from unittest.mock import Mock, patch
    from src.ai_provider import MockAIProvider
    
    # Create an article without outline
    article = Article(
        id="art_no_outline_gen",
        title="Test Article",
        inspiration_id=sample_inspiration.id,
        outline=None,
        content=None,
        content_versions=[],
        status=ArticleStatus.DRAFT,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(article)
    
    # Mock the AI provider to return a simple outline
    mock_provider = MockAIProvider()
    
    # Patch the workflow manager's AI provider
    with patch('src.web.routers.articles.get_workflow_manager') as mock_get_wf:
        mock_wf = Mock()
        mock_wf.ai_provider = mock_provider
        mock_get_wf.return_value = mock_wf
        
        response = test_client.post(f"/api/articles/{article.id}/generate-outline")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == article.id
        assert data["outline"] is not None
        assert "sections" in data["outline"]
        assert len(data["outline"]["sections"]) > 0


# Test POST /api/articles/{id}/generate-content
def test_generate_content_generates_content(test_client, article_with_outline, test_storage, monkeypatch):
    """Test POST /api/articles/{id}/generate-content generates content.
    
    Requirement: 13.6 - POST /api/articles/{id}/generate-content endpoint
    """
    from unittest.mock import Mock, patch
    from src.ai_provider import MockAIProvider
    
    # Mock the AI provider
    mock_provider = MockAIProvider()
    
    # Patch the workflow manager's AI provider
    with patch('src.web.routers.articles.get_workflow_manager') as mock_get_wf:
        mock_wf = Mock()
        mock_wf.ai_provider = mock_provider
        mock_get_wf.return_value = mock_wf
        
        response = test_client.post(
            f"/api/articles/{article_with_outline.id}/generate-content",
            json={"section_titles": None}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == article_with_outline.id
        assert data["content"] is not None
        assert len(data["content"]) > 0
        
        # Verify all sections from outline have content
        for section in article_with_outline.outline.sections:
            assert section.title in data["content"]


# Test POST /api/articles/{id}/generate-content with specific sections
def test_generate_content_specific_sections(test_client, article_with_outline, test_storage, monkeypatch):
    """Test generating content for specific sections only.
    
    Requirement: 13.6 - POST /api/articles/{id}/generate-content endpoint
    """
    from unittest.mock import Mock, patch
    from src.ai_provider import MockAIProvider
    
    # Mock the AI provider
    mock_provider = MockAIProvider()
    
    # Patch the workflow manager's AI provider
    with patch('src.web.routers.articles.get_workflow_manager') as mock_get_wf:
        mock_wf = Mock()
        mock_wf.ai_provider = mock_provider
        mock_get_wf.return_value = mock_wf
        
        # Generate only the first section
        section_to_generate = article_with_outline.outline.sections[0].title
        
        response = test_client.post(
            f"/api/articles/{article_with_outline.id}/generate-content",
            json={"section_titles": [section_to_generate]}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["content"] is not None
        assert section_to_generate in data["content"]


# Test POST /api/articles/{id}/optimize
def test_optimize_content_optimizes_content(test_client, article_with_content, test_storage, monkeypatch):
    """Test POST /api/articles/{id}/optimize optimizes content.
    
    Requirement: 13.7 - POST /api/articles/{id}/optimize endpoint
    Requirement: 4.4 - Preserve previous version in content history
    """
    from unittest.mock import Mock, patch
    from src.ai_provider import MockAIProvider
    
    # Record original content
    original_content = dict(article_with_content.content.sections)
    original_version_count = len(article_with_content.content_versions)
    
    # Mock the AI provider
    mock_provider = MockAIProvider()
    
    # Patch the workflow manager's AI provider
    with patch('src.web.routers.articles.get_workflow_manager') as mock_get_wf:
        mock_wf = Mock()
        mock_wf.ai_provider = mock_provider
        mock_get_wf.return_value = mock_wf
        
        response = test_client.post(
            f"/api/articles/{article_with_content.id}/optimize",
            json={"optimization_type": "general"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == article_with_content.id
        assert data["content"] is not None
        
        # Verify version history grew
        assert data["version_count"] == original_version_count + 1


# Test POST /api/articles/{id}/optimize with different optimization types
def test_optimize_content_different_types(test_client, article_with_content, test_storage, monkeypatch):
    """Test optimization with different optimization types.
    
    Requirement: 13.7 - POST /api/articles/{id}/optimize endpoint
    """
    from unittest.mock import Mock, patch
    from src.ai_provider import MockAIProvider
    
    optimization_types = ["general", "grammar", "style", "readability"]
    
    for opt_type in optimization_types:
        # Mock the AI provider
        mock_provider = MockAIProvider()
        
        # Patch the workflow manager's AI provider
        with patch('src.web.routers.articles.get_workflow_manager') as mock_get_wf:
            mock_wf = Mock()
            mock_wf.ai_provider = mock_provider
            mock_get_wf.return_value = mock_wf
            
            response = test_client.post(
                f"/api/articles/{article_with_content.id}/optimize",
                json={"optimization_type": opt_type}
            )
            
            assert response.status_code == 200, f"Failed for optimization type: {opt_type}"


# Test POST /api/articles/{id}/optimize preserves version history
def test_optimize_preserves_version_history(test_client, article_with_content, test_storage, monkeypatch):
    """Test that optimization preserves the previous version in history.
    
    Requirement: 4.4 - Preserve previous version in content history
    """
    from unittest.mock import Mock, patch
    from src.ai_provider import MockAIProvider
    
    # Record original content
    original_sections = dict(article_with_content.content.sections)
    
    # Mock the AI provider
    mock_provider = MockAIProvider()
    
    # Patch the workflow manager's AI provider
    with patch('src.web.routers.articles.get_workflow_manager') as mock_get_wf:
        mock_wf = Mock()
        mock_wf.ai_provider = mock_provider
        mock_get_wf.return_value = mock_wf
        
        response = test_client.post(
            f"/api/articles/{article_with_content.id}/optimize",
            json={"optimization_type": "general"}
        )
        
        assert response.status_code == 200
        
        # Retrieve the article to check version history
        get_response = test_client.get(f"/api/articles/{article_with_content.id}")
        assert get_response.status_code == 200
        
        # Reload from storage to verify version history
        article = test_storage.load_article(article_with_content.id)
        assert len(article.content_versions) > 0
        
        # The last version in history should match the original content
        preserved_version = article.content_versions[-1]
        assert preserved_version.sections == original_sections


# Test generation endpoints with WebSocket support
def test_generation_endpoints_send_websocket_updates(test_client, article_with_outline, mock_ai_provider, monkeypatch):
    """Test that generation endpoints send WebSocket updates.
    
    Requirement: 2.1 - Establish WebSocket connection for real-time updates
    Requirement: 2.2 - Send section content through WebSocket
    Requirement: 2.4 - Send completion notification
    """
    # This test will be implemented once the endpoint is created
    pass


# Test generation endpoints send progress updates
def test_generation_endpoints_send_progress_updates(test_client, article_with_outline, mock_ai_provider, monkeypatch):
    """Test that generation endpoints send progress updates.
    
    Requirement: 5.4 - Display current operation stage
    Requirement: 5.6 - Display progress for each section being generated
    """
    # This test will be implemented once the endpoint is created
    pass


# Test error handling in generation endpoints
def test_generate_content_article_not_found(test_client):
    """Test that generate-content returns 404 for non-existent article.
    
    Requirement: 13.6 - POST /api/articles/{id}/generate-content endpoint
    """
    response = test_client.post(
        "/api/articles/nonexistent_id/generate-content",
        json={"section_titles": None}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert data["error"] == "NotFoundError"


def test_generate_content_no_outline(test_client, sample_inspiration, test_storage):
    """Test that generate-content returns error when article has no outline.
    
    Requirement: 13.6 - POST /api/articles/{id}/generate-content endpoint
    """
    # Create article without outline
    article = Article(
        id="art_no_outline",
        title="Test Article",
        inspiration_id=sample_inspiration.id,
        outline=None,
        content=None,
        content_versions=[],
        status=ArticleStatus.DRAFT,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(article)
    
    response = test_client.post(
        f"/api/articles/{article.id}/generate-content",
        json={"section_titles": None}
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "error" in data
    assert data["error"] == "ValidationError"


def test_optimize_content_article_not_found(test_client):
    """Test that optimize returns 404 for non-existent article.
    
    Requirement: 13.7 - POST /api/articles/{id}/optimize endpoint
    """
    response = test_client.post(
        "/api/articles/nonexistent_id/optimize",
        json={"optimization_type": "general"}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert data["error"] == "NotFoundError"


def test_optimize_content_no_content(test_client, sample_inspiration, test_storage):
    """Test that optimize returns error when article has no content.
    
    Requirement: 13.7 - POST /api/articles/{id}/optimize endpoint
    """
    # Create article without content
    article = Article(
        id="art_no_content_opt",
        title="Test Article",
        inspiration_id=sample_inspiration.id,
        outline=Outline(sections=[OutlineSection(title="Test", subsections=[])]),
        content=None,
        content_versions=[],
        status=ArticleStatus.DRAFT,
        created_at=datetime.now(),
        published_at=None
    )
    test_storage.save_article(article)
    
    response = test_client.post(
        f"/api/articles/{article.id}/optimize",
        json={"optimization_type": "general"}
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "error" in data
    assert data["error"] == "ValidationError"
