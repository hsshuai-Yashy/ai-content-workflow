"""Configuration management for the web interface using Pydantic Settings.

This module provides centralized configuration management with:
- Environment variable loading
- .env file support
- Type validation
- Default values
- Configuration validation on startup

Requirements: 14.1, 14.2, 14.3, 14.4, 14.5, 14.6, 14.7, 14.8
"""

from pydantic import Field, field_validator, ValidationError as PydanticValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file.
    
    All configuration values can be set via environment variables or in a .env file.
    The system provides sensible defaults for all values and validates them on startup.
    
    Attributes:
        web_host: Server bind address (default: "0.0.0.0")
        web_port: Server port (default: 8000)
        cors_origins: List of allowed CORS origins (default: ["http://localhost:3000", "http://localhost:8000"])
        log_level: Logging verbosity level (default: "INFO")
        log_format: Log output format - "json" or "console" (default: "json")
        retry_max_attempts: Maximum number of retry attempts (default: 3)
        retry_max_wait: Maximum wait time between retries in seconds (default: 10)
        retry_multiplier: Exponential backoff multiplier (default: 2.0)
        slow_operation_threshold: Threshold in seconds for performance warnings (default: 5.0)
        data_dir: Directory for data storage (default: "./data")
        ai_provider: AI provider to use - "claude", "openai", "qwen", or "mock" (default: "mock")
        anthropic_api_key: Anthropic/Claude API key (default: "")
        openai_api_key: OpenAI API key (default: "")
        dashscope_api_key: Alibaba DashScope/Qwen API key (default: "")
        qwen_model: Qwen model name (default: "qwen-plus")
        qwen_base_url: Qwen API base URL (default: "https://dashscope.aliyuncs.com/compatible-mode/v1")
    """
    
    # Server configuration (Requirements 14.1, 14.2)
    web_host: str = Field(
        default="0.0.0.0",
        description="Server bind address"
    )
    web_port: int = Field(
        default=8000,
        ge=1,
        le=65535,
        description="Server port (1-65535)"
    )
    
    # CORS configuration (Requirement 14.6)
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        description="List of allowed CORS origins"
    )
    
    # Logging configuration (Requirement 14.3)
    log_level: str = Field(
        default="INFO",
        description="Logging verbosity level"
    )
    log_format: str = Field(
        default="json",
        description="Log output format: json or console"
    )
    
    # Retry configuration (Requirements 14.4, 14.5)
    retry_max_attempts: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maximum number of retry attempts (1-10)"
    )
    retry_max_wait: int = Field(
        default=10,
        ge=1,
        le=300,
        description="Maximum wait time between retries in seconds (1-300)"
    )
    retry_multiplier: float = Field(
        default=2.0,
        ge=1.0,
        le=10.0,
        description="Exponential backoff multiplier (1.0-10.0)"
    )
    
    # Performance thresholds
    slow_operation_threshold: float = Field(
        default=5.0,
        ge=0.1,
        description="Threshold in seconds for performance warnings"
    )
    
    # Existing application settings
    data_dir: str = Field(
        default="./data",
        description="Directory for data storage"
    )
    ai_provider: str = Field(
        default="mock",
        description="AI provider: claude, openai, qwen, or mock"
    )
    anthropic_api_key: str = Field(
        default="",
        description="Anthropic/Claude API key"
    )
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key"
    )
    dashscope_api_key: str = Field(
        default="",
        description="Alibaba DashScope/Qwen API key"
    )
    qwen_model: str = Field(
        default="qwen-plus",
        description="Qwen model name"
    )
    qwen_base_url: str = Field(
        default="https://dashscope.aliyuncs.com/compatible-mode/v1",
        description="Qwen API base URL"
    )
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate that log_level is a valid logging level.
        
        Args:
            v: The log level string to validate
            
        Returns:
            The validated log level in uppercase
            
        Raises:
            ValueError: If the log level is not valid
        """
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(
                f"log_level must be one of {valid_levels}, got '{v}'"
            )
        return v_upper
    
    @field_validator("log_format")
    @classmethod
    def validate_log_format(cls, v: str) -> str:
        """Validate that log_format is either 'json' or 'console'.
        
        Args:
            v: The log format string to validate
            
        Returns:
            The validated log format in lowercase
            
        Raises:
            ValueError: If the log format is not valid
        """
        valid_formats = ["json", "console"]
        v_lower = v.lower()
        if v_lower not in valid_formats:
            raise ValueError(
                f"log_format must be one of {valid_formats}, got '{v}'"
            )
        return v_lower
    
    @field_validator("ai_provider")
    @classmethod
    def validate_ai_provider(cls, v: str) -> str:
        """Validate that ai_provider is a supported provider.
        
        Args:
            v: The AI provider string to validate
            
        Returns:
            The validated AI provider in lowercase
            
        Raises:
            ValueError: If the AI provider is not supported
        """
        valid_providers = ["claude", "openai", "qwen", "mock"]
        v_lower = v.lower()
        if v_lower not in valid_providers:
            raise ValueError(
                f"ai_provider must be one of {valid_providers}, got '{v}'"
            )
        return v_lower
    
    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, v: List[str]) -> List[str]:
        """Validate that CORS origins are valid URLs or wildcards.
        
        Args:
            v: The list of CORS origins to validate
            
        Returns:
            The validated list of CORS origins
            
        Raises:
            ValueError: If any origin is invalid
        """
        if not v:
            raise ValueError("cors_origins cannot be empty")
        
        for origin in v:
            if origin == "*":
                continue
            if not (origin.startswith("http://") or origin.startswith("https://")):
                raise ValueError(
                    f"CORS origin must start with http:// or https://, got '{origin}'"
                )
        return v
    
    @field_validator("data_dir")
    @classmethod
    def validate_data_dir(cls, v: str) -> str:
        """Validate that data_dir is a valid path.
        
        Args:
            v: The data directory path to validate
            
        Returns:
            The validated data directory path
            
        Raises:
            ValueError: If the path is invalid
        """
        if not v or v.strip() == "":
            raise ValueError("data_dir cannot be empty")
        return v


def load_settings() -> Settings:
    """Load and validate application settings.
    
    This function loads settings from environment variables and .env file,
    validates all configuration values, and fails fast with clear error
    messages if any configuration is invalid.
    
    Returns:
        Settings: Validated settings instance
        
    Raises:
        SystemExit: If configuration validation fails (Requirement 14.8)
    """
    try:
        settings = Settings()
        return settings
    except PydanticValidationError as e:
        # Format validation errors in a user-friendly way
        error_messages = []
        for error in e.errors():
            field = ".".join(str(loc) for loc in error["loc"])
            message = error["msg"]
            error_messages.append(f"  - {field}: {message}")
        
        print("Configuration validation failed:")
        print("\n".join(error_messages))
        print("\nPlease check your environment variables or .env file.")
        raise SystemExit(1) from e
    except Exception as e:
        print(f"Failed to load configuration: {e}")
        print("Please check your environment variables or .env file.")
        raise SystemExit(1) from e


# Singleton instance for easy access
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the singleton settings instance.
    
    This function returns a cached settings instance, loading it on first call.
    Subsequent calls return the same instance.
    
    Returns:
        Settings: The application settings
    """
    global _settings
    if _settings is None:
        _settings = load_settings()
    return _settings
