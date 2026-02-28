"""Unit tests for specific error messages.

This module tests that the system provides specific, user-friendly error messages
for common failure scenarios as specified in requirements 6.5, 6.6, and 6.7.

Requirements:
    - 6.5: Missing API key error message
    - 6.6: Network connectivity failure error message
    - 6.7: Validation error with field identification
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.web.app import create_app
from src.web.config import Settings
from src.exceptions import (
    ConfigurationError,
    NetworkError,
    ValidationError
)


@pytest.fixture
def app():
    """Create a test FastAPI application."""
    settings = Settings(
        data_dir="./test_data",
        ai_provider="mock",
        log_level="ERROR"
    )
    return create_app(settings)


@pytest.fixture
def client(app):
    """Create a test client."""
    return TestClient(app)


class TestMissingAPIKeyError:
    """Test missing API key error messages (Requirement 6.5)."""
    
    def test_missing_anthropic_api_key_error_message(self, app, client):
        """Test that missing ANTHROPIC_API_KEY shows specific error message.
        
        Requirement 6.5: WHEN an API key is missing, THE System SHALL display
        "API key not configured. Please add your API key in Settings."
        """
        # Add a test endpoint that raises ConfigurationError for missing API key
        @app.get("/test/missing-api-key")
        async def test_missing_api_key():
            raise ConfigurationError("ANTHROPIC_API_KEY not configured")
        
        response = client.get("/test/missing-api-key")
        
        assert response.status_code == 500
        data = response.json()
        
        # Check that the error message matches the requirement
        assert data["error"] == "ConfigurationError"
        assert "API key not configured" in data["message"]
        assert "Settings" in data["message"]
        assert data["suggestion"] is not None
        assert "API key" in data["suggestion"]
    
    def test_missing_openai_api_key_error_message(self, app, client):
        """Test that missing OPENAI_API_KEY shows specific error message."""
        @app.get("/test/missing-openai-key")
        async def test_missing_openai_key():
            raise ConfigurationError("OPENAI_API_KEY not configured")
        
        response = client.get("/test/missing-openai-key")
        
        assert response.status_code == 500
        data = response.json()
        
        assert data["error"] == "ConfigurationError"
        assert "API key not configured" in data["message"]
        assert "Settings" in data["message"]
    
    def test_missing_dashscope_api_key_error_message(self, app, client):
        """Test that missing DASHSCOPE_API_KEY shows specific error message."""
        @app.get("/test/missing-dashscope-key")
        async def test_missing_dashscope_key():
            raise ConfigurationError("DASHSCOPE_API_KEY not configured")
        
        response = client.get("/test/missing-dashscope-key")
        
        assert response.status_code == 500
        data = response.json()
        
        assert data["error"] == "ConfigurationError"
        assert "API key not configured" in data["message"]
        assert "Settings" in data["message"]


class TestNetworkConnectivityError:
    """Test network connectivity failure error messages (Requirement 6.6)."""
    
    def test_network_failure_error_message(self, app, client):
        """Test that network failures show specific error message.
        
        Requirement 6.6: WHEN network connectivity fails, THE System SHALL display
        "Connection failed. Please check your internet connection and try again."
        """
        @app.get("/test/network-error")
        async def test_network_error():
            raise NetworkError("Connection timeout")
        
        response = client.get("/test/network-error")
        
        assert response.status_code == 503
        data = response.json()
        
        # Check that the error message matches the requirement
        assert data["error"] == "NetworkError"
        assert "Connection failed" in data["message"]
        assert "internet connection" in data["message"]
        assert "try again" in data["message"]
        assert data["suggestion"] is not None
    
    def test_network_timeout_error_message(self, app, client):
        """Test that network timeout shows specific error message."""
        @app.get("/test/network-timeout")
        async def test_network_timeout():
            raise NetworkError("Request timed out after 30 seconds")
        
        response = client.get("/test/network-timeout")
        
        assert response.status_code == 503
        data = response.json()
        
        assert data["error"] == "NetworkError"
        assert "Connection failed" in data["message"]
        assert "internet connection" in data["message"]
    
    def test_network_dns_error_message(self, app, client):
        """Test that DNS resolution failures show specific error message."""
        @app.get("/test/dns-error")
        async def test_dns_error():
            raise NetworkError("Failed to resolve hostname")
        
        response = client.get("/test/dns-error")
        
        assert response.status_code == 503
        data = response.json()
        
        assert data["error"] == "NetworkError"
        assert "Connection failed" in data["message"]


class TestValidationErrorWithFieldIdentification:
    """Test validation error messages with field identification (Requirement 6.7)."""
    
    def test_validation_error_identifies_field(self, app, client):
        """Test that validation errors identify which field is invalid.
        
        Requirement 6.7: WHEN validation fails, THE System SHALL display
        which field is invalid and why.
        """
        @app.get("/test/validation-error")
        async def test_validation_error():
            raise ValidationError("Invalid content: Content cannot be empty")
        
        response = client.get("/test/validation-error")
        
        assert response.status_code == 400
        data = response.json()
        
        # Check that the error identifies the field
        assert data["error"] == "ValidationError"
        assert "content" in data["message"].lower()
        assert data["suggestion"] is not None
    
    def test_validation_error_for_empty_content(self, app, client):
        """Test validation error for empty content field."""
        @app.get("/test/empty-content")
        async def test_empty_content():
            raise ValidationError("Invalid content: Content cannot be empty")
        
        response = client.get("/test/empty-content")
        
        assert response.status_code == 400
        data = response.json()
        
        assert data["error"] == "ValidationError"
        assert "content" in data["message"].lower()
        assert "empty" in data["message"].lower()
    
    def test_validation_error_for_invalid_outline(self, app, client):
        """Test validation error for missing outline."""
        @app.get("/test/invalid-outline")
        async def test_invalid_outline():
            raise ValidationError("Invalid outline: Article has no outline")
        
        response = client.get("/test/invalid-outline")
        
        assert response.status_code == 400
        data = response.json()
        
        assert data["error"] == "ValidationError"
        assert "outline" in data["message"].lower()
    
    def test_validation_error_for_invalid_status(self, app, client):
        """Test validation error for invalid status transition."""
        @app.get("/test/invalid-status")
        async def test_invalid_status():
            raise ValidationError("Invalid status: Cannot transition from published to draft")
        
        response = client.get("/test/invalid-status")
        
        assert response.status_code == 400
        data = response.json()
        
        assert data["error"] == "ValidationError"
        assert "status" in data["message"].lower()
        assert "transition" in data["message"].lower()
    
    def test_validation_error_includes_suggestion(self, app, client):
        """Test that validation errors include helpful suggestions."""
        @app.get("/test/validation-with-suggestion")
        async def test_validation_with_suggestion():
            raise ValidationError("Invalid content: Content cannot be empty")
        
        response = client.get("/test/validation-with-suggestion")
        
        assert response.status_code == 400
        data = response.json()
        
        # Suggestion should be present and helpful
        assert data["suggestion"] is not None
        assert len(data["suggestion"]) > 0
        assert "check" in data["suggestion"].lower() or "correct" in data["suggestion"].lower()


class TestErrorResponseStructure:
    """Test that all error responses follow the consistent structure."""
    
    def test_error_response_has_required_fields(self, app, client):
        """Test that error responses include all required fields."""
        @app.get("/test/any-error")
        async def test_any_error():
            raise ValidationError("Test error")
        
        response = client.get("/test/any-error")
        data = response.json()
        
        # All error responses must have these fields
        assert "error" in data
        assert "message" in data
        assert "suggestion" in data
        # details is optional
    
    def test_error_message_is_user_friendly(self, app, client):
        """Test that error messages don't expose internal details."""
        @app.get("/test/user-friendly")
        async def test_user_friendly():
            raise ValidationError("Invalid content: Content cannot be empty")
        
        response = client.get("/test/user-friendly")
        data = response.json()
        
        # Message should not contain technical jargon or stack traces
        message = data["message"]
        assert "traceback" not in message.lower()
        assert "exception" not in message.lower()
        assert "stack" not in message.lower()
        # Should be clear and actionable
        assert len(message) > 0
