"""Unit tests for POST /api/articles endpoint.

This module tests specific scenarios for the article creation endpoint.

Requirements: 1.2, 1.3, 1.4, 1.5
"""

import pytest
from fastapi.testclient import TestClient
from src.web.app import create_app
from src.web.routers.articles import init_storage, init_workflow_manager
from src.web.config import Settings
from src.storage import JSONStorage
from src.models import Inspiration
from datetime import datetime
import tempfile
import shutil


@pytest.fixture(scope="module")
def test_settings():
    """Create test settings with temporary directory."""
    temp_dir = tempfile.mkdtemp()
    settings = Settings(
        data_dir=temp_dir,
        ai_provider="mock"
    )
    yield settings
    shutil.rmtree(temp_dir)


@pytest.fixture(scope="module")
def test_storage(test_settings):
    """Create a temporary storage for testing."""
    storage = JSONStorage(test_settings.data_dir)
    init_storage(test_settings)
    return storage


@pytest.fixture(scope="module")
def client(test_settings, test_storage):
    """Create a test client."""
    app = create_app(test_settings)
    init_workflow_manager(test_settings)
    return TestClient(app)


@pytest.fixture(scope="module")
def sample_inspiration(test_storage):
    """Create a sample inspiration for testing."""
    inspiration = Inspiration(
        id="test_insp_001",
        content="Write about the future of AI",
        tags=["AI", "technology"],
        created_at=datetime.now()
    )
    test_storage.save_inspiration(inspiration)
    return inspiration


def test_create_article_with_valid_inputs(client, sample_inspiration):
    """Test creating an article with valid inspiration_id and title.
    
    Requirements: 1.2, 1.3
    """
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": "The Future of AI in Healthcare"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    
    assert "id" in data
    assert data["inspiration_id"] == sample_inspiration.id
    assert data["title"] == "The Future of AI in Healthcare"
    assert data["status"] == "draft"
    assert data["outline"] is None
    assert data["content"] is None
    assert "created_at" in data
    assert data["published_at"] is None
    assert data["version_count"] == 0


def test_create_article_with_nonexistent_inspiration(client):
    """Test creating an article with non-existent inspiration_id returns 404.
    
    Requirements: 1.4
    """
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": "nonexistent_inspiration",
            "title": "Test Article"
        }
    )
    
    assert response.status_code == 404
    data = response.json()
    
    assert "detail" in data
    error_detail = data["detail"]
    assert error_detail["error"] == "NotFoundError"
    assert "not found" in error_detail["message"].lower()
    assert "suggestion" in error_detail


def test_create_article_missing_inspiration_id(client):
    """Test creating an article without inspiration_id returns 422.
    
    Requirements: 1.5
    """
    response = client.post(
        "/api/articles",
        json={
            "title": "Test Article"
        }
    )
    
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_create_article_missing_title(client, sample_inspiration):
    """Test creating an article without title returns 422.
    
    Requirements: 1.5
    """
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id
        }
    )
    
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_create_article_with_empty_title(client, sample_inspiration):
    """Test creating an article with empty title returns 422.
    
    Requirements: 1.5
    """
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": ""
        }
    )
    
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_create_article_with_whitespace_only_title(client, sample_inspiration):
    """Test creating an article with whitespace-only title returns 422.
    
    Requirements: 1.5
    """
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": "   "
        }
    )
    
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_create_article_with_long_title(client, sample_inspiration):
    """Test creating an article with title exceeding max length returns 422.
    
    Requirements: 1.5
    """
    long_title = "A" * 501  # Exceeds max length of 500
    
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": long_title
        }
    )
    
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_create_multiple_articles_from_same_inspiration(client, sample_inspiration):
    """Test creating multiple articles from the same inspiration.
    
    Requirements: 1.2, 1.3
    """
    # Create first article
    response1 = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": "First Article"
        }
    )
    assert response1.status_code == 201
    article1 = response1.json()
    
    # Create second article from same inspiration
    response2 = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": "Second Article"
        }
    )
    assert response2.status_code == 201
    article2 = response2.json()
    
    # Verify both articles exist and are different
    assert article1["id"] != article2["id"]
    assert article1["title"] != article2["title"]
    assert article1["inspiration_id"] == article2["inspiration_id"]


def test_create_article_with_special_characters_in_title(client, sample_inspiration):
    """Test creating an article with special characters in title.
    
    Requirements: 1.2, 1.3
    """
    special_title = "AI & ML: The Future (2024) - Part #1"
    
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": special_title
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == special_title


def test_create_article_with_unicode_title(client, sample_inspiration):
    """Test creating an article with Unicode characters in title.
    
    Requirements: 1.2, 1.3
    """
    unicode_title = "人工智能的未来 🤖"
    
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": sample_inspiration.id,
            "title": unicode_title
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == unicode_title
