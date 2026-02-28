"""
Retry mechanism using tenacity library.

This module provides retry decorators with exponential backoff for handling
transient errors in AI provider and storage operations.
"""

import logging
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
    after_log
)
import structlog
from src.exceptions import NetworkError, AIProviderError, StorageError


logger = structlog.get_logger(__name__)


def create_retry_decorator(
    max_attempts: int = 3,
    max_wait: int = 10,
    multiplier: float = 2.0,
    exception_types: tuple = (NetworkError, AIProviderError, StorageError)
):
    """
    Create a retry decorator with specified configuration.
    
    This factory function creates a retry decorator that will automatically retry
    operations that fail with transient errors, using exponential backoff between
    attempts.
    
    Args:
        max_attempts: Maximum number of retry attempts (default: 3)
        max_wait: Maximum wait time in seconds between retries (default: 10)
        multiplier: Exponential backoff multiplier (default: 2.0)
        exception_types: Tuple of exception types to retry on (default: transient errors)
    
    Returns:
        A tenacity retry decorator configured with the specified parameters
    
    Example:
        >>> @create_retry_decorator(max_attempts=5, max_wait=20)
        ... def my_operation():
        ...     # operation that might fail transiently
        ...     pass
    
    Requirements:
        - 9.1: Use tenacity library for retry logic
        - 9.2: Retry AI provider operations up to 3 times on transient errors
        - 9.3: Retry storage operations up to 3 times on transient errors
        - 9.4: Use exponential backoff between retry attempts
        - 9.5: Log each retry attempt with the attempt number
    """
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=multiplier, max=max_wait),
        retry=retry_if_exception_type(exception_types),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        after=after_log(logger, logging.INFO),
        reraise=True
    )


# Default retry decorator for transient errors
# This decorator retries operations up to 3 times with exponential backoff
# for NetworkError, AIProviderError, and StorageError exceptions
retry_on_transient_error = create_retry_decorator()
