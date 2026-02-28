"""Property-based tests for POST /api/articles endpoint.

This module tests the article creation endpoint using property-based testing
to verify correctness across a wide range of inputs.

Requirements: 1.2, 1.3
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from fastapi.testclient import TestClient
from src.web.app import create_app
from src.web.routers.articles import init_storage, init_workflow_manager
from src.web.config import Settings
from src.storage import JSONStorage
from src.models import Inspiration
import tempfile
import shutil
import os


# Test fixtures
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
    yield storage


@pytest.fixture(scope="module")
def client(test_settings, test_storage):
    """Create a test client."""
    app = create_app(test_settings)
    init_workflow_manager(test_settings)
    return TestClient(app)


# Hypothesis strategies
valid_title_strategy = st.text(min_size=1, max_size=500, alphabet=st.characters(
    blacklist_categories=('Cs',),  # Exclude surrogates
    blacklist_characters='\x00'  # Exclude null bytes
))

valid_inspiration_content_strategy = st.text(
    min_size=1,
    max_size=1000,
    alphabet=st.characters(
        blacklist_categories=('Cs',),
        blacklist_characters='\x00'
    )
)


# Property Tests

@settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    title=valid_title_strategy,
    inspiration_content=valid_inspiration_content_strategy
)
def test_property_article_creation_with_valid_inputs(
    client,
    test_storage,
    title,
    inspiration_content
):
    """**Feature: web-article-generation, Property 1: Article creation with valid inputs**
    
    For any valid inspiration_id and title, calling POST /api/articles should
    return a 201 status code and create a new Article object with the provided
    inspiration_id and title.
    
    **Validates: Requirements 1.2, 1.3**
    """
    from datetime import datetime
    
    # Create an inspiration first
    inspiration = Inspiration(
        id=f"insp_{hash(inspiration_content) % 10000}",
        content=inspiration_content.strip() if inspiration_content.strip() else "test",
        tags=[],
        created_at=datetime.now()
    )
    test_storage.save_inspiration(inspiration)
    
    # Create article request
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": inspiration.id,
            "title": title.strip() if title.strip() else "Test Title"
        }
    )
    
    # Verify response
    assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.json()}"
    
    data = response.json()
    assert "id" in data
    assert data["inspiration_id"] == inspiration.id
    assert data["title"] == (title.strip() if title.strip() else "Test Title")
    assert data["status"] == "draft"
    assert data["outline"] is None
    assert data["content"] is None
    assert "created_at" in data
    
    # Verify article was saved to storage
    article = test_storage.load_article(data["id"])
    assert article is not None
    assert article.inspiration_id == inspiration.id
    assert article.title == (title.strip() if title.strip() else "Test Title")


@settings(
    max_examples=50,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    title=valid_title_strategy
)
def test_property_invalid_inspiration_returns_404(
    client,
    test_storage,
    title
):
    """**Feature: web-article-generation, Property 2: Invalid inspiration_id returns 404**
    
    For any non-existent inspiration_id, calling POST /api/articles should
    return a 404 status code.
    
    **Validates: Requirements 1.4**
    """
    # Use a non-existent inspiration ID
    non_existent_id = f"nonexistent_{hash(title) % 100000}"
    
    # Create article request with non-existent inspiration
    response = client.post(
        "/api/articles",
        json={
            "inspiration_id": non_existent_id,
            "title": title.strip() if title.strip() else "Test Title"
        }
    )
    
    # Verify 404 response
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    
    data = response.json()
    assert "detail" in data
    error_detail = data["detail"]
    assert error_detail["error"] == "NotFoundError"
    assert "not found" in error_detail["message"].lower()


@settings(
    max_examples=50,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    inspiration_content=valid_inspiration_content_strategy,
    field_to_omit=st.sampled_from(["inspiration_id", "title"])
)
def test_property_missing_required_fields_returns_422(
    client,
    test_storage,
    inspiration_content,
    field_to_omit
):
    """**Feature: web-article-generation, Property 3: Missing required fields returns 422**
    
    For any request missing required fields (inspiration_id or title),
    calling POST /api/articles should return a 422 status code.
    
    **Validates: Requirements 1.5**
    """
    from datetime import datetime
    
    # Create an inspiration
    inspiration = Inspiration(
        id=f"insp_{hash(inspiration_content) % 10000}",
        content=inspiration_content.strip() if inspiration_content.strip() else "test",
        tags=[],
        created_at=datetime.now()
    )
    test_storage.save_inspiration(inspiration)
    
    # Create request with missing field
    request_data = {
        "inspiration_id": inspiration.id,
        "title": "Test Title"
    }
    del request_data[field_to_omit]
    
    # Send request
    response = client.post("/api/articles", json=request_data)
    
    # Verify 422 response
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    data = response.json()
    assert "detail" in data
