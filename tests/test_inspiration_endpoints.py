"""Unit tests for inspiration API endpoints.

This module tests the inspiration REST API endpoints to ensure they work correctly
for specific examples and edge cases.

Feature: web-ui-enhancements
Requirements: 13.1, 13.2
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime
import tempfile
import shutil
import json

from src.web.app import create_app
from src.web.config import Settings
from src.web.routers.inspirations import init_storage
from src.models import Inspiration
from src.storage import JSONStorage


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture
def test_settings():
    """Create test settings with temporary data directory."""
    temp_dir = tempfile.mkdtemp()
    settings = Settings(
        web_host="127.0.0.1",
        web_port=8001,
        cors_origins=["http://localhost:3000"],
        log_level="INFO",
        log_format="console",
        data_dir=temp_dir
    )
    yield settings
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def client(test_settings):
    """Create a test client with configured app."""
    app = create_app(test_settings)
    init_storage(test_settings)
    return TestClient(app)


@pytest.fixture
def storage(test_settings):
    """Create a storage instance for test data setup."""
    return JSONStorage(test_settings.data_dir)


@pytest.fixture
def sample_inspirations(storage):
    """Create sample inspirations for testing."""
    inspirations = [
        Inspiration(
            id="insp_001",
            content="Write about AI in healthcare",
            tags=["AI", "healthcare"],
            created_at=datetime(2024, 1, 15, 10, 30, 0)
        ),
        Inspiration(
            id="insp_002",
            content="Explore quantum computing applications",
            tags=["technology", "science"],
            created_at=datetime(2024, 1, 16, 14, 20, 0)
        ),
        Inspiration(
            id="insp_003",
            content="Future of renewable energy",
            tags=["science", "environment"],
            created_at=datetime(2024, 1, 17, 9, 15, 0)
        ),
        Inspiration(
            id="insp_004",
            content="Machine learning in finance",
            tags=["AI", "finance"],
            created_at=datetime(2024, 1, 18, 11, 45, 0)
        ),
        Inspiration(
            id="insp_005",
            content="Space exploration milestones",
            tags=["science", "space"],
            created_at=datetime(2024, 1, 19, 16, 0, 0)
        )
    ]
    
    for inspiration in inspirations:
        storage.save_inspiration(inspiration)
    
    return inspirations


# ============================================================================
# GET /api/inspirations Tests
# Requirement: 13.1
# ============================================================================

def test_get_inspirations_returns_correct_structure(client, sample_inspirations):
    """Test that GET /api/inspirations returns correct response structure.
    
    Requirement: 13.1
    """
    response = client.get("/api/inspirations")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return a list
    assert isinstance(data, list)
    assert len(data) == 5
    
    # Check structure of first item
    first_item = data[0]
    assert "id" in first_item
    assert "content" in first_item
    assert "tags" in first_item
    assert "created_at" in first_item
    
    # Verify data types
    assert isinstance(first_item["id"], str)
    assert isinstance(first_item["content"], str)
    assert isinstance(first_item["tags"], list)
    assert isinstance(first_item["created_at"], str)


def test_get_inspirations_returns_all_without_filter(client, sample_inspirations):
    """Test that GET /api/inspirations without filter returns all inspirations.
    
    Requirement: 13.1
    """
    response = client.get("/api/inspirations")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return all 5 inspirations
    assert len(data) == 5
    
    # Verify IDs are present
    returned_ids = {item["id"] for item in data}
    expected_ids = {insp.id for insp in sample_inspirations}
    assert returned_ids == expected_ids


def test_get_inspirations_sorted_by_date_descending(client, sample_inspirations):
    """Test that inspirations are sorted by creation date (newest first).
    
    Requirement: 13.1
    """
    response = client.get("/api/inspirations")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify sorting (newest first)
    dates = [datetime.fromisoformat(item["created_at"]) for item in data]
    assert dates == sorted(dates, reverse=True)
    
    # First item should be the newest
    assert data[0]["id"] == "insp_005"  # Created on 2024-01-19


def test_get_inspirations_with_single_tag_filter(client, sample_inspirations):
    """Test filtering inspirations by a single tag.
    
    Requirement: 13.1, 3.5
    """
    response = client.get("/api/inspirations?tags=AI")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return 2 inspirations with "AI" tag
    assert len(data) == 2
    
    # Verify all returned inspirations have the "AI" tag
    for item in data:
        assert "AI" in item["tags"]
    
    # Verify correct inspirations are returned
    returned_ids = {item["id"] for item in data}
    assert returned_ids == {"insp_001", "insp_004"}


def test_get_inspirations_with_multiple_tag_filter(client, sample_inspirations):
    """Test filtering inspirations by multiple tags (OR logic).
    
    Requirement: 13.1, 3.5
    """
    response = client.get("/api/inspirations?tags=AI&tags=science")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return inspirations with either "AI" OR "science" tag
    # insp_001 (AI), insp_002 (science), insp_003 (science), insp_004 (AI), insp_005 (science)
    assert len(data) == 5
    
    # Verify all returned inspirations have at least one of the filter tags
    for item in data:
        assert "AI" in item["tags"] or "science" in item["tags"]


def test_get_inspirations_with_nonexistent_tag(client, sample_inspirations):
    """Test filtering by a tag that doesn't exist returns empty list.
    
    Requirement: 13.1, 3.5
    """
    response = client.get("/api/inspirations?tags=nonexistent")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return empty list
    assert len(data) == 0


def test_get_inspirations_empty_database(client):
    """Test GET /api/inspirations with no inspirations in database.
    
    Requirement: 13.1
    """
    response = client.get("/api/inspirations")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return empty list
    assert isinstance(data, list)
    assert len(data) == 0


# ============================================================================
# POST /api/inspirations Tests
# Requirement: 13.2
# ============================================================================

def test_post_inspiration_creates_successfully(client):
    """Test that POST /api/inspirations creates a new inspiration.
    
    Requirement: 13.2
    """
    request_data = {
        "content": "Write about blockchain technology",
        "tags": ["technology", "blockchain"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    assert response.status_code == 201
    data = response.json()
    
    # Verify response structure
    assert "id" in data
    assert "content" in data
    assert "tags" in data
    assert "created_at" in data
    
    # Verify content matches request
    assert data["content"] == request_data["content"]
    assert data["tags"] == request_data["tags"]
    
    # Verify ID is generated
    assert data["id"].startswith("insp_")
    assert len(data["id"]) > 5
    
    # Verify created_at is set
    created_at = datetime.fromisoformat(data["created_at"])
    assert isinstance(created_at, datetime)


def test_post_inspiration_without_tags(client):
    """Test creating inspiration without tags.
    
    Requirement: 13.2
    """
    request_data = {
        "content": "Simple inspiration without tags"
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    assert response.status_code == 201
    data = response.json()
    
    # Should have empty tags list
    assert data["tags"] == []
    assert data["content"] == request_data["content"]


def test_post_inspiration_with_empty_tags_list(client):
    """Test creating inspiration with explicitly empty tags list.
    
    Requirement: 13.2
    """
    request_data = {
        "content": "Inspiration with empty tags",
        "tags": []
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    assert response.status_code == 201
    data = response.json()
    
    assert data["tags"] == []


def test_post_inspiration_persists_to_storage(client, storage):
    """Test that created inspiration is persisted to storage.
    
    Requirement: 13.2
    """
    request_data = {
        "content": "Test persistence",
        "tags": ["test"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    assert response.status_code == 201
    
    created_id = response.json()["id"]
    
    # Verify it can be retrieved from storage
    saved_inspiration = storage.load_inspiration(created_id)
    assert saved_inspiration is not None
    assert saved_inspiration.content == request_data["content"]
    assert saved_inspiration.tags == request_data["tags"]


def test_post_inspiration_empty_content_fails(client):
    """Test that creating inspiration with empty content fails validation.
    
    Requirement: 13.2, 6.7
    """
    request_data = {
        "content": "",
        "tags": ["test"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    # Should fail validation
    assert response.status_code == 422  # Pydantic validation error


def test_post_inspiration_whitespace_only_content_fails(client):
    """Test that creating inspiration with whitespace-only content fails validation.
    
    Requirement: 13.2, 6.7
    """
    request_data = {
        "content": "   \n\t  ",
        "tags": ["test"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    # Should fail validation
    assert response.status_code == 422  # Pydantic validation error


def test_post_inspiration_content_too_long_fails(client):
    """Test that creating inspiration with content exceeding max length fails.
    
    Requirement: 13.2, 6.7
    """
    request_data = {
        "content": "x" * 5001,  # Max is 5000
        "tags": ["test"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    # Should fail validation
    assert response.status_code == 422  # Pydantic validation error


def test_post_inspiration_missing_content_fails(client):
    """Test that creating inspiration without content field fails.
    
    Requirement: 13.2, 6.7
    """
    request_data = {
        "tags": ["test"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    # Should fail validation
    assert response.status_code == 422  # Pydantic validation error


def test_post_inspiration_invalid_tags_type_fails(client):
    """Test that creating inspiration with invalid tags type fails.
    
    Requirement: 13.2, 6.7
    """
    request_data = {
        "content": "Valid content",
        "tags": "not-a-list"  # Should be a list
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    # Should fail validation
    assert response.status_code == 422  # Pydantic validation error


def test_post_inspiration_trims_whitespace(client):
    """Test that content whitespace is trimmed.
    
    Requirement: 13.2
    """
    request_data = {
        "content": "  Content with whitespace  \n",
        "tags": ["test"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    assert response.status_code == 201
    data = response.json()
    
    # Content should be trimmed
    assert data["content"] == "Content with whitespace"


def test_post_inspiration_filters_empty_tags(client):
    """Test that empty tags are filtered out.
    
    Requirement: 13.2
    """
    request_data = {
        "content": "Test content",
        "tags": ["valid", "", "  ", "another"]
    }
    
    response = client.post("/api/inspirations", json=request_data)
    
    assert response.status_code == 201
    data = response.json()
    
    # Empty tags should be filtered
    assert data["tags"] == ["valid", "another"]


def test_post_multiple_inspirations_have_unique_ids(client):
    """Test that multiple inspirations get unique IDs.
    
    Requirement: 13.2
    """
    ids = []
    
    for i in range(5):
        request_data = {
            "content": f"Inspiration {i}",
            "tags": ["test"]
        }
        
        response = client.post("/api/inspirations", json=request_data)
        assert response.status_code == 201
        
        data = response.json()
        ids.append(data["id"])
    
    # All IDs should be unique
    assert len(ids) == len(set(ids))


def test_post_and_get_inspiration_roundtrip(client):
    """Test creating and then retrieving an inspiration.
    
    Requirement: 13.1, 13.2
    """
    # Create inspiration
    request_data = {
        "content": "Roundtrip test",
        "tags": ["test", "roundtrip"]
    }
    
    post_response = client.post("/api/inspirations", json=request_data)
    assert post_response.status_code == 201
    created_data = post_response.json()
    
    # Retrieve all inspirations
    get_response = client.get("/api/inspirations")
    assert get_response.status_code == 200
    all_inspirations = get_response.json()
    
    # Find the created inspiration
    found = False
    for inspiration in all_inspirations:
        if inspiration["id"] == created_data["id"]:
            found = True
            assert inspiration["content"] == request_data["content"]
            assert inspiration["tags"] == request_data["tags"]
            break
    
    assert found, "Created inspiration not found in GET response"
