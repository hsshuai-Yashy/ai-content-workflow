"""FastAPI application factory with middleware configuration.

This module creates and configures the FastAPI application with:
- CORS middleware for cross-origin requests
- Logging middleware for request/response tracking with request IDs
- Error handling middleware for consistent error responses
- Static file serving for Vue.js frontend

Requirements: 1.1, 1.3, 6.1, 6.4, 7.4, 14.6
"""

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
import structlog
import uuid
import time
from typing import Callable
import os

from src.web.config import Settings
from src.web.models import ErrorResponse, create_error_response_from_exception
from src.exceptions import (
    WorkflowError,
    ValidationError,
    NotFoundError,
    NetworkError,
    ConfigurationError,
    AIProviderError,
    StorageError,
    get_status_code
)

logger = structlog.get_logger()


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to add request IDs and log request/response information.
    
    This middleware:
    - Generates a unique request ID for each request
    - Adds the request ID to the logger context
    - Logs request details (method, path, client)
    - Logs response details (status code, duration)
    - Tracks request duration for performance monitoring
    
    Requirements: 7.4 (request ID logging), 8.3 (API endpoint duration)
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        
        # Add request ID to request state for access in route handlers
        request.state.request_id = request_id
        
        # Extract request information
        method = request.method
        path = request.url.path
        client_host = request.client.host if request.client else "unknown"
        
        # Bind request ID to logger context
        bound_logger = logger.bind(request_id=request_id)
        
        # Log request start
        start_time = time.time()
        bound_logger.info(
            "request_started",
            method=method,
            path=path,
            client=client_host
        )
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000
        
        # Log request completion
        bound_logger.info(
            "request_completed",
            method=method,
            path=path,
            status_code=response.status_code,
            duration_ms=round(duration_ms, 2)
        )
        
        return response


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Middleware to catch exceptions and return formatted error responses.
    
    This middleware:
    - Catches all unhandled exceptions
    - Maps exception types to appropriate HTTP status codes
    - Returns user-friendly error messages
    - Logs errors with full context and stack traces
    - Ensures no internal details are exposed to users
    
    Requirements: 6.1 (user-friendly errors), 6.4 (error classification)
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            # Get request ID if available
            request_id = getattr(request.state, "request_id", "unknown")
            bound_logger = logger.bind(request_id=request_id)
            
            # Determine status code based on exception type
            status_code = get_status_code(exc)
            
            # Create user-friendly error response
            error_response = self._create_error_response(exc)
            
            # Log the error with full context
            bound_logger.error(
                "request_error",
                error_type=exc.__class__.__name__,
                error_message=str(exc),
                status_code=status_code,
                exc_info=True  # Include stack trace
            )
            
            # Return error response
            return JSONResponse(
                status_code=status_code,
                content=error_response.model_dump()
            )
    
    def _create_error_response(self, exc: Exception) -> ErrorResponse:
        """Create a user-friendly error response from an exception.
        
        Args:
            exc: The exception to convert
            
        Returns:
            ErrorResponse with appropriate message and suggestion
            
        Requirements:
            - 6.5: Missing API key error message
            - 6.6: Network connectivity failure error message
            - 6.7: Validation error with field identification
        """
        exc_message = str(exc)
        exc_type = type(exc)
        
        # Handle specific error cases with custom messages
        
        # Requirement 6.5: Missing API key error message
        if exc_type == ConfigurationError and "API_KEY" in exc_message.upper():
            return ErrorResponse(
                error="ConfigurationError",
                message="API key not configured. Please add your API key in Settings.",
                suggestion="Add the required API key to your .env file or environment variables",
                details={"configuration_issue": exc_message}
            )
        
        # Requirement 6.6: Network connectivity failure error message
        if exc_type == NetworkError:
            return ErrorResponse(
                error="NetworkError",
                message="Connection failed. Please check your internet connection and try again.",
                suggestion="Verify your network connection and retry the operation",
                details=None
            )
        
        # Requirement 6.7: Validation error with field identification
        if exc_type == ValidationError:
            # Try to extract field information from the message
            # The message might be in format "Invalid {field}: {reason}"
            message = exc_message if exc_message else "Invalid input provided"
            return ErrorResponse(
                error="ValidationError",
                message=message,
                suggestion="Please check your input and correct any validation errors",
                details=None
            )
        
        # Map exception types to user-friendly messages and suggestions
        error_messages = {
            NotFoundError: (
                "The requested resource was not found",
                "Please verify the ID and try again"
            ),
            ConfigurationError: (
                "System configuration error",
                "Please contact support or check your configuration"
            ),
            AIProviderError: (
                "Content generation failed",
                "Please try again in a moment"
            ),
            StorageError: (
                "Storage operation failed",
                "Please try again or contact support"
            ),
        }
        
        # Get message and suggestion for this exception type
        if exc_type in error_messages:
            base_message, suggestion = error_messages[exc_type]
            # Use the actual exception message if it's informative
            if exc_message and len(exc_message.strip()) > 0:
                message = exc_message
            else:
                message = base_message
        else:
            # Generic error for unknown exception types
            message = "An unexpected error occurred"
            suggestion = "Please try again or contact support"
        
        return create_error_response_from_exception(exc, suggestion=suggestion)


def create_app(settings: Settings) -> FastAPI:
    """Create and configure FastAPI application.
    
    This function creates a FastAPI application with:
    - CORS middleware for cross-origin requests
    - Custom logging middleware for request tracking
    - Custom error handling middleware for consistent error responses
    - Static file serving for Vue.js frontend (if directory exists)
    - Storage initialization for data persistence
    
    Args:
        settings: Application settings instance
        
    Returns:
        Configured FastAPI application
        
    Requirements:
        - 1.1: FastAPI backend server with RESTful API endpoints
        - 1.3: Serve Vue.js application on configurable port
        - 6.1: User-friendly error messages
        - 6.4: Distinguish between user and system errors
        - 7.4: Include request ID for all API requests
        - 14.6: CORS configuration from environment
    """
    app = FastAPI(
        title="AI Content Workflow",
        version="2.0.0",
        description="AI-assisted content creation system with web interface",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json"
    )
    
    # CORS configuration (Requirement 14.6)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Custom middleware (order matters - error handling first, then logging)
    # Note: Middleware is applied in reverse order, so we add error handling first
    app.add_middleware(ErrorHandlingMiddleware)
    app.add_middleware(LoggingMiddleware)
    
    # Initialize storage for routers
    from src.web.routers import inspirations, articles, websocket
    inspirations.init_storage(settings)
    articles.init_storage(settings)
    
    logger.info("storage_initialized", data_dir=settings.data_dir)
    
    # Initialize workflow manager for articles router
    articles.init_workflow_manager(settings)
    
    logger.info("workflow_manager_initialized", ai_provider=settings.ai_provider)
    
    # Register routers
    app.include_router(inspirations.router, prefix="/api/inspirations", tags=["inspirations"])
    app.include_router(articles.router, prefix="/api/articles", tags=["articles"])
    app.include_router(websocket.router, tags=["websocket"])
    
    # Health check endpoint
    @app.get("/health", tags=["health"])
    async def health_check():
        """Health check endpoint for load balancers and monitoring."""
        return {"status": "healthy", "version": "2.0.0"}
    
    # Serve Vue.js frontend (if directory exists)
    frontend_dist = "src/web/frontend/dist"
    if os.path.exists(frontend_dist) and os.path.isdir(frontend_dist):
        app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
        logger.info("frontend_mounted", directory=frontend_dist)
    else:
        logger.warning("frontend_not_found", directory=frontend_dist, 
                      message="Frontend directory not found, skipping static file serving")
    
    logger.info("fastapi_app_created", 
                cors_origins=settings.cors_origins,
                docs_url="/api/docs")
    
    return app
