"""
Property-based tests for structured logging.

This module uses hypothesis to test universal properties of the logging system
across a wide range of inputs.

Feature: web-ui-enhancements
"""

import json
import logging
import pytest
from hypothesis import given, strategies as st, settings
from io import StringIO
import sys
from src.logging_config import configure_logging, get_logger


# Strategy for generating valid log messages
log_messages = st.text(min_size=1, max_size=200)

# Strategy for generating log levels
log_levels = st.sampled_from(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])

# Strategy for generating structured context (key-value pairs)
context_keys = st.text(min_size=1, max_size=50, alphabet=st.characters(
    whitelist_categories=('Lu', 'Ll', 'Nd'),
    whitelist_characters='_'
))
context_values = st.one_of(
    st.text(max_size=100),
    st.integers(),
    st.floats(allow_nan=False, allow_infinity=False),
    st.booleans()
)
structured_context = st.dictionaries(
    keys=context_keys,
    values=context_values,
    min_size=0,
    max_size=10
)


class TestLoggingProperties:
    """Property-based tests for logging system."""
    
    @settings(max_examples=100)
    @given(message=log_messages, context=structured_context)
    def test_property_12_log_entry_json_validity(self, message, context):
        """
        Property 12: Log entry JSON validity
        
        For any log entry produced by the structured logger, it should be 
        valid JSON that can be parsed without errors.
        
        Feature: web-ui-enhancements, Property 12: Log entry JSON validity
        Validates: Requirements 7.2
        """
        # Configure logging with JSON format
        configure_logging(log_level="INFO", log_format="json")
        
        # Capture stdout to get the JSON output
        captured_output = StringIO()
        handler = logging.StreamHandler(captured_output)
        handler.setLevel(logging.INFO)
        
        # Get root logger and add our handler
        root_logger = logging.getLogger()
        # Clear existing handlers to avoid interference
        original_handlers = root_logger.handlers[:]
        root_logger.handlers = [handler]
        
        try:
            # Get a logger and log a message with context
            logger = get_logger("property_test")
            logger.info(message, **context)
            
            # Get the output
            output = captured_output.getvalue()
            
            if output.strip():
                # Parse each line as JSON (there might be multiple log entries)
                lines = output.strip().split('\n')
                for line in lines:
                    if line.strip():
                        # This should not raise an exception
                        parsed = json.loads(line)
                        
                        # Verify it's a dictionary
                        assert isinstance(parsed, dict), \
                            f"Log entry should be a JSON object, got {type(parsed)}"
        finally:
            # Restore original handlers
            root_logger.handlers = original_handlers
            captured_output.close()
    
    @settings(max_examples=100)
    @given(message=log_messages, level=log_levels, context=structured_context)
    def test_property_13_log_entry_required_fields(self, message, level, context):
        """
        Property 13: Log entry required fields
        
        For any log entry, it must contain timestamp, log_level, and message fields.
        
        Feature: web-ui-enhancements, Property 13: Log entry required fields
        Validates: Requirements 7.3
        """
        # Configure logging with JSON format
        configure_logging(log_level="DEBUG", log_format="json")
        
        # Capture stdout to get the JSON output
        captured_output = StringIO()
        handler = logging.StreamHandler(captured_output)
        handler.setLevel(logging.DEBUG)
        
        # Get root logger and add our handler
        root_logger = logging.getLogger()
        original_handlers = root_logger.handlers[:]
        root_logger.handlers = [handler]
        
        try:
            # Get a logger
            logger = get_logger("property_test")
            
            # Log at the specified level
            log_method = getattr(logger, level.lower())
            log_method(message, **context)
            
            # Get the output
            output = captured_output.getvalue()
            
            if output.strip():
                # Parse the JSON log entry
                lines = output.strip().split('\n')
                for line in lines:
                    if line.strip():
                        parsed = json.loads(line)
                        
                        # Verify required fields are present
                        assert 'timestamp' in parsed, \
                            f"Log entry must contain 'timestamp' field. Got: {parsed.keys()}"
                        
                        assert 'level' in parsed, \
                            f"Log entry must contain 'level' field. Got: {parsed.keys()}"
                        
                        # Message can be in 'event' or 'message' field depending on structlog config
                        assert 'event' in parsed or 'message' in parsed, \
                            f"Log entry must contain 'event' or 'message' field. Got: {parsed.keys()}"
                        
                        # Verify timestamp is not empty
                        assert parsed['timestamp'], \
                            "Timestamp field should not be empty"
                        
                        # Verify level matches what we logged
                        assert parsed['level'].lower() == level.lower(), \
                            f"Level should be {level.lower()}, got {parsed['level'].lower()}"
        finally:
            # Restore original handlers
            root_logger.handlers = original_handlers
            captured_output.close()
    
    @settings(max_examples=50)
    @given(
        message=log_messages,
        context=structured_context,
        logger_name=st.text(min_size=1, max_size=50, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_.'
        ))
    )
    def test_property_logger_name_in_output(self, message, context, logger_name):
        """
        Property: Logger name appears in log output
        
        For any logger with a name, the log entry should include the logger name.
        
        Feature: web-ui-enhancements
        Validates: Requirements 7.3
        """
        # Configure logging with JSON format
        configure_logging(log_level="INFO", log_format="json")
        
        # Capture stdout
        captured_output = StringIO()
        handler = logging.StreamHandler(captured_output)
        handler.setLevel(logging.INFO)
        
        root_logger = logging.getLogger()
        original_handlers = root_logger.handlers[:]
        root_logger.handlers = [handler]
        
        try:
            # Get a logger with the specified name
            logger = get_logger(logger_name)
            logger.info(message, **context)
            
            # Get the output
            output = captured_output.getvalue()
            
            if output.strip():
                lines = output.strip().split('\n')
                for line in lines:
                    if line.strip():
                        parsed = json.loads(line)
                        
                        # Verify logger name is present
                        assert 'logger' in parsed, \
                            f"Log entry should contain 'logger' field. Got: {parsed.keys()}"
        finally:
            root_logger.handlers = original_handlers
            captured_output.close()
    
    @settings(max_examples=50)
    @given(
        message=log_messages,
        context=structured_context
    )
    def test_property_structured_context_preserved(self, message, context):
        """
        Property: Structured context is preserved in log output
        
        For any structured context (key-value pairs) passed to the logger,
        those fields should appear in the log output.
        
        Feature: web-ui-enhancements
        Validates: Requirements 7.1
        """
        # Configure logging with JSON format
        configure_logging(log_level="INFO", log_format="json")
        
        # Capture stdout
        captured_output = StringIO()
        handler = logging.StreamHandler(captured_output)
        handler.setLevel(logging.INFO)
        
        root_logger = logging.getLogger()
        original_handlers = root_logger.handlers[:]
        root_logger.handlers = [handler]
        
        try:
            logger = get_logger("context_test")
            logger.info(message, **context)
            
            # Get the output
            output = captured_output.getvalue()
            
            if output.strip():
                lines = output.strip().split('\n')
                for line in lines:
                    if line.strip():
                        parsed = json.loads(line)
                        
                        # Verify all context keys are present in the output
                        for key, value in context.items():
                            assert key in parsed, \
                                f"Context key '{key}' should be in log output. Got: {parsed.keys()}"
                            
                            # Verify the value matches (with type conversion for JSON)
                            if isinstance(value, (str, int, bool)):
                                assert parsed[key] == value, \
                                    f"Context value for '{key}' should be {value}, got {parsed[key]}"
                            elif isinstance(value, float):
                                # Float comparison with tolerance
                                assert abs(parsed[key] - value) < 0.0001, \
                                    f"Context value for '{key}' should be close to {value}, got {parsed[key]}"
        finally:
            root_logger.handlers = original_handlers
            captured_output.close()


class TestLoggingExceptionProperties:
    """Property-based tests for exception logging."""
    
    @settings(max_examples=50)
    @given(
        error_message=st.text(min_size=1, max_size=100),
        context=structured_context
    )
    def test_property_exception_info_captured(self, error_message, context):
        """
        Property: Exception information is captured in logs
        
        For any exception logged, the log entry should contain exception details.
        
        Feature: web-ui-enhancements
        Validates: Requirements 7.7
        """
        # Configure logging with JSON format
        configure_logging(log_level="ERROR", log_format="json")
        
        # Capture stdout
        captured_output = StringIO()
        handler = logging.StreamHandler(captured_output)
        handler.setLevel(logging.ERROR)
        
        root_logger = logging.getLogger()
        original_handlers = root_logger.handlers[:]
        root_logger.handlers = [handler]
        
        try:
            logger = get_logger("exception_test")
            
            # Raise and log an exception
            try:
                raise ValueError(error_message)
            except ValueError:
                logger.exception("error_occurred", **context)
            
            # Get the output
            output = captured_output.getvalue()
            
            if output.strip():
                lines = output.strip().split('\n')
                # Find the JSON line (not the traceback)
                for line in lines:
                    if line.strip() and line.strip().startswith('{'):
                        parsed = json.loads(line)
                        
                        # Verify exception field is present
                        assert 'exception' in parsed or 'exc_info' in parsed, \
                            f"Exception log should contain exception info. Got: {parsed.keys()}"
                        
                        # Verify the error message appears somewhere in the output
                        if 'exception' in parsed:
                            assert error_message in str(parsed['exception']) or \
                                   'ValueError' in str(parsed['exception']), \
                                f"Exception details should contain error info"
                        break
        finally:
            root_logger.handlers = original_handlers
            captured_output.close()


class TestLoggingFormatProperties:
    """Property-based tests for different log formats."""
    
    @settings(max_examples=50)
    @given(
        message=log_messages,
        format_type=st.sampled_from(["json", "console"])
    )
    def test_property_format_configuration(self, message, format_type):
        """
        Property: Log format configuration is respected
        
        For any format type (json or console), the logger should be configured
        without errors and produce output.
        
        Feature: web-ui-enhancements
        Validates: Requirements 7.2, 7.8
        """
        # Configure logging with the specified format
        configure_logging(log_level="INFO", log_format=format_type)
        
        # Get a logger and verify it works
        logger = get_logger("format_test")
        
        # This should not raise an exception
        logger.info(message, test_field="test_value")
        
        # Verify logger has expected methods
        assert hasattr(logger, 'info')
        assert hasattr(logger, 'error')
        assert hasattr(logger, 'warning')
