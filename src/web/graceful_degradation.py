"""
Graceful degradation utilities for non-critical subsystem failures.

This module provides utilities to handle failures in non-critical subsystems
(logging, monitoring, WebSocket) without cascading to the primary operation.

Requirements: 10.1, 10.2, 10.3, 10.4, 10.5
"""

from typing import Callable, Any, Optional
from functools import wraps
import sys


def safe_log(logger_func: Callable, *args, **kwargs) -> None:
    """
    Safely execute a logging call, continuing on failure.
    
    If logging fails, the error is printed to stderr and execution continues.
    This ensures that logging failures don't cascade to the primary operation.
    
    Args:
        logger_func: The logger function to call (e.g., logger.info, logger.error)
        *args: Positional arguments to pass to the logger function
        **kwargs: Keyword arguments to pass to the logger function
    
    Requirements:
        - 10.3: When logging fails, the system shall continue processing requests
        - 10.5: Log degraded operation modes
    """
    try:
        logger_func(*args, **kwargs)
    except Exception as e:
        # Logging failed - print to stderr and continue
        try:
            print(
                f"WARNING: Logging subsystem failed: {e}. Operation continuing in degraded mode.",
                file=sys.stderr
            )
        except Exception:
            # Even stderr failed, but we continue anyway
            pass


def safe_monitor(monitor_func: Callable, *args, **kwargs) -> Optional[Any]:
    """
    Safely execute a monitoring call, continuing on failure.
    
    If monitoring fails, the error is logged (if possible) and execution continues.
    This ensures that monitoring failures don't cascade to the primary operation.
    
    Args:
        monitor_func: The monitoring function to call
        *args: Positional arguments to pass to the monitoring function
        **kwargs: Keyword arguments to pass to the monitoring function
    
    Returns:
        The result of the monitoring function, or None if it failed
    
    Requirements:
        - 10.4: When performance monitoring fails, the system shall continue normal operations
        - 10.5: Log degraded operation modes
    """
    try:
        return monitor_func(*args, **kwargs)
    except Exception as e:
        # Monitoring failed - log if possible and continue
        try:
            print(
                f"WARNING: Monitoring subsystem failed: {e}. Operation continuing in degraded mode.",
                file=sys.stderr
            )
        except Exception:
            # Even stderr failed, but we continue anyway
            pass
        return None


async def safe_websocket_send(ws_manager, client_id: str, send_func: Callable, *args, **kwargs) -> bool:
    """
    Safely send a WebSocket message, continuing on failure.
    
    If WebSocket send fails, the error is logged and execution continues.
    This ensures that WebSocket failures don't cascade to the primary operation.
    
    Args:
        ws_manager: The WebSocket manager instance
        client_id: The client ID to send to
        send_func: The WebSocket send function to call (e.g., ws_manager.send_progress)
        *args: Positional arguments to pass to the send function
        **kwargs: Keyword arguments to pass to the send function
    
    Returns:
        True if send succeeded, False if it failed
    
    Requirements:
        - 10.1: When WebSocket connection fails, fall back to polling for updates
        - 10.2: When real-time preview fails, still allow content generation to complete
        - 10.5: Log degraded operation modes
    """
    try:
        await send_func(client_id, *args, **kwargs)
        return True
    except Exception as e:
        # WebSocket send failed - log and continue
        try:
            # Try to log the degraded mode
            from src.logging_config import get_logger
            logger = get_logger(__name__)
            logger.warning(
                "degraded_operation_mode",
                subsystem="websocket",
                client_id=client_id,
                reason=str(e),
                message="WebSocket send failed, operation continuing without real-time updates"
            )
        except Exception:
            # Logging also failed, print to stderr
            try:
                print(
                    f"WARNING: WebSocket send failed for client {client_id}: {e}. "
                    f"Operation continuing without real-time updates.",
                    file=sys.stderr
                )
            except Exception:
                # Even stderr failed, but we continue anyway
                pass
        return False


def with_graceful_degradation(subsystem: str):
    """
    Decorator to wrap a function with graceful degradation for a specific subsystem.
    
    If the function fails, the error is logged and None is returned, allowing
    the calling code to continue.
    
    Args:
        subsystem: Name of the subsystem (for logging purposes)
    
    Returns:
        Decorator function
    
    Requirements:
        - 10.2, 10.3, 10.4: Continue operation when non-critical subsystems fail
        - 10.5: Log degraded operation modes
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                try:
                    from src.logging_config import get_logger
                    logger = get_logger(__name__)
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem=subsystem,
                        function=func.__name__,
                        reason=str(e),
                        message=f"{subsystem} subsystem failed, operation continuing in degraded mode"
                    )
                except Exception:
                    try:
                        print(
                            f"WARNING: {subsystem} subsystem failed in {func.__name__}: {e}. "
                            f"Operation continuing in degraded mode.",
                            file=sys.stderr
                        )
                    except Exception:
                        pass
                return None
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                try:
                    from src.logging_config import get_logger
                    logger = get_logger(__name__)
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem=subsystem,
                        function=func.__name__,
                        reason=str(e),
                        message=f"{subsystem} subsystem failed, operation continuing in degraded mode"
                    )
                except Exception:
                    try:
                        print(
                            f"WARNING: {subsystem} subsystem failed in {func.__name__}: {e}. "
                            f"Operation continuing in degraded mode.",
                            file=sys.stderr
                        )
                    except Exception:
                        pass
                return None
        
        # Return appropriate wrapper based on whether function is async
        import inspect
        if inspect.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator
