"""Property-based tests for FastAPI middleware functionality.

This module tests the correctness properties of the FastAPI application middleware,
including request logging, error handling, and request ID generation.

Feature: web-ui-enhancements
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
import structlog
from structlog.testing import LogCapture
import json

from src.web.app import create_app, LoggingMiddleware, ErrorHandlingMiddleware
from src.web.config import Settings
from src.exceptions import (
    ValidationError,
    NotFoundError,
    NetworkError,
    ConfigurationError,
    AIProviderError,
    StorageError,
    WorkflowError
)


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture
def test_settings():
    """Create test settings."""
    return Settings(
        web_host="127.0.0.1",
        web_port=8001,
        cors_origins=["http://localhost:3000"],
        log_level="INFO",
        log_format="json"
    )


@pytest.fixture
def log_capture():
    """Create a log capture for testing."""
    return LogCapture()


@pytest.fixture
def app_with_logging(test_settings, log_capture):
    """Create a FastAPI app with logging configured for testing."""
    # Configure structlog with log capture
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            log_capture,
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=False,
    )
    
    app = create_app(test_settings)
    
    # Add a test endpoint that returns success
    @app.get("/test/success")
    async def test_success():
        return {"status": "ok"}
    
    # Add test endpoints that raise different exceptions
    @app.get("/test/validation-error")
    async def test_validation_error():
        raise ValidationError("Invalid input")
    
    @app.get("/test/not-found-error")
    async def test_not_found_error():
        raise NotFoundError("Resource not found")
    
    @app.get("/test/network-error")
    async def test_network_error():
        raise NetworkError("Connection failed")
    
    @app.get("/test/config-error")
    async def test_config_error():
        raise ConfigurationError("Config missing")
    
    @app.get("/test/ai-provider-error")
    async def test_ai_provider_error():
        raise AIProviderError("AI service failed")
    
    @app.get("/test/storage-error")
    async def test_storage_error():
        raise StorageError("Storage failed")
    
    @app.get("/test/generic-error")
    async def test_generic_error():
        raise WorkflowError("Generic error")
    
    return app, log_capture


# ============================================================================
# Property 14: API request logging with request ID
# Feature: web-ui-enhancements, Property 14
# Validates: Requirements 7.4
# ============================================================================

@settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    method=st.sampled_from(["GET", "POST", "PUT", "DELETE"]),
    path=st.text(
        alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), min_codepoint=97, max_codepoint=122),
        min_size=1,
        max_size=20
    ).map(lambda s: f"/test/{s}"),
)
def test_property_14_api_request_logging_with_request_id(app_with_logging, method, path):
    """Property 14: API request logging with request ID.
    
    For any API request that is logged, the log entry must include a unique request_id field.
    
    This property verifies that:
    1. Every API request generates log entries
    2. All log entries for a request contain a request_id field
    3. The request_id is a non-empty string
    4. The request_id is unique for each request
    
    Feature: web-ui-enhancements, Property 14
    Validates: Requirements 7.4
    """
    app, log_capture = app_with_logging
    client = TestClient(app)
    
    # Clear previous logs
    log_capture.entries.clear()
    
    # Make the request (may fail with 404 or 405, but should still log)
    try:
        if method == "GET":
            client.get(path)
        elif method == "POST":
            client.post(path, json={})
        elif method == "PUT":
            client.put(path, json={})
        elif method == "DELETE":
            client.delete(path)
    except Exception:
        # Ignore errors - we're testing logging, not endpoint functionality
        pass
    
    # Get log entries
    entries = log_capture.entries
    
    # Property: At least one log entry should be generated for the request
    assert len(entries) > 0, "No log entries generated for API request"
    
    # Property: All log entries must have a request_id field
    for entry in entries:
        assert "request_id" in entry, f"Log entry missing request_id: {entry}"
        
        # Property: request_id must be a non-empty string
        request_id = entry["request_id"]
        assert isinstance(request_id, str), f"request_id is not a string: {type(request_id)}"
        assert len(request_id) > 0, "request_id is empty"
    
    # Property: All log entries for this request should have the same request_id
    request_ids = [entry["request_id"] for entry in entries]
    unique_request_ids = set(request_ids)
    assert len(unique_request_ids) == 1, f"Multiple request_ids found for single request: {unique_request_ids}"


@settings(
    max_examples=50,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    num_requests=st.integers(min_value=2, max_value=10)
)
def test_property_14_unique_request_ids_across_requests(app_with_logging, num_requests):
    """Property 14 (uniqueness): Request IDs are unique across different requests.
    
    For any sequence of API requests, each request must have a unique request_id
    that is different from all other requests.
    
    Feature: web-ui-enhancements, Property 14
    Validates: Requirements 7.4
    """
    app, log_capture = app_with_logging
    client = TestClient(app)
    
    collected_request_ids = []
    
    for i in range(num_requests):
        # Clear logs for this request
        log_capture.entries.clear()
        
        # Make a request
        client.get("/test/success")
        
        # Extract request_id from logs
        entries = log_capture.entries
        if len(entries) > 0:
            request_id = entries[0].get("request_id")
            if request_id:
                collected_request_ids.append(request_id)
    
    # Property: All request IDs should be unique
    assert len(collected_request_ids) == len(set(collected_request_ids)), \
        f"Duplicate request IDs found: {collected_request_ids}"


# ============================================================================
# Property 9: User-friendly error messages
# Feature: web-ui-enhancements, Property 9
# Validates: Requirements 6.1
# ============================================================================

@settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    error_type=st.sampled_from([
        "validation-error",
        "not-found-error",
        "network-error",
        "config-error",
        "ai-provider-error",
        "storage-error",
        "generic-error"
    ])
)
def test_property_9_user_friendly_error_messages(app_with_logging, error_type):
    """Property 9: User-friendly error messages.
    
    For any error that occurs, the error response should contain a non-empty message
    field that doesn't expose internal implementation details.
    
    This property verifies that:
    1. Error responses contain a 'message' field
    2. The message is a non-empty string
    3. The message doesn't contain internal details (stack traces, file paths, etc.)
    4. The error response has a proper structure
    
    Feature: web-ui-enhancements, Property 9
    Validates: Requirements 6.1
    """
    app, log_capture = app_with_logging
    client = TestClient(app)
    
    # Make request that triggers the error
    response = client.get(f"/test/{error_type}")
    
    # Property: Response should have an error status code
    assert response.status_code >= 400, f"Expected error status code, got {response.status_code}"
    
    # Property: Response should be valid JSON
    try:
        error_data = response.json()
    except json.JSONDecodeError:
        pytest.fail("Error response is not valid JSON")
    
    # Property: Error response must have a 'message' field
    assert "message" in error_data, f"Error response missing 'message' field: {error_data}"
    
    # Property: Message must be a non-empty string
    message = error_data["message"]
    assert isinstance(message, str), f"Message is not a string: {type(message)}"
    assert len(message.strip()) > 0, "Message is empty or only whitespace"
    
    # Property: Message should not contain internal implementation details
    internal_indicators = [
        "Traceback",
        "File \"",
        "line ",
        ".py",
        "Exception:",
        "raise ",
        "src/",
        "tests/",
        "__pycache__"
    ]
    
    for indicator in internal_indicators:
        assert indicator not in message, \
            f"Message contains internal detail '{indicator}': {message}"
    
    # Property: Error response should have an 'error' field with error type
    assert "error" in error_data, f"Error response missing 'error' field: {error_data}"
    assert isinstance(error_data["error"], str), "Error type is not a string"
    assert len(error_data["error"]) > 0, "Error type is empty"


# ============================================================================
# Property 10: Error classification correctness
# Feature: web-ui-enhancements, Property 10
# Validates: Requirements 6.4
# ============================================================================

@settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    error_endpoint=st.sampled_from([
        ("validation-error", 400, "user"),
        ("not-found-error", 404, "user"),
        ("network-error", 503, "system"),
        ("config-error", 500, "system"),
        ("ai-provider-error", 502, "system"),
        ("storage-error", 500, "system"),
        ("generic-error", 500, "system")
    ])
)
def test_property_10_error_classification_correctness(app_with_logging, error_endpoint):
    """Property 10: Error classification correctness.
    
    For any error, it should be classified as either a user error (4xx status code)
    or system error (5xx status code) based on the exception type.
    
    This property verifies that:
    1. ValidationError and NotFoundError map to 4xx (user errors)
    2. System errors (Network, Config, AIProvider, Storage) map to 5xx
    3. The classification is consistent across all occurrences
    4. The status code matches the expected classification
    
    Feature: web-ui-enhancements, Property 10
    Validates: Requirements 6.4
    """
    app, log_capture = app_with_logging
    client = TestClient(app)
    
    error_type, expected_status, error_class = error_endpoint
    
    # Make request that triggers the error
    response = client.get(f"/test/{error_type}")
    
    # Property: Status code should match expected classification
    assert response.status_code == expected_status, \
        f"Expected status {expected_status} for {error_type}, got {response.status_code}"
    
    # Property: User errors should have 4xx status codes
    if error_class == "user":
        assert 400 <= response.status_code < 500, \
            f"User error {error_type} should have 4xx status, got {response.status_code}"
    
    # Property: System errors should have 5xx status codes
    if error_class == "system":
        assert 500 <= response.status_code < 600, \
            f"System error {error_type} should have 5xx status, got {response.status_code}"
    
    # Property: Error response should indicate the error type
    error_data = response.json()
    assert "error" in error_data, "Error response missing 'error' field"
    
    # Property: Error type should match the exception class name
    error_type_name = error_data["error"]
    assert "Error" in error_type_name, f"Error type should contain 'Error': {error_type_name}"


@settings(
    max_examples=50,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    error_type=st.sampled_from([
        "validation-error",
        "not-found-error",
        "network-error",
        "config-error",
        "ai-provider-error",
        "storage-error"
    ]),
    num_requests=st.integers(min_value=2, max_value=5)
)
def test_property_10_consistent_error_classification(app_with_logging, error_type, num_requests):
    """Property 10 (consistency): Error classification is consistent across requests.
    
    For any error type, the same exception should always map to the same HTTP status code
    across multiple requests.
    
    Feature: web-ui-enhancements, Property 10
    Validates: Requirements 6.4
    """
    app, log_capture = app_with_logging
    client = TestClient(app)
    
    status_codes = []
    
    for _ in range(num_requests):
        response = client.get(f"/test/{error_type}")
        status_codes.append(response.status_code)
    
    # Property: All status codes should be identical
    unique_status_codes = set(status_codes)
    assert len(unique_status_codes) == 1, \
        f"Inconsistent status codes for {error_type}: {status_codes}"
