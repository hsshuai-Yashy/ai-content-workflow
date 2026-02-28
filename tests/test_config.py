"""Unit tests for configuration management.

Tests configuration defaults, validation, and loading from environment.
Requirements: 14.1, 14.2, 14.3, 14.4, 14.5, 14.6, 14.7, 14.8
"""

import pytest
import os
from pydantic import ValidationError as PydanticValidationError
from src.web.config import Settings, load_settings


class TestConfigurationDefaults:
    """Test that all configuration values have sensible defaults.
    
    Requirement 14.7: The system SHALL provide sensible defaults for all configuration values
    """
    
    def test_server_defaults(self):
        """Test server configuration defaults."""
        settings = Settings()
        assert settings.web_host == "0.0.0.0"
        assert settings.web_port == 8000
    
    def test_cors_defaults(self):
        """Test CORS configuration defaults."""
        settings = Settings()
        assert settings.cors_origins == ["http://localhost:3000", "http://localhost:8000"]
        assert len(settings.cors_origins) == 2
    
    def test_logging_defaults(self):
        """Test logging configuration defaults."""
        settings = Settings()
        assert settings.log_level == "INFO"
        assert settings.log_format == "json"
    
    def test_retry_defaults(self):
        """Test retry configuration defaults."""
        settings = Settings()
        assert settings.retry_max_attempts == 3
        assert settings.retry_max_wait == 10
        assert settings.retry_multiplier == 2.0
    
    def test_performance_defaults(self):
        """Test performance monitoring defaults."""
        settings = Settings()
        assert settings.slow_operation_threshold == 5.0
    
    def test_application_defaults(self):
        """Test application configuration defaults."""
        settings = Settings()
        assert settings.data_dir == "./data"
        assert settings.ai_provider == "mock"
        assert settings.anthropic_api_key == ""
        assert settings.openai_api_key == ""
        assert settings.dashscope_api_key == ""
        assert settings.qwen_model == "qwen-plus"
        assert settings.qwen_base_url == "https://dashscope.aliyuncs.com/compatible-mode/v1"


class TestConfigurationValidation:
    """Test configuration value validation.
    
    Requirement 14.8: The system SHALL validate configuration values on startup
    and fail fast with clear errors
    """
    
    def test_invalid_log_level(self):
        """Test that invalid log level raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(log_level="INVALID")
        
        errors = exc_info.value.errors()
        assert any("log_level" in str(error["loc"]) for error in errors)
        assert any("must be one of" in error["msg"] for error in errors)
    
    def test_valid_log_levels(self):
        """Test that all valid log levels are accepted."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        for level in valid_levels:
            settings = Settings(log_level=level)
            assert settings.log_level == level
        
        # Test case insensitivity
        settings = Settings(log_level="info")
        assert settings.log_level == "INFO"
    
    def test_invalid_log_format(self):
        """Test that invalid log format raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(log_format="xml")
        
        errors = exc_info.value.errors()
        assert any("log_format" in str(error["loc"]) for error in errors)
        assert any("must be one of" in error["msg"] for error in errors)
    
    def test_valid_log_formats(self):
        """Test that valid log formats are accepted."""
        for fmt in ["json", "console"]:
            settings = Settings(log_format=fmt)
            assert settings.log_format == fmt
        
        # Test case insensitivity
        settings = Settings(log_format="JSON")
        assert settings.log_format == "json"
    
    def test_invalid_ai_provider(self):
        """Test that invalid AI provider raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(ai_provider="invalid_provider")
        
        errors = exc_info.value.errors()
        assert any("ai_provider" in str(error["loc"]) for error in errors)
        assert any("must be one of" in error["msg"] for error in errors)
    
    def test_valid_ai_providers(self):
        """Test that all valid AI providers are accepted."""
        valid_providers = ["claude", "openai", "qwen", "mock"]
        for provider in valid_providers:
            settings = Settings(ai_provider=provider)
            assert settings.ai_provider == provider
        
        # Test case insensitivity
        settings = Settings(ai_provider="CLAUDE")
        assert settings.ai_provider == "claude"
    
    def test_invalid_port_too_low(self):
        """Test that port below 1 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(web_port=0)
        
        errors = exc_info.value.errors()
        assert any("web_port" in str(error["loc"]) for error in errors)
    
    def test_invalid_port_too_high(self):
        """Test that port above 65535 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(web_port=65536)
        
        errors = exc_info.value.errors()
        assert any("web_port" in str(error["loc"]) for error in errors)
    
    def test_valid_port_range(self):
        """Test that valid ports are accepted."""
        settings = Settings(web_port=1)
        assert settings.web_port == 1
        
        settings = Settings(web_port=65535)
        assert settings.web_port == 65535
        
        settings = Settings(web_port=8080)
        assert settings.web_port == 8080
    
    def test_invalid_retry_attempts_too_low(self):
        """Test that retry attempts below 1 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_max_attempts=0)
        
        errors = exc_info.value.errors()
        assert any("retry_max_attempts" in str(error["loc"]) for error in errors)
    
    def test_invalid_retry_attempts_too_high(self):
        """Test that retry attempts above 10 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_max_attempts=11)
        
        errors = exc_info.value.errors()
        assert any("retry_max_attempts" in str(error["loc"]) for error in errors)
    
    def test_valid_retry_attempts_range(self):
        """Test that valid retry attempts are accepted."""
        settings = Settings(retry_max_attempts=1)
        assert settings.retry_max_attempts == 1
        
        settings = Settings(retry_max_attempts=10)
        assert settings.retry_max_attempts == 10
    
    def test_invalid_retry_wait_too_low(self):
        """Test that retry wait below 1 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_max_wait=0)
        
        errors = exc_info.value.errors()
        assert any("retry_max_wait" in str(error["loc"]) for error in errors)
    
    def test_invalid_retry_wait_too_high(self):
        """Test that retry wait above 300 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_max_wait=301)
        
        errors = exc_info.value.errors()
        assert any("retry_max_wait" in str(error["loc"]) for error in errors)
    
    def test_valid_retry_wait_range(self):
        """Test that valid retry wait times are accepted."""
        settings = Settings(retry_max_wait=1)
        assert settings.retry_max_wait == 1
        
        settings = Settings(retry_max_wait=300)
        assert settings.retry_max_wait == 300
    
    def test_invalid_retry_multiplier_too_low(self):
        """Test that retry multiplier below 1.0 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_multiplier=0.5)
        
        errors = exc_info.value.errors()
        assert any("retry_multiplier" in str(error["loc"]) for error in errors)
    
    def test_invalid_retry_multiplier_too_high(self):
        """Test that retry multiplier above 10.0 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(retry_multiplier=11.0)
        
        errors = exc_info.value.errors()
        assert any("retry_multiplier" in str(error["loc"]) for error in errors)
    
    def test_valid_retry_multiplier_range(self):
        """Test that valid retry multipliers are accepted."""
        settings = Settings(retry_multiplier=1.0)
        assert settings.retry_multiplier == 1.0
        
        settings = Settings(retry_multiplier=10.0)
        assert settings.retry_multiplier == 10.0
    
    def test_empty_cors_origins(self):
        """Test that empty CORS origins raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(cors_origins=[])
        
        errors = exc_info.value.errors()
        assert any("cors_origins" in str(error["loc"]) for error in errors)
        assert any("cannot be empty" in error["msg"] for error in errors)
    
    def test_invalid_cors_origin_format(self):
        """Test that invalid CORS origin format raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(cors_origins=["invalid-url"])
        
        errors = exc_info.value.errors()
        assert any("cors_origins" in str(error["loc"]) for error in errors)
        assert any("must start with http://" in error["msg"] for error in errors)
    
    def test_valid_cors_origins(self):
        """Test that valid CORS origins are accepted."""
        settings = Settings(cors_origins=["http://localhost:3000"])
        assert settings.cors_origins == ["http://localhost:3000"]
        
        settings = Settings(cors_origins=["https://example.com"])
        assert settings.cors_origins == ["https://example.com"]
        
        settings = Settings(cors_origins=["*"])
        assert settings.cors_origins == ["*"]
        
        settings = Settings(cors_origins=["http://localhost:3000", "https://example.com"])
        assert len(settings.cors_origins) == 2
    
    def test_empty_data_dir(self):
        """Test that empty data_dir raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(data_dir="")
        
        errors = exc_info.value.errors()
        assert any("data_dir" in str(error["loc"]) for error in errors)
        assert any("cannot be empty" in error["msg"] for error in errors)
    
    def test_whitespace_data_dir(self):
        """Test that whitespace-only data_dir raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(data_dir="   ")
        
        errors = exc_info.value.errors()
        assert any("data_dir" in str(error["loc"]) for error in errors)
        assert any("cannot be empty" in error["msg"] for error in errors)
    
    def test_invalid_slow_operation_threshold(self):
        """Test that slow operation threshold below 0.1 raises validation error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(slow_operation_threshold=0.05)
        
        errors = exc_info.value.errors()
        assert any("slow_operation_threshold" in str(error["loc"]) for error in errors)


class TestConfigurationLoading:
    """Test configuration loading from environment variables.
    
    Requirements: 14.1, 14.2, 14.3, 14.4, 14.5, 14.6
    """
    
    def test_load_from_environment(self, monkeypatch):
        """Test loading configuration from environment variables."""
        # Set environment variables
        monkeypatch.setenv("WEB_HOST", "127.0.0.1")
        monkeypatch.setenv("WEB_PORT", "9000")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("RETRY_MAX_ATTEMPTS", "5")
        
        settings = Settings()
        
        assert settings.web_host == "127.0.0.1"
        assert settings.web_port == 9000
        assert settings.log_level == "DEBUG"
        assert settings.retry_max_attempts == 5
    
    def test_case_insensitive_env_vars(self, monkeypatch):
        """Test that environment variables are case insensitive."""
        monkeypatch.setenv("web_host", "192.168.1.1")
        monkeypatch.setenv("WEB_PORT", "7000")
        
        settings = Settings()
        
        assert settings.web_host == "192.168.1.1"
        assert settings.web_port == 7000
    
    def test_cors_origins_from_env(self, monkeypatch):
        """Test loading CORS origins from environment."""
        # Pydantic-settings expects JSON array for list fields
        monkeypatch.setenv("CORS_ORIGINS", '["http://example.com", "https://test.com"]')
        
        settings = Settings()
        
        assert "http://example.com" in settings.cors_origins
        assert "https://test.com" in settings.cors_origins
    
    def test_load_settings_function(self):
        """Test the load_settings function."""
        settings = load_settings()
        
        assert isinstance(settings, Settings)
        assert settings.web_host is not None
        assert settings.web_port > 0


class TestConfigurationErrorMessages:
    """Test that configuration errors provide clear messages.
    
    Requirement 14.8: Fail fast with clear errors
    """
    
    def test_validation_error_includes_field_name(self):
        """Test that validation errors include the field name."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(log_level="INVALID")
        
        error_str = str(exc_info.value)
        assert "log_level" in error_str
    
    def test_validation_error_includes_reason(self):
        """Test that validation errors include the reason."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(web_port=0)
        
        error_str = str(exc_info.value)
        # Should mention the constraint
        assert "greater than or equal to" in error_str or "ge=" in error_str
    
    def test_multiple_validation_errors(self):
        """Test that multiple validation errors are reported together."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Settings(
                log_level="INVALID",
                web_port=0,
                ai_provider="unknown"
            )
        
        errors = exc_info.value.errors()
        # Should have errors for all three fields
        assert len(errors) >= 3
        
        error_fields = [str(error["loc"]) for error in errors]
        assert any("log_level" in field for field in error_fields)
        assert any("web_port" in field for field in error_fields)
        assert any("ai_provider" in field for field in error_fields)
