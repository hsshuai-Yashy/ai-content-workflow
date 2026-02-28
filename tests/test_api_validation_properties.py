"""Property-based tests for API model validation error field identification.

Feature: web-ui-enhancements, Property 11: Validation error field identification

Validates: Requirements 6.7

Property 11: Validation error field identification
For any validation error, the error response should identify which specific field
failed validation and include a reason.

This test suite validates that all API request models properly identify validation
failures with field names and reasons, enabling clear user feedback.
"""

import pytest
from hypothesis import given, strategies as st, assume, settings, HealthCheck
from pydantic import ValidationError as PydanticValidationError

from src.web.models import (
    CreateInspirationRequest,
    GenerateOutlineRequest,
    GenerateContentRequest,
    UpdateContentRequest,
    UpdateStatusRequest,
    ArticleStatusEnum,
    OptimizationTypeEnum,
    create_validation_error_response,
    create_error_response_from_exception,
)
from src.exceptions import ValidationError


class TestValidationErrorFieldIdentification:
    """Property-based tests for validation error field identification.
    
    Feature: web-ui-enhancements, Property 11: Validation error field identification
    
    Validates: Requirements 6.7
    
    Property 11: Validation error field identification
    For any validation error, the error response should identify which specific field
    failed validation and include a reason.
    """
    
    # ========================================================================
    # CreateInspirationRequest Validation Tests
    # ========================================================================
    
    @settings(
        max_examples=20,  # Reduced for performance with large strings
        suppress_health_check=[
            HealthCheck.function_scoped_fixture,
            HealthCheck.large_base_example,
            HealthCheck.data_too_large,
            HealthCheck.too_slow
        ]
    )
    @given(extra_chars=st.integers(min_value=1, max_value=100))
    def test_inspiration_content_too_long_identifies_field(self, extra_chars):
        """Property: Content exceeding max_length always produces ValidationError with field identification.
        
        For any content string longer than 5000 characters, validation should fail
        and the error should identify 'content' as the problematic field.
        """
        # Generate content that is exactly 5000 + extra_chars long
        content = "a" * (5000 + extra_chars)
        with pytest.raises(PydanticValidationError) as exc_info:
            CreateInspirationRequest(content=content, tags=[])
        
        # Extract error details
        errors = exc_info.value.errors()
        assert len(errors) > 0, "ValidationError should contain at least one error"
        
        # Check that at least one error identifies the 'content' field
        content_errors = [e for e in errors if 'content' in str(e.get('loc', []))]
        assert len(content_errors) > 0, "Error should identify 'content' field"
        
        # Check that error has a message/reason
        for error in content_errors:
            assert 'msg' in error, "Error should include a message"
            assert len(error['msg']) > 0, "Error message should not be empty"
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(content=st.just(""))
    def test_inspiration_empty_content_identifies_field(self, content):
        """Property: Empty content always produces ValidationError with field identification.
        
        For empty content, validation should fail and identify 'content' as the field.
        """
        with pytest.raises(PydanticValidationError) as exc_info:
            CreateInspirationRequest(content=content, tags=[])
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        content_errors = [e for e in errors if 'content' in str(e.get('loc', []))]
        assert len(content_errors) > 0, "Error should identify 'content' field"
        
        # Check reason is provided
        for error in content_errors:
            assert 'msg' in error
            assert len(error['msg']) > 0
    
    @settings(
        max_examples=100,
        suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much]
    )
    @given(
        content=st.from_regex(r"[ \t\n\r]+", fullmatch=True)
    )
    def test_inspiration_whitespace_content_identifies_field(self, content):
        """Property: Whitespace-only content always produces ValidationError with field identification.
        
        For content that is only whitespace, validation should fail and identify
        'content' as the problematic field with a clear reason.
        """
        
        with pytest.raises(PydanticValidationError) as exc_info:
            CreateInspirationRequest(content=content, tags=[])
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        content_errors = [e for e in errors if 'content' in str(e.get('loc', []))]
        assert len(content_errors) > 0, "Error should identify 'content' field"
        
        # Check reason mentions whitespace or empty
        for error in content_errors:
            msg = error['msg'].lower()
            assert any(keyword in msg for keyword in ['empty', 'whitespace', 'blank']), \
                f"Error message should explain the whitespace issue: {error['msg']}"
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        content=st.text(min_size=1, max_size=100),
        tags=st.lists(st.integers())  # Invalid: tags should be strings
    )
    def test_inspiration_invalid_tags_type_identifies_field(self, content, tags):
        """Property: Invalid tag types always produce ValidationError with field identification.
        
        For tags that are not strings, validation should fail and identify 'tags'
        as the problematic field.
        """
        assume(len(tags) > 0)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            CreateInspirationRequest(content=content, tags=tags)
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check that error identifies 'tags' field
        tag_errors = [e for e in errors if 'tags' in str(e.get('loc', []))]
        assert len(tag_errors) > 0, "Error should identify 'tags' field"
        
        # Check reason is provided
        for error in tag_errors:
            assert 'msg' in error
            assert len(error['msg']) > 0
    
    # ========================================================================
    # GenerateOutlineRequest Validation Tests
    # ========================================================================
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(title=st.text(min_size=201, max_size=300))
    def test_outline_title_too_long_identifies_field(self, title):
        """Property: Title exceeding max_length always produces ValidationError with field identification.
        
        For any title longer than 200 characters, validation should fail and
        identify 'title' as the problematic field.
        """
        with pytest.raises(PydanticValidationError) as exc_info:
            GenerateOutlineRequest(inspiration_id="test_id", title=title)
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        title_errors = [e for e in errors if 'title' in str(e.get('loc', []))]
        assert len(title_errors) > 0, "Error should identify 'title' field"
        
        # Check reason is provided
        for error in title_errors:
            assert 'msg' in error
            assert len(error['msg']) > 0
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        title=st.text(min_size=1, max_size=100),
        inspiration_id=st.just("")
    )
    def test_outline_empty_inspiration_id_identifies_field(self, title, inspiration_id):
        """Property: Empty inspiration_id always produces ValidationError with field identification.
        
        For empty inspiration_id, validation should fail and identify 'inspiration_id'
        as the problematic field.
        """
        with pytest.raises(PydanticValidationError) as exc_info:
            GenerateOutlineRequest(inspiration_id=inspiration_id, title=title)
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        id_errors = [e for e in errors if 'inspiration_id' in str(e.get('loc', []))]
        assert len(id_errors) > 0, "Error should identify 'inspiration_id' field"
        
        # Check reason is provided
        for error in id_errors:
            assert 'msg' in error
            assert len(error['msg']) > 0
    
    # ========================================================================
    # GenerateContentRequest Validation Tests
    # ========================================================================
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(section_titles=st.just([]))
    def test_content_empty_section_list_identifies_field(self, section_titles):
        """Property: Empty section_titles list always produces ValidationError with field identification.
        
        For an empty list (not None), validation should fail and identify
        'section_titles' as the problematic field.
        """
        with pytest.raises(PydanticValidationError) as exc_info:
            GenerateContentRequest(section_titles=section_titles)
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        section_errors = [e for e in errors if 'section_titles' in str(e.get('loc', []))]
        assert len(section_errors) > 0, "Error should identify 'section_titles' field"
        
        # Check reason mentions empty list
        for error in section_errors:
            msg = error['msg'].lower()
            assert 'empty' in msg or 'none' in msg, \
                f"Error message should explain empty list issue: {error['msg']}"
    
    @settings(
        max_examples=100,
        suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much]
    )
    @given(
        section_titles=st.lists(
            st.from_regex(r"[ \t\n\r]+", fullmatch=True),
            min_size=1,
            max_size=5
        )
    )
    def test_content_whitespace_section_titles_identifies_field(self, section_titles):
        """Property: Whitespace-only section titles always produce ValidationError with field identification.
        
        For section titles that are only whitespace, validation should fail and
        identify 'section_titles' as the problematic field.
        """
        with pytest.raises(PydanticValidationError) as exc_info:
            GenerateContentRequest(section_titles=section_titles)
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        section_errors = [e for e in errors if 'section_titles' in str(e.get('loc', []))]
        assert len(section_errors) > 0, "Error should identify 'section_titles' field"
        
        # Check reason is provided
        for error in section_errors:
            assert 'msg' in error
            assert len(error['msg']) > 0
    
    # ========================================================================
    # UpdateContentRequest Validation Tests
    # ========================================================================
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(sections=st.just({}))
    def test_update_empty_sections_identifies_field(self, sections):
        """Property: Empty sections dict always produces ValidationError with field identification.
        
        For an empty sections dictionary, validation should fail and identify
        'sections' as the problematic field.
        """
        with pytest.raises(PydanticValidationError) as exc_info:
            UpdateContentRequest(sections=sections)
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        section_errors = [e for e in errors if 'sections' in str(e.get('loc', []))]
        assert len(section_errors) > 0, "Error should identify 'sections' field"
        
        # Check reason mentions empty
        for error in section_errors:
            msg = error['msg'].lower()
            assert 'empty' in msg, f"Error message should explain empty dict issue: {error['msg']}"
    
    @settings(
        max_examples=100,
        suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much]
    )
    @given(
        section_title=st.from_regex(r"[ \t\n\r]+", fullmatch=True),
        content=st.text(min_size=0, max_size=100)
    )
    def test_update_whitespace_section_title_identifies_field(self, section_title, content):
        """Property: Whitespace-only section titles always produce ValidationError with field identification.
        
        For section titles that are only whitespace, validation should fail and
        identify 'sections' as the problematic field.
        """
        sections = {section_title: content}
        
        with pytest.raises(PydanticValidationError) as exc_info:
            UpdateContentRequest(sections=sections)
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
        
        # Check field identification
        section_errors = [e for e in errors if 'sections' in str(e.get('loc', []))]
        assert len(section_errors) > 0, "Error should identify 'sections' field"
        
        # Check reason is provided
        for error in section_errors:
            assert 'msg' in error
            assert len(error['msg']) > 0
    
    # ========================================================================
    # Helper Function Tests
    # ========================================================================
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        field=st.text(min_size=1, max_size=50, alphabet=st.characters(min_codepoint=97, max_codepoint=122)),
        reason=st.text(min_size=1, max_size=200)
    )
    def test_create_validation_error_response_always_includes_field(self, field, reason):
        """Property: create_validation_error_response always includes field in details.
        
        For any field name and reason, the created error response should include
        the field name in the details dictionary.
        """
        error_response = create_validation_error_response(field=field, reason=reason)
        
        # Check error type
        assert error_response.error == "ValidationError"
        
        # Check message includes field
        assert field in error_response.message, \
            f"Error message should mention field '{field}': {error_response.message}"
        
        # Check details includes field and reason
        assert error_response.details is not None, "Details should not be None"
        assert "field" in error_response.details, "Details should include 'field' key"
        assert error_response.details["field"] == field, \
            f"Details field should be '{field}', got '{error_response.details['field']}'"
        
        assert "reason" in error_response.details, "Details should include 'reason' key"
        assert error_response.details["reason"] == reason, \
            f"Details reason should be '{reason}', got '{error_response.details['reason']}'"
        
        # Check suggestion is provided
        assert error_response.suggestion is not None, "Suggestion should be provided"
        assert len(error_response.suggestion) > 0, "Suggestion should not be empty"
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        field=st.text(min_size=1, max_size=50, alphabet=st.characters(min_codepoint=97, max_codepoint=122)),
        reason=st.text(min_size=1, max_size=200),
        suggestion=st.text(min_size=1, max_size=200)
    )
    def test_create_validation_error_response_uses_custom_suggestion(self, field, reason, suggestion):
        """Property: create_validation_error_response uses custom suggestion when provided.
        
        For any custom suggestion, the created error response should use that
        suggestion instead of the default.
        """
        error_response = create_validation_error_response(
            field=field,
            reason=reason,
            suggestion=suggestion
        )
        
        assert error_response.suggestion == suggestion, \
            f"Should use custom suggestion '{suggestion}', got '{error_response.suggestion}'"
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(error_message=st.text(min_size=1, max_size=200).filter(lambda x: x.strip() != ""))
    def test_create_error_response_from_exception_includes_message(self, error_message):
        """Property: create_error_response_from_exception always includes error message.
        
        For any exception with a non-empty message, the created error response should include
        that message and identify the exception type.
        """
        exception = ValidationError(error_message)
        error_response = create_error_response_from_exception(exception)
        
        # Check error type is identified
        assert error_response.error == "ValidationError", \
            f"Error type should be 'ValidationError', got '{error_response.error}'"
        
        # Check message is included
        assert error_response.message == error_message, \
            f"Error message should be '{error_message}', got '{error_response.message}'"
        
        # Check message is not empty
        assert len(error_response.message) > 0, "Error message should not be empty"
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(suggestion=st.text(min_size=1, max_size=200))
    def test_create_error_response_from_exception_uses_custom_suggestion(self, suggestion):
        """Property: create_error_response_from_exception uses custom suggestion when provided.
        
        For any custom suggestion, the created error response should include it.
        """
        exception = ValidationError("Test error")
        error_response = create_error_response_from_exception(exception, suggestion=suggestion)
        
        assert error_response.suggestion == suggestion, \
            f"Should use custom suggestion '{suggestion}', got '{error_response.suggestion}'"


class TestValidationErrorConsistency:
    """Additional property tests for validation error consistency."""
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        content=st.one_of(
            st.just(""),
            st.text(min_size=1, max_size=10).filter(lambda x: x.strip() == ""),
            st.text(min_size=5001, max_size=6000)
        ),
        tags=st.lists(st.text(min_size=0, max_size=20), max_size=10)
    )
    def test_all_validation_errors_have_field_and_reason(self, content, tags):
        """Property: All validation errors include field location and reason.
        
        For any invalid input to CreateInspirationRequest, all validation errors
        should include field location and a non-empty reason message.
        """
        try:
            CreateInspirationRequest(content=content, tags=tags)
        except PydanticValidationError as e:
            errors = e.errors()
            assert len(errors) > 0, "Should have at least one validation error"
            
            for error in errors:
                # Check field location is present
                assert 'loc' in error, "Error should include 'loc' (field location)"
                assert len(error['loc']) > 0, "Field location should not be empty"
                
                # Check message/reason is present
                assert 'msg' in error, "Error should include 'msg' (reason)"
                assert len(error['msg']) > 0, "Error message should not be empty"
                
                # Check error type is present
                assert 'type' in error, "Error should include 'type'"
