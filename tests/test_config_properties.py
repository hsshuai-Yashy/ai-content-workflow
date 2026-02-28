"""Property-based tests for configuration management.

Tests universal properties about configuration validation and loading.
Feature: web-ui-enhancements
"""

import pytest
from hypothesis import given, strategies as st, assume
from pydantic import ValidationError as PydanticValidationError
from src.web.config import Settings


# Strategy for valid log levels
valid_log_levels = st.sampled_from(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])

# Strategy for valid log formats
valid_log_formats = st.sampled_from(["json", "console"])

# Strategy for valid AI providers
valid_ai_providers = st.sampled_from(["claude", "openai", "qwen", "mock"])

# Strategy for valid ports (1-65535)
valid_ports = st.integers(min_value=1, max_value=65535)

# Strategy for valid retry attempts (1-10)
valid_retry_attempts = st.integers(min_value=1, max_value=10)

# Strategy for valid retry wait times (1-300 seconds)
valid_retry_wait = st.integers(min_value=1, max_value=300)

# Strategy for valid retry multipliers (1.0-10.0)
valid_retry_multipliers = st.floats(min_value=1.0, max_value=10.0)

# Strategy for valid CORS origins
valid_cors_origin = st.one_of(
    st.just("*"),
    st.builds(
        lambda protocol, domain, port: f"{protocol}://{domain}:{port}",
        protocol=st.sampled_from(["http", "https"]),
        domain=st.text(
            alphabet=st.characters(whitelist_categories=("Ll", "Nd"), whitelist_characters="-"),
            min_size=1,
            max_size=20
        ).filter(lambda x: x and not x.startswith("-") and not x.endswith("-")),
        port=st.integers(min_value=1, max_value=65535)
    )
)

# Strategy for non-empty strings (for data_dir)
non_empty_strings = st.text(min_size=1, max_size=100).filter(lambda x: x.strip() != "")


class TestConfigurationValidationProperty:
    """Property-based tests for configuration validation.
    
    Feature: web-ui-enhancements, Property 31: Configuration validation on startup
    Validates: Requirements 14.8
    
    Property 31: Configuration validation on startup
    For any invalid configuration value, the system should fail to start and produce
    an error message identifying the invalid configuration.
    """
    
    @given(
        log_level=valid_log_levels,
        log_format=valid_log_formats,
        ai_provider=valid_ai_providers,
        web_port=valid_ports,
        retry_max_attempts=valid_retry_attempts,
        retry_max_wait=valid_retry_wait,
        retry_multiplier=valid_retry_multipliers,
        data_dir=non_empty_strings
    )
    def test_valid_configuration_always_succeeds(
        self,
        log_level,
        log_format,
        ai_provider,
        web_port,
        retry_max_attempts,
        retry_max_wait,
        retry_multiplier,
        data_dir
    ):
        """Property: Valid configuration values always create a Settings instance successfully.
        
        For any combination of valid configuration values, Settings creation should succeed.
        """
        # Create settings with valid values
        settings = Settings(
            log_level=log_level,
            log_format=log_format,
            ai_provider=ai_provider,
            web_port=web_port,
            retry_max_attempts=retry_max_attempts,
            retry_max_wait=retry_max_wait,
            retry_multiplier=retry_multiplier,
            data_dir=data_dir
        )
        
        # Verify settings were created successfully
        assert settings is not None
        assert isinstance(settings, Settings)
        
        # Verify values are normalized correctly
        assert settings.log_level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        assert settings.log_format in ["json", "console"]
        assert settings.ai_provider in ["claude", "openai", "qwen", "mock"]
        assert 1 <= settings.web_port <= 65535
        assert 1 <= settings.retry_max_attempts <= 10
        assert 1 <= settings.retry_max_wait <= 300
        assert 1.0 <= settings.retry_multiplier <= 10.0
        assert settings.data_dir.strip() != ""
    
    @given(log_level=st.text(min_size=1, max_size=20))
    def test_invalid_log_level_always_fails(self, log_level):
        """Property: Invalid log levels always raise ValidationError with field identification.
        
        For any log level that is not in the valid set, Settings creation should fail
        with a clear error message identifying the log_level field.
        """
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        assume(log_level.upper() not in valid_levels)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(log_level=log_level)
        
        # Verify error identifies the field
        errors = exc_info.value.errors()
        assert any("log_level" in str(error["loc"]) for error in errors)
        
        # Verify error message is informative
        error_messages = [error["msg"] for error in errors]
        assert any("must be one of" in msg for msg in error_messages)
    
    @given(log_format=st.text(min_size=1, max_size=20))
    def test_invalid_log_format_always_fails(self, log_format):
        """Property: Invalid log formats always raise ValidationError with field identification."""
        valid_formats = ["json", "console"]
        assume(log_format.lower() not in valid_formats)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(log_format=log_format)
        
        errors = exc_info.value.errors()
        assert any("log_format" in str(error["loc"]) for error in errors)
        assert any("must be one of" in error["msg"] for error in errors)
    
    @given(ai_provider=st.text(min_size=1, max_size=20))
    def test_invalid_ai_provider_always_fails(self, ai_provider):
        """Property: Invalid AI providers always raise ValidationError with field identification."""
        valid_providers = ["claude", "openai", "qwen", "mock"]
        assume(ai_provider.lower() not in valid_providers)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(ai_provider=ai_provider)
        
        errors = exc_info.value.errors()
        assert any("ai_provider" in str(error["loc"]) for error in errors)
        assert any("must be one of" in error["msg"] for error in errors)
    
    @given(web_port=st.integers())
    def test_invalid_port_always_fails(self, web_port):
        """Property: Ports outside valid range (1-65535) always raise ValidationError."""
        assume(web_port < 1 or web_port > 65535)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(web_port=web_port)
        
        errors = exc_info.value.errors()
        assert any("web_port" in str(error["loc"]) for error in errors)
    
    @given(retry_max_attempts=st.integers())
    def test_invalid_retry_attempts_always_fails(self, retry_max_attempts):
        """Property: Retry attempts outside valid range (1-10) always raise ValidationError."""
        assume(retry_max_attempts < 1 or retry_max_attempts > 10)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_max_attempts=retry_max_attempts)
        
        errors = exc_info.value.errors()
        assert any("retry_max_attempts" in str(error["loc"]) for error in errors)
    
    @given(retry_max_wait=st.integers())
    def test_invalid_retry_wait_always_fails(self, retry_max_wait):
        """Property: Retry wait times outside valid range (1-300) always raise ValidationError."""
        assume(retry_max_wait < 1 or retry_max_wait > 300)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_max_wait=retry_max_wait)
        
        errors = exc_info.value.errors()
        assert any("retry_max_wait" in str(error["loc"]) for error in errors)
    
    @given(retry_multiplier=st.floats(allow_nan=False, allow_infinity=False))
    def test_invalid_retry_multiplier_always_fails(self, retry_multiplier):
        """Property: Retry multipliers outside valid range (1.0-10.0) always raise ValidationError."""
        assume(retry_multiplier < 1.0 or retry_multiplier > 10.0)
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_multiplier=retry_multiplier)
        
        errors = exc_info.value.errors()
        assert any("retry_multiplier" in str(error["loc"]) for error in errors)
    
    @given(
        data_dir=st.one_of(
            st.just(""),
            st.just("   "),
            st.just("\t"),
            st.just("\n"),
            st.text(alphabet=st.characters(whitelist_categories=("Zs",)), min_size=1, max_size=10)
        )
    )
    def test_empty_data_dir_always_fails(self, data_dir):
        """Property: Empty or whitespace-only data_dir always raises ValidationError."""
        assume(data_dir.strip() == "")
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(data_dir=data_dir)
        
        errors = exc_info.value.errors()
        assert any("data_dir" in str(error["loc"]) for error in errors)
        assert any("cannot be empty" in error["msg"] for error in errors)
    
    @given(cors_origin=st.text(min_size=1, max_size=50))
    def test_invalid_cors_origin_format_always_fails(self, cors_origin):
        """Property: CORS origins without http:// or https:// prefix always raise ValidationError."""
        # Exclude wildcard and valid URLs
        assume(cors_origin != "*")
        assume(not cors_origin.startswith("http://"))
        assume(not cors_origin.startswith("https://"))
        
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(cors_origins=[cors_origin])
        
        errors = exc_info.value.errors()
        assert any("cors_origins" in str(error["loc"]) for error in errors)
        assert any("must start with http://" in error["msg"] for error in errors)
    
    def test_empty_cors_origins_list_always_fails(self):
        """Property: Empty CORS origins list always raises ValidationError."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(cors_origins=[])
        
        errors = exc_info.value.errors()
        assert any("cors_origins" in str(error["loc"]) for error in errors)
        assert any("cannot be empty" in error["msg"] for error in errors)
    
    @given(
        cors_origins=st.lists(valid_cors_origin, min_size=1, max_size=5)
    )
    def test_valid_cors_origins_always_succeed(self, cors_origins):
        """Property: Valid CORS origins always create Settings successfully."""
        settings = Settings(cors_origins=cors_origins)
        
        assert settings is not None
        assert len(settings.cors_origins) == len(cors_origins)
        
        # Verify all origins are valid
        for origin in settings.cors_origins:
            assert origin == "*" or origin.startswith("http://") or origin.startswith("https://")


class TestConfigurationNormalizationProperty:
    """Property-based tests for configuration value normalization.
    
    Tests that configuration values are normalized consistently.
    """
    
    @given(log_level=valid_log_levels)
    def test_log_level_normalization_is_idempotent(self, log_level):
        """Property: Log level normalization is idempotent (uppercase).
        
        For any valid log level, normalizing it twice produces the same result.
        """
        settings1 = Settings(log_level=log_level)
        settings2 = Settings(log_level=settings1.log_level)
        
        assert settings1.log_level == settings2.log_level
        assert settings1.log_level == log_level.upper()
    
    @given(log_format=valid_log_formats)
    def test_log_format_normalization_is_idempotent(self, log_format):
        """Property: Log format normalization is idempotent (lowercase)."""
        settings1 = Settings(log_format=log_format)
        settings2 = Settings(log_format=settings1.log_format)
        
        assert settings1.log_format == settings2.log_format
        assert settings1.log_format == log_format.lower()
    
    @given(ai_provider=valid_ai_providers)
    def test_ai_provider_normalization_is_idempotent(self, ai_provider):
        """Property: AI provider normalization is idempotent (lowercase)."""
        settings1 = Settings(ai_provider=ai_provider)
        settings2 = Settings(ai_provider=settings1.ai_provider)
        
        assert settings1.ai_provider == settings2.ai_provider
        assert settings1.ai_provider == ai_provider.lower()
    
    @given(
        log_level=st.sampled_from([
            "debug", "DEBUG", "Debug",
            "info", "INFO", "Info",
            "warning", "WARNING", "Warning",
            "error", "ERROR", "Error",
            "critical", "CRITICAL", "Critical"
        ])
    )
    def test_log_level_case_insensitive(self, log_level):
        """Property: Log level validation is case-insensitive."""
        settings = Settings(log_level=log_level)
        
        # Should always be normalized to uppercase
        assert settings.log_level == log_level.upper()
        assert settings.log_level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    
    @given(
        log_format=st.sampled_from([
            "json", "JSON", "Json",
            "console", "CONSOLE", "Console"
        ])
    )
    def test_log_format_case_insensitive(self, log_format):
        """Property: Log format validation is case-insensitive."""
        settings = Settings(log_format=log_format)
        
        # Should always be normalized to lowercase
        assert settings.log_format == log_format.lower()
        assert settings.log_format in ["json", "console"]
    
    @given(
        ai_provider=st.sampled_from([
            "claude", "CLAUDE", "Claude",
            "openai", "OPENAI", "OpenAI",
            "qwen", "QWEN", "Qwen",
            "mock", "MOCK", "Mock"
        ])
    )
    def test_ai_provider_case_insensitive(self, ai_provider):
        """Property: AI provider validation is case-insensitive."""
        settings = Settings(ai_provider=ai_provider)
        
        # Should always be normalized to lowercase
        assert settings.ai_provider == ai_provider.lower()
        assert settings.ai_provider in ["claude", "openai", "qwen", "mock"]
