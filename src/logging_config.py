"""
Structured logging configuration using structlog.

This module provides centralized logging configuration for the application,
supporting both JSON and console output formats with comprehensive processors
for timestamps, log levels, logger names, and exception formatting.
"""

import structlog
import logging
import sys
from typing import Any


def configure_logging(log_level: str = "INFO", log_format: str = "json") -> None:
    """
    Configure structured logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_format: Output format - "json" for JSON format or "console" for human-readable format
    
    Requirements:
        - 7.1: Use structlog for all logging operations
        - 7.2: Output logs in JSON format
        - 7.3: Include timestamp, log level, and message for each log entry
        - 7.8: Support configurable log levels through environment variables
    """
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper(), logging.INFO),
    )
    
    # Processors for structlog
    processors = [
        # Merge in context variables
        structlog.contextvars.merge_contextvars,
        # Add log level to the event dict
        structlog.stdlib.add_log_level,
        # Add logger name to the event dict
        structlog.stdlib.add_logger_name,
        # Add timestamp in ISO format (Requirement 7.3)
        structlog.processors.TimeStamper(fmt="iso"),
        # Add stack info if available
        structlog.processors.StackInfoRenderer(),
        # Format exception info (Requirement 7.7)
        structlog.processors.format_exc_info,
    ]
    
    # Add appropriate renderer based on format
    if log_format == "json":
        # JSON renderer for structured logging (Requirement 7.2)
        processors.append(structlog.processors.JSONRenderer())
    else:
        # Console renderer for human-readable output
        processors.append(structlog.dev.ConsoleRenderer())
    
    # Configure structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = None) -> Any:
    """
    Get a structured logger instance.
    
    Args:
        name: Optional logger name. If not provided, uses the calling module's name.
    
    Returns:
        A structlog logger instance that can be used for logging with structured context.
    
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("operation_completed", duration_ms=123, user_id="abc")
    
    Requirements:
        - 7.1: Use structlog for all logging operations
    """
    return structlog.get_logger(name)
