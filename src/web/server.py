"""Server entry point for the AI Content Workflow web interface.

This module provides the main entry point for starting the FastAPI web server
with uvicorn. It handles:
- Configuration loading and validation
- Logging setup
- FastAPI application creation
- Server startup with uvicorn

Requirements: 1.3, 14.8
"""

import sys
import structlog
from typing import NoReturn

from src.web.config import load_settings
from src.logging_config import configure_logging
from src.web.app import create_app


def main() -> NoReturn:
    """Main entry point for the web server.
    
    This function:
    1. Loads and validates configuration from environment variables
    2. Configures structured logging
    3. Creates the FastAPI application
    4. Starts the uvicorn server
    
    The function fails fast with clear error messages if:
    - Configuration validation fails
    - Required dependencies are missing
    - Server startup fails
    
    Requirements:
        - 1.3: Start FastAPI application with uvicorn on configurable port
        - 14.8: Validate configuration and fail fast with clear errors
    
    Raises:
        SystemExit: If configuration is invalid or server fails to start
    """
    try:
        # Load and validate configuration (Requirement 14.8)
        # This will fail fast with clear error messages if configuration is invalid
        settings = load_settings()
        
        # Configure structured logging (Requirement 7.8)
        configure_logging(
            log_level=settings.log_level,
            log_format=settings.log_format
        )
        
        logger = structlog.get_logger()
        logger.info(
            "server_starting",
            host=settings.web_host,
            port=settings.web_port,
            log_level=settings.log_level,
            log_format=settings.log_format,
            ai_provider=settings.ai_provider,
            data_dir=settings.data_dir
        )
        
        # Create FastAPI application
        app = create_app(settings)
        
        logger.info(
            "server_configured",
            cors_origins=settings.cors_origins,
            retry_max_attempts=settings.retry_max_attempts,
            retry_max_wait=settings.retry_max_wait
        )
        
        # Import uvicorn here to provide a clear error if it's not installed
        try:
            import uvicorn
        except ImportError:
            logger.error(
                "uvicorn_not_installed",
                message="uvicorn is required to run the web server"
            )
            print("\nError: uvicorn is not installed")
            print("Please install it with: pip install uvicorn")
            raise SystemExit(1)
        
        # Start uvicorn server (Requirement 1.3)
        logger.info(
            "server_ready",
            message=f"Starting server on {settings.web_host}:{settings.web_port}",
            docs_url=f"http://{settings.web_host}:{settings.web_port}/api/docs"
        )
        
        uvicorn.run(
            app,
            host=settings.web_host,
            port=settings.web_port,
            log_config=None,  # Disable uvicorn's default logging, use our structured logging
            access_log=False,  # We handle access logging in our middleware
        )
        
    except SystemExit:
        # Re-raise SystemExit (from configuration validation or explicit exits)
        raise
    except KeyboardInterrupt:
        logger = structlog.get_logger()
        logger.info("server_shutdown", reason="keyboard_interrupt")
        print("\nServer shutdown requested")
        raise SystemExit(0)
    except Exception as e:
        logger = structlog.get_logger()
        logger.error(
            "server_startup_failed",
            error=str(e),
            error_type=e.__class__.__name__,
            exc_info=True
        )
        print(f"\nFailed to start server: {e}")
        print("Please check the logs for more details")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
