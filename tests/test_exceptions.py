"""Tests for exception types and error handling"""

import pytest
from hypothesis import given, strategies as st

from src.exceptions import (
    WorkflowError,
    ValidationError,
    NotFoundError,
    NetworkError,
    ConfigurationError,
    AIProviderError,
    StorageError,
    EXCEPTION_STATUS_CODES,
    get_status_code,
)


# Property-based tests

@given(st.sampled_from([
    ValidationError,
    NotFoundError,
    NetworkError,
    ConfigurationError,
    AIProviderError,
    StorageError,
    WorkflowError,
]))
def test_property_exception_to_status_code_mapping(exception_class):
    """Property 27: Exception to HTTP status code mapping
    
    For any exception type, it should map to exactly one HTTP status code,
    and that mapping should be consistent across all occurrences.
    
    Validates: Requirements 11.7
    Feature: web-ui-enhancements, Property 27: Exception to HTTP status code mapping
    """
    # Create an instance of the exception
    exception = exception_class("Test error message")
    
    # Get the status code
    status_code = get_status_code(exception)
    
    # Verify it's a valid HTTP status code
    assert isinstance(status_code, int)
    assert 400 <= status_code < 600
    
    # Verify consistency - calling it again should return the same code
    assert get_status_code(exception) == status_code
    
    # Verify it matches the mapping dictionary
    assert status_code == EXCEPTION_STATUS_CODES.get(type(exception), 500)


@given(
    exception_class=st.sampled_from([
        ValidationError,
        NotFoundError,
        NetworkError,
        ConfigurationError,
        AIProviderError,
        StorageError,
        WorkflowError,
    ]),
    message=st.text(min_size=1, max_size=200)
)
def test_property_exception_message_preserved(exception_class, message):
    """Property: Exception messages are preserved
    
    For any exception with a message, the message should be accessible
    and preserved exactly as provided.
    """
    exception = exception_class(message)
    assert str(exception) == message


# Unit tests for exception context inclusion

def test_validation_error_with_context():
    """Test that ValidationError includes relevant context
    
    Requirements: 11.6
    """
    error = ValidationError("Invalid content: field 'title' cannot be empty")
    assert "title" in str(error)
    assert "empty" in str(error)


def test_not_found_error_with_resource_id():
    """Test that NotFoundError includes resource ID context
    
    Requirements: 11.6
    """
    resource_id = "article-123"
    error = NotFoundError(f"Article with ID '{resource_id}' not found")
    assert resource_id in str(error)
    assert "Article" in str(error)


def test_network_error_with_operation_context():
    """Test that NetworkError includes operation context
    
    Requirements: 11.6
    """
    error = NetworkError("Failed to connect to AI provider API at https://api.example.com")
    assert "AI provider" in str(error)
    assert "api.example.com" in str(error)


def test_configuration_error_with_missing_key():
    """Test that ConfigurationError includes missing configuration key
    
    Requirements: 11.6
    """
    error = ConfigurationError("Missing required configuration: ANTHROPIC_API_KEY")
    assert "ANTHROPIC_API_KEY" in str(error)
    assert "Missing" in str(error)


def test_ai_provider_error_with_original_error():
    """Test that AIProviderError preserves original error context
    
    Requirements: 11.6
    """
    original = ValueError("Invalid API response")
    error = AIProviderError("AI provider request failed", original_error=original)
    assert "AI provider" in str(error)
    assert error.original_error is original


def test_storage_error_with_operation_type():
    """Test that StorageError includes operation type context
    
    Requirements: 11.6
    """
    error = StorageError("Failed to save article: disk full")
    assert "save" in str(error)
    assert "article" in str(error)


# Unit tests for status code mapping

def test_validation_error_maps_to_400():
    """Test ValidationError maps to 400 Bad Request"""
    error = ValidationError("Invalid input")
    assert get_status_code(error) == 400


def test_not_found_error_maps_to_404():
    """Test NotFoundError maps to 404 Not Found"""
    error = NotFoundError("Resource not found")
    assert get_status_code(error) == 404


def test_configuration_error_maps_to_500():
    """Test ConfigurationError maps to 500 Internal Server Error"""
    error = ConfigurationError("Missing config")
    assert get_status_code(error) == 500


def test_ai_provider_error_maps_to_502():
    """Test AIProviderError maps to 502 Bad Gateway"""
    error = AIProviderError("AI service failed")
    assert get_status_code(error) == 502


def test_storage_error_maps_to_500():
    """Test StorageError maps to 500 Internal Server Error"""
    error = StorageError("Storage failed")
    assert get_status_code(error) == 500


def test_network_error_maps_to_503():
    """Test NetworkError maps to 503 Service Unavailable"""
    error = NetworkError("Connection failed")
    assert get_status_code(error) == 503


def test_workflow_error_maps_to_500():
    """Test base WorkflowError maps to 500 Internal Server Error"""
    error = WorkflowError("Generic error")
    assert get_status_code(error) == 500


def test_unknown_exception_defaults_to_500():
    """Test unknown exception types default to 500"""
    error = Exception("Unknown error")
    assert get_status_code(error) == 500


def test_custom_exception_defaults_to_500():
    """Test custom exception types not in mapping default to 500"""
    class CustomError(Exception):
        pass
    
    error = CustomError("Custom error")
    assert get_status_code(error) == 500


# Unit tests for exception hierarchy

def test_all_exceptions_inherit_from_workflow_error():
    """Test that all custom exceptions inherit from WorkflowError"""
    assert issubclass(ValidationError, WorkflowError)
    assert issubclass(NotFoundError, WorkflowError)
    assert issubclass(NetworkError, WorkflowError)
    assert issubclass(ConfigurationError, WorkflowError)
    assert issubclass(AIProviderError, WorkflowError)
    assert issubclass(StorageError, WorkflowError)


def test_workflow_error_inherits_from_exception():
    """Test that WorkflowError inherits from base Exception"""
    assert issubclass(WorkflowError, Exception)


def test_exception_status_codes_completeness():
    """Test that all exception types have status code mappings"""
    exception_types = [
        ValidationError,
        NotFoundError,
        NetworkError,
        ConfigurationError,
        AIProviderError,
        StorageError,
        WorkflowError,
    ]
    
    for exc_type in exception_types:
        assert exc_type in EXCEPTION_STATUS_CODES, f"{exc_type.__name__} missing from status code mapping"


def test_status_codes_are_valid_http_codes():
    """Test that all mapped status codes are valid HTTP codes"""
    for exc_type, status_code in EXCEPTION_STATUS_CODES.items():
        assert isinstance(status_code, int)
        assert 400 <= status_code < 600, f"{exc_type.__name__} maps to invalid status code {status_code}"
