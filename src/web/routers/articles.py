"""Articles API endpoints.

This module implements REST API endpoints for managing articles.
Provides endpoints for listing, retrieving, updating, and exporting articles.

Requirements: 13.3, 13.4, 13.8, 13.9, 13.10, 3.6, 4.2
"""

from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import PlainTextResponse
from typing import List, Optional
from datetime import datetime
import uuid
import time

from src.web.models import (
    ArticleCreate,
    ArticleResponse,
    OutlineResponse,
    OutlineSectionResponse,
    UpdateContentRequest,
    UpdateStatusRequest,
    ErrorResponse,
    ArticleStatusEnum,
    create_error_response_from_exception,
    create_validation_error_response
)
from src.models import Article, ArticleStatus, Content
from src.storage import JSONStorage
from src.web.config import Settings
from src.exceptions import StorageError, ValidationError, NotFoundError
from src.logging_config import get_logger
import sys

logger = get_logger(__name__)


def safe_log(log_func, *args, **kwargs):
    """Safely execute a logging call, continuing on failure.
    
    Requirements: 10.3, 10.5
    """
    try:
        log_func(*args, **kwargs)
    except Exception as e:
        # Logging failed - print to stderr and continue
        try:
            print(
                f"WARNING: Logging failed: {e}. Operation continuing in degraded mode.",
                file=sys.stderr
            )
        except Exception:
            # Even stderr failed, but we continue anyway
            pass

# Create router
router = APIRouter()

# Initialize storage (will be configured by app)
_storage: Optional[JSONStorage] = None


def get_storage() -> JSONStorage:
    """Get the storage instance.
    
    Returns:
        JSONStorage instance
        
    Raises:
        HTTPException: If storage is not initialized
    """
    if _storage is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Storage not initialized"
        )
    return _storage


def init_storage(settings: Settings) -> None:
    """Initialize the storage instance.
    
    Args:
        settings: Application settings
    """
    global _storage
    _storage = JSONStorage(settings.data_dir)


def _article_to_response(article: Article) -> ArticleResponse:
    """Convert domain Article model to API response model.
    
    Args:
        article: Domain Article object
        
    Returns:
        ArticleResponse object
    """
    # Convert outline if present
    outline_response = None
    if article.outline:
        outline_response = OutlineResponse(
            sections=[
                OutlineSectionResponse(
                    title=section.title,
                    subsections=section.subsections
                )
                for section in article.outline.sections
            ]
        )
    
    # Convert content if present
    content_dict = None
    if article.content:
        content_dict = article.content.sections
    
    # Convert status enum
    status_enum = ArticleStatusEnum(article.status.value)
    
    return ArticleResponse(
        id=article.id,
        title=article.title,
        inspiration_id=article.inspiration_id,
        outline=outline_response,
        content=content_dict,
        status=status_enum,
        created_at=article.created_at,
        published_at=article.published_at,
        version_count=len(article.content_versions)
    )


@router.post(
    "",
    response_model=ArticleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new article",
    description="Create a new article from an inspiration",
    responses={
        201: {
            "description": "Article created successfully",
            "model": ArticleResponse
        },
        404: {
            "description": "Inspiration not found",
            "model": ErrorResponse
        },
        422: {
            "description": "Validation error",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def create_article(request: ArticleCreate) -> ArticleResponse:
    """Create a new article from an inspiration.
    
    This endpoint creates a new article object based on an existing inspiration.
    The article is created with draft status and no outline or content initially.
    
    Args:
        request: ArticleCreate with inspiration_id and title
        
    Returns:
        ArticleResponse with the created article (status 201)
        
    Raises:
        HTTPException: If inspiration not found (404), validation fails (422),
                      or storage operation fails (500)
        
    Requirements:
        - 1.1: POST /api/articles endpoint
        - 1.2: Create new Article object with valid request
        - 1.3: Return Article object with status code 201
        - 1.4: Return 404 if inspiration_id does not exist
        - 1.5: Return 422 if required fields are missing
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint="POST /api/articles",
        inspiration_id=request.inspiration_id,
        title=request.title
    )
    
    try:
        storage = get_storage()
        
        # Verify inspiration exists (Requirement 1.4)
        inspiration = storage.load_inspiration(request.inspiration_id)
        if inspiration is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint="POST /api/articles",
                inspiration_id=request.inspiration_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Inspiration not found: {request.inspiration_id}",
                suggestion="Please verify the inspiration ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Create new article (Requirement 1.2)
        article = Article(
            id=str(uuid.uuid4()),
            inspiration_id=request.inspiration_id,
            title=request.title,
            outline=None,
            content=None,
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None,
            content_versions=[]
        )
        
        # Save article to storage
        storage.save_article(article)
        
        # Transform to API response model (Requirement 1.3)
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint="POST /api/articles",
            status_code=201,
            duration_ms=round(duration_ms, 2),
            article_id=article.id
        )
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except ValidationError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.warning(
            "api_validation_error",
            request_id=request_id,
            endpoint="POST /api/articles",
            error=str(e),
            duration_ms=round(duration_ms, 2)
        )
        
        error_response = create_validation_error_response(
            field="request",
            reason=str(e),
            suggestion="Please provide valid inspiration_id and title"
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error_response.model_dump()
        )
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint="POST /api/articles",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint="POST /api/articles",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while creating article",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.get(
    "",
    response_model=List[ArticleResponse],
    summary="List articles",
    description="Retrieve all articles with optional status-based filtering",
    responses={
        200: {
            "description": "List of articles",
            "model": List[ArticleResponse]
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def list_articles(
    status: Optional[ArticleStatusEnum] = Query(
        default=None,
        description="Filter by article status (draft, review, or published)"
    )
) -> List[ArticleResponse]:
    """List all articles with optional status filtering.
    
    This endpoint retrieves all articles from storage. If a status is provided,
    only articles with that status are returned. Results are sorted by creation
    date in descending order (newest first).
    
    Args:
        status: Optional status to filter by (draft, review, or published)
        
    Returns:
        List of ArticleResponse objects
        
    Raises:
        HTTPException: If storage operation fails
        
    Requirements:
        - 13.3: GET /api/articles endpoint to list articles
        - 3.6: Support filtering articles by status
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint="GET /api/articles",
        filter_status=status.value if status else None
    )
    
    try:
        storage = get_storage()
        
        # Convert API enum to domain enum if provided
        domain_status = None
        if status:
            domain_status = ArticleStatus(status.value)
        
        # Retrieve articles with optional status filtering
        articles = storage.list_articles(status=domain_status)
        
        # Transform domain models to API response models
        response = [_article_to_response(article) for article in articles]
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint="GET /api/articles",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            result_count=len(response)
        )
        
        return response
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint="GET /api/articles",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint="GET /api/articles",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.get(
    "/{article_id}",
    response_model=ArticleResponse,
    summary="Get article details",
    description="Retrieve detailed information about a specific article",
    responses={
        200: {
            "description": "Article details",
            "model": ArticleResponse
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def get_article(article_id: str) -> ArticleResponse:
    """Get detailed information about a specific article.
    
    This endpoint retrieves a single article by its ID, including its outline,
    content, status, and version history count.
    
    Args:
        article_id: Unique article identifier
        
    Returns:
        ArticleResponse with article details
        
    Raises:
        HTTPException: If article not found or storage operation fails
        
    Requirements:
        - 13.4: GET /api/articles/{id} endpoint to retrieve article details
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"GET /api/articles/{article_id}",
        article_id=article_id
    )
    
    try:
        storage = get_storage()
        
        # Load article from storage
        article = storage.load_article(article_id)
        
        if article is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"GET /api/articles/{article_id}",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Article not found: {article_id}",
                suggestion="Please verify the article ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Transform to API response model
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"GET /api/articles/{article_id}",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id
        )
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"GET /api/articles/{article_id}",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"GET /api/articles/{article_id}",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.put(
    "/{article_id}/content",
    response_model=ArticleResponse,
    summary="Update article content",
    description="Update the content sections of an article",
    responses={
        200: {
            "description": "Article content updated successfully",
            "model": ArticleResponse
        },
        400: {
            "description": "Invalid request data",
            "model": ErrorResponse
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def update_article_content(
    article_id: str,
    request: UpdateContentRequest
) -> ArticleResponse:
    """Update the content sections of an article.
    
    This endpoint updates the content of an article by replacing the sections
    with the provided content. The updated content is persisted to storage.
    
    Args:
        article_id: Unique article identifier
        request: UpdateContentRequest with section content
        
    Returns:
        ArticleResponse with updated article data
        
    Raises:
        HTTPException: If article not found, validation fails, or storage operation fails
        
    Requirements:
        - 13.8: PUT /api/articles/{id}/content endpoint to update article content
        - 4.2: Persist content changes to storage
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"PUT /api/articles/{article_id}/content",
        article_id=article_id,
        sections_count=len(request.sections)
    )
    
    try:
        storage = get_storage()
        
        # Load article from storage
        article = storage.load_article(article_id)
        
        if article is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"PUT /api/articles/{article_id}/content",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Article not found: {article_id}",
                suggestion="Please verify the article ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Update article content
        new_content = Content(sections=request.sections)
        article.content = new_content
        
        # Save updated article to storage
        storage.save_article(article)
        
        # Transform to API response model
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/content",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id
        )
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except ValidationError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.warning(
            "api_validation_error",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/content",
            error=str(e),
            duration_ms=round(duration_ms, 2)
        )
        
        error_response = create_validation_error_response(
            field="sections",
            reason=str(e),
            suggestion="Please provide valid content sections"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_response.model_dump()
        )
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/content",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/content",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while updating content",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.put(
    "/{article_id}/status",
    response_model=ArticleResponse,
    summary="Update article status",
    description="Update the status of an article (draft, review, or published)",
    responses={
        200: {
            "description": "Article status updated successfully",
            "model": ArticleResponse
        },
        400: {
            "description": "Invalid request data",
            "model": ErrorResponse
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def update_article_status(
    article_id: str,
    request: UpdateStatusRequest
) -> ArticleResponse:
    """Update the status of an article.
    
    This endpoint updates the status of an article (draft, review, or published).
    If the status is changed to 'published', the published_at timestamp is set.
    
    Args:
        article_id: Unique article identifier
        request: UpdateStatusRequest with new status
        
    Returns:
        ArticleResponse with updated article data
        
    Raises:
        HTTPException: If article not found or storage operation fails
        
    Requirements:
        - 13.9: PUT /api/articles/{id}/status endpoint to update article status
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"PUT /api/articles/{article_id}/status",
        article_id=article_id,
        new_status=request.status.value
    )
    
    try:
        storage = get_storage()
        
        # Load article from storage
        article = storage.load_article(article_id)
        
        if article is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"PUT /api/articles/{article_id}/status",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Article not found: {article_id}",
                suggestion="Please verify the article ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Convert API enum to domain enum
        new_status = ArticleStatus(request.status.value)
        
        # Update article status
        old_status = article.status
        article.status = new_status
        
        # Set published_at timestamp if status changed to published
        if new_status == ArticleStatus.PUBLISHED and old_status != ArticleStatus.PUBLISHED:
            article.published_at = datetime.now()
        
        # Save updated article to storage
        storage.save_article(article)
        
        # Transform to API response model
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/status",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id,
            old_status=old_status.value,
            new_status=new_status.value
        )
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/status",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/status",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while updating status",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.get(
    "/{article_id}/export",
    response_class=PlainTextResponse,
    summary="Export article to markdown",
    description="Export an article's content as a markdown file",
    responses={
        200: {
            "description": "Article exported as markdown",
            "content": {
                "text/plain": {
                    "example": "# Article Title\n\n## Section 1\n\nContent..."
                }
            }
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def export_article(article_id: str) -> PlainTextResponse:
    """Export an article to markdown format.
    
    This endpoint exports an article's content as a markdown file. The export
    includes the article title, outline (if present), and content sections.
    
    Args:
        article_id: Unique article identifier
        
    Returns:
        PlainTextResponse with markdown content
        
    Raises:
        HTTPException: If article not found or storage operation fails
        
    Requirements:
        - 13.10: GET /api/articles/{id}/export endpoint to export articles
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"GET /api/articles/{article_id}/export",
        article_id=article_id
    )
    
    try:
        storage = get_storage()
        
        # Load article from storage
        article = storage.load_article(article_id)
        
        if article is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"GET /api/articles/{article_id}/export",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Article not found: {article_id}",
                suggestion="Please verify the article ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Build markdown content
        markdown_lines = []
        
        # Add title
        markdown_lines.append(f"# {article.title}\n")
        
        # Add metadata
        markdown_lines.append(f"**Status:** {article.status.value}")
        markdown_lines.append(f"**Created:** {article.created_at.isoformat()}")
        if article.published_at:
            markdown_lines.append(f"**Published:** {article.published_at.isoformat()}")
        markdown_lines.append("")
        
        # Add outline if present
        if article.outline:
            markdown_lines.append("## Outline\n")
            markdown_lines.append(article.outline.to_markdown())
            markdown_lines.append("")
        
        # Add content if present
        if article.content:
            markdown_lines.append("## Content\n")
            markdown_lines.append(article.content.to_markdown())
        else:
            markdown_lines.append("*No content generated yet*")
        
        markdown_content = "\n".join(markdown_lines)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"GET /api/articles/{article_id}/export",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id,
            content_length=len(markdown_content)
        )
        
        return PlainTextResponse(
            content=markdown_content,
            media_type="text/markdown",
            headers={
                "Content-Disposition": f'attachment; filename="{article_id}.md"'
            }
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"GET /api/articles/{article_id}/export",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"GET /api/articles/{article_id}/export",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while exporting article",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )



# ============================================================================
# Generation Endpoints with WebSocket Support
# Requirements: 13.5, 13.6, 13.7, 2.1, 2.2, 2.4, 4.4, 5.4, 5.6
# ============================================================================

from src.web.models import (
    GenerateOutlineRequest,
    GenerateContentRequest,
    OptimizeContentRequest
)
from src.web.websocket import ws_manager
from src.workflow import WorkflowManager
from src.ai_provider import (
    AIProviderInterface,
    ClaudeProvider,
    OpenAIProvider,
    MockAIProvider,
    QwenProvider
)
from src.models import Outline, OutlineSection
from src.exceptions import ConfigurationError
import asyncio


# Global workflow manager (will be initialized by app)
_workflow_manager: Optional[WorkflowManager] = None


def _get_ai_provider(settings: Settings) -> AIProviderInterface:
    """Get AI provider instance based on settings.
    
    Args:
        settings: Application settings
        
    Returns:
        AIProviderInterface instance
        
    Raises:
        ConfigurationError: If AI provider configuration is invalid
    """
    ai_provider_type = settings.ai_provider.lower()
    
    if ai_provider_type == "claude":
        if not settings.anthropic_api_key:
            raise ConfigurationError("ANTHROPIC_API_KEY not configured")
        return ClaudeProvider(settings.anthropic_api_key)
    
    elif ai_provider_type == "openai":
        if not settings.openai_api_key:
            raise ConfigurationError("OPENAI_API_KEY not configured")
        return OpenAIProvider(settings.openai_api_key)
    
    elif ai_provider_type == "qwen":
        if not settings.dashscope_api_key:
            raise ConfigurationError("DASHSCOPE_API_KEY not configured")
        return QwenProvider(settings.dashscope_api_key)
    
    else:
        # Default to mock provider for testing
        return MockAIProvider()


def init_workflow_manager(settings: Settings) -> None:
    """Initialize the workflow manager instance.
    
    Args:
        settings: Application settings
    """
    global _workflow_manager
    storage = get_storage()
    ai_provider = _get_ai_provider(settings)
    _workflow_manager = WorkflowManager(storage, ai_provider)


def get_workflow_manager() -> WorkflowManager:
    """Get the workflow manager instance.
    
    Returns:
        WorkflowManager instance
        
    Raises:
        HTTPException: If workflow manager is not initialized
    """
    if _workflow_manager is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Workflow manager not initialized"
        )
    return _workflow_manager


@router.post(
    "/{article_id}/generate-outline",
    response_model=ArticleResponse,
    summary="Generate article outline",
    description="Generate an outline for an article based on its inspiration",
    responses={
        200: {
            "description": "Outline generated successfully",
            "model": ArticleResponse
        },
        404: {
            "description": "Article or inspiration not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def generate_outline(
    article_id: str,
    client_id: Optional[str] = Query(default=None, description="WebSocket client ID for real-time updates")
) -> ArticleResponse:
    """Generate an outline for an article.
    
    This endpoint generates an outline for an existing article based on its
    associated inspiration. Progress updates are sent via WebSocket if a
    client_id is provided.
    
    Args:
        article_id: Unique article identifier
        client_id: Optional WebSocket client ID for real-time updates
        
    Returns:
        ArticleResponse with generated outline
        
    Raises:
        HTTPException: If article not found or generation fails
        
    Requirements:
        - 13.5: POST /api/articles/{id}/generate-outline endpoint
        - 5.4: Display current operation stage
        - 5.5: Display "Generating outline..." with spinner
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"POST /api/articles/{article_id}/generate-outline",
        article_id=article_id,
        client_id=client_id
    )
    
    try:
        storage = get_storage()
        
        # Load article
        article = storage.load_article(article_id)
        if article is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"POST /api/articles/{article_id}/generate-outline",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Article not found: {article_id}",
                suggestion="Please verify the article ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Send progress update if WebSocket client is connected
        if client_id:
            try:
                await ws_manager.send_progress(
                    client_id=client_id,
                    stage="Generating outline...",
                    percentage=None
                )
            except Exception as e:
                # WebSocket failed - log and continue without real-time updates
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(e),
                        message="WebSocket progress update failed, continuing without real-time updates"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        # Load inspiration
        inspiration = storage.load_inspiration(article.inspiration_id)
        if inspiration is None:
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Inspiration not found: {article.inspiration_id}",
                suggestion="The article's inspiration may have been deleted"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Generate outline using AI provider
        workflow_manager = get_workflow_manager()
        ai_provider = workflow_manager.ai_provider
        
        outline_md = ai_provider.generate_outline(inspiration.content)
        outline = Outline.from_markdown(outline_md)
        
        # Update article with outline
        article.outline = outline
        storage.save_article(article)
        
        # Send completion notification
        if client_id:
            try:
                await ws_manager.send_complete(client_id=client_id)
            except Exception as e:
                # WebSocket failed - log and continue
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(e),
                        message="WebSocket completion notification failed"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        # Transform to API response
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"POST /api/articles/{article_id}/generate-outline",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id,
            sections_count=len(outline.sections)
        )
        
        return response
        
    except HTTPException:
        raise
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"POST /api/articles/{article_id}/generate-outline",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        # Send error via WebSocket if connected
        if client_id:
            try:
                await ws_manager.send_error(
                    client_id=client_id,
                    error_type=type(e).__name__,
                    error_message="Failed to generate outline",
                    suggestion="Please try again in a moment"
                )
            except Exception as ws_error:
                # WebSocket error send failed - log and continue
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(ws_error),
                        message="WebSocket error notification failed"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while generating outline",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.post(
    "/{article_id}/generate-content",
    response_model=ArticleResponse,
    summary="Generate article content",
    description="Generate content for an article with WebSocket streaming",
    responses={
        200: {
            "description": "Content generated successfully",
            "model": ArticleResponse
        },
        400: {
            "description": "Invalid request (e.g., no outline)",
            "model": ErrorResponse
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def generate_content(
    article_id: str,
    request: GenerateContentRequest,
    client_id: Optional[str] = Query(default=None, description="WebSocket client ID for real-time updates")
) -> ArticleResponse:
    """Generate content for an article.
    
    This endpoint generates content for an article based on its outline.
    Content is generated section by section, with real-time updates sent
    via WebSocket if a client_id is provided.
    
    Args:
        article_id: Unique article identifier
        request: GenerateContentRequest with optional section selection
        client_id: Optional WebSocket client ID for real-time updates
        
    Returns:
        ArticleResponse with generated content
        
    Raises:
        HTTPException: If article not found, has no outline, or generation fails
        
    Requirements:
        - 13.6: POST /api/articles/{id}/generate-content endpoint
        - 2.2: Send section content through WebSocket
        - 2.4: Send completion notification
        - 5.6: Display progress for each section being generated
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"POST /api/articles/{article_id}/generate-content",
        article_id=article_id,
        client_id=client_id,
        section_titles=request.section_titles
    )
    
    try:
        storage = get_storage()
        
        # Load article
        article = storage.load_article(article_id)
        if article is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"POST /api/articles/{article_id}/generate-content",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Article not found: {article_id}",
                suggestion="Please verify the article ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Verify article has outline
        if not article.outline:
            error_response = ErrorResponse(
                error="ValidationError",
                message=f"Article {article_id} has no outline",
                suggestion="Please generate an outline first"
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_response.model_dump()
            )
        
        # Determine sections to generate
        sections_to_generate = request.section_titles or [
            s.title for s in article.outline.sections
        ]
        
        # Initialize content if needed
        if article.content is None:
            article.content = Content(sections={})
        
        # Get AI provider
        workflow_manager = get_workflow_manager()
        ai_provider = workflow_manager.ai_provider
        
        # Generate content for each section
        previous_content = ""
        total_sections = len(sections_to_generate)
        
        for idx, section in enumerate(article.outline.sections):
            if section.title in sections_to_generate:
                # Send progress update
                if client_id:
                    try:
                        percentage = ((idx + 1) / total_sections) * 100
                        await ws_manager.send_progress(
                            client_id=client_id,
                            stage=f"Generating content for section {idx + 1} of {total_sections}: {section.title}",
                            percentage=percentage
                        )
                    except Exception as e:
                        # WebSocket failed - log and continue
                        try:
                            logger.warning(
                                "degraded_operation_mode",
                                subsystem="websocket",
                                client_id=client_id,
                                error=str(e),
                                message="WebSocket progress update failed, continuing without real-time updates"
                            )
                        except Exception:
                            # Logging also failed, continue silently
                            pass
                
                # Generate section content
                section_content = ai_provider.generate_section_content(
                    section_title=section.title,
                    outline=article.outline,
                    previous_content=previous_content
                )
                
                article.content.sections[section.title] = section_content
                previous_content += f"\n\n## {section.title}\n\n{section_content}"
                
                # Send content update via WebSocket
                if client_id:
                    try:
                        await ws_manager.send_content(
                            client_id=client_id,
                            section_title=section.title,
                            content=section_content
                        )
                    except Exception as e:
                        # WebSocket failed - log and continue
                        try:
                            logger.warning(
                                "degraded_operation_mode",
                                subsystem="websocket",
                                client_id=client_id,
                                error=str(e),
                                message="WebSocket content update failed, continuing without real-time updates"
                            )
                        except Exception:
                            # Logging also failed, continue silently
                            pass
        
        # Save updated article
        storage.save_article(article)
        
        # Send completion notification
        if client_id:
            try:
                await ws_manager.send_complete(client_id=client_id)
            except Exception as e:
                # WebSocket failed - log and continue
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(e),
                        message="WebSocket completion notification failed"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        # Transform to API response
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"POST /api/articles/{article_id}/generate-content",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id,
            sections_generated=len(sections_to_generate)
        )
        
        return response
        
    except HTTPException:
        raise
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"POST /api/articles/{article_id}/generate-content",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        # Send error via WebSocket if connected
        if client_id:
            try:
                await ws_manager.send_error(
                    client_id=client_id,
                    error_type=type(e).__name__,
                    error_message="Failed to generate content",
                    suggestion="Please try again in a moment"
                )
            except Exception as ws_error:
                # WebSocket error send failed - log and continue
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(ws_error),
                        message="WebSocket error notification failed"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while generating content",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.post(
    "/{article_id}/optimize",
    response_model=ArticleResponse,
    summary="Optimize article content",
    description="Optimize article content with version preservation",
    responses={
        200: {
            "description": "Content optimized successfully",
            "model": ArticleResponse
        },
        400: {
            "description": "Invalid request (e.g., no content)",
            "model": ErrorResponse
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def optimize_content(
    article_id: str,
    request: OptimizeContentRequest,
    client_id: Optional[str] = Query(default=None, description="WebSocket client ID for real-time updates")
) -> ArticleResponse:
    """Optimize article content.
    
    This endpoint optimizes the content of an article using AI. The previous
    version is preserved in the article's version history. Progress updates
    are sent via WebSocket if a client_id is provided.
    
    Args:
        article_id: Unique article identifier
        request: OptimizeContentRequest with optimization type
        client_id: Optional WebSocket client ID for real-time updates
        
    Returns:
        ArticleResponse with optimized content
        
    Raises:
        HTTPException: If article not found, has no content, or optimization fails
        
    Requirements:
        - 13.7: POST /api/articles/{id}/optimize endpoint
        - 4.4: Preserve previous version in content history
        - 5.7: Display "Optimizing content..." with progress updates
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"POST /api/articles/{article_id}/optimize",
        article_id=article_id,
        client_id=client_id,
        optimization_type=request.optimization_type.value
    )
    
    try:
        storage = get_storage()
        
        # Load article
        article = storage.load_article(article_id)
        if article is None:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"POST /api/articles/{article_id}/optimize",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = ErrorResponse(
                error="NotFoundError",
                message=f"Article not found: {article_id}",
                suggestion="Please verify the article ID and try again"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Verify article has content
        if not article.content:
            error_response = ErrorResponse(
                error="ValidationError",
                message=f"Article {article_id} has no content to optimize",
                suggestion="Please generate content first"
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_response.model_dump()
            )
        
        # Send progress update
        if client_id:
            try:
                await ws_manager.send_progress(
                    client_id=client_id,
                    stage="Optimizing content...",
                    percentage=None
                )
            except Exception as e:
                # WebSocket failed - log and continue
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(e),
                        message="WebSocket progress update failed, continuing without real-time updates"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        # Save current version to history (Requirement 4.4)
        article.content_versions.append(article.content)
        
        # Get AI provider
        workflow_manager = get_workflow_manager()
        ai_provider = workflow_manager.ai_provider
        
        # Optimize each section
        optimized_sections = {}
        total_sections = len(article.content.sections)
        
        for idx, (title, content) in enumerate(article.content.sections.items()):
            # Send progress update for each section
            if client_id:
                try:
                    percentage = ((idx + 1) / total_sections) * 100
                    await ws_manager.send_progress(
                        client_id=client_id,
                        stage=f"Optimizing section {idx + 1} of {total_sections}: {title}",
                        percentage=percentage
                    )
                except Exception as e:
                    # WebSocket failed - log and continue
                    try:
                        logger.warning(
                            "degraded_operation_mode",
                            subsystem="websocket",
                            client_id=client_id,
                            error=str(e),
                            message="WebSocket progress update failed, continuing without real-time updates"
                        )
                    except Exception:
                        # Logging also failed, continue silently
                        pass
            
            optimized = ai_provider.optimize_content(
                content,
                request.optimization_type.value
            )
            optimized_sections[title] = optimized
        
        # Create new optimized content
        article.content = Content(sections=optimized_sections)
        
        # Save updated article
        storage.save_article(article)
        
        # Send completion notification
        if client_id:
            try:
                await ws_manager.send_complete(client_id=client_id)
            except Exception as e:
                # WebSocket failed - log and continue
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(e),
                        message="WebSocket completion notification failed"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        # Transform to API response
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"POST /api/articles/{article_id}/optimize",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id,
            optimization_type=request.optimization_type.value,
            version_count=len(article.content_versions)
        )
        
        return response
        
    except HTTPException:
        raise
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"POST /api/articles/{article_id}/optimize",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        # Send error via WebSocket if connected
        if client_id:
            try:
                await ws_manager.send_error(
                    client_id=client_id,
                    error_type=type(e).__name__,
                    error_message="Failed to optimize content",
                    suggestion="Please try again in a moment"
                )
            except Exception as ws_error:
                # WebSocket error send failed - log and continue
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(ws_error),
                        message="WebSocket error notification failed"
                    )
                except Exception:
                    # Logging also failed, continue silently
                    pass
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while optimizing content",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )



@router.delete(
    "/{article_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete article",
    description="Delete an article by ID",
    responses={
        204: {
            "description": "Article deleted successfully"
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def delete_article(article_id: str):
    """Delete an article.
    
    This endpoint deletes an article by its ID.
    
    Args:
        article_id: The ID of the article to delete
        
    Raises:
        HTTPException: If article not found or storage operation fails
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    safe_log(
        logger.info,
        "api_request",
        request_id=request_id,
        endpoint=f"DELETE /api/articles/{article_id}",
        article_id=article_id
    )
    
    try:
        storage = get_storage()
        
        # Check if article exists
        try:
            storage.get_article(article_id)
        except NotFoundError as e:
            duration_ms = (time.time() - start_time) * 1000
            safe_log(
                logger.warning,
                "api_not_found",
                request_id=request_id,
                endpoint=f"DELETE /api/articles/{article_id}",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = create_error_response_from_exception(
                e,
                suggestion="Please check the article ID"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Delete the article
        storage.delete_article(article_id)
        
        duration_ms = (time.time() - start_time) * 1000
        safe_log(
            logger.info,
            "api_response",
            request_id=request_id,
            endpoint=f"DELETE /api/articles/{article_id}",
            status_code=204,
            duration_ms=round(duration_ms, 2),
            article_id=article_id
        )
        
        return None
        
    except HTTPException:
        raise
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        safe_log(
            logger.error,
            "api_error",
            request_id=request_id,
            endpoint=f"DELETE /api/articles/{article_id}",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        safe_log(
            logger.error,
            "api_error",
            request_id=request_id,
            endpoint=f"DELETE /api/articles/{article_id}",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while deleting article",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.put(
    "/{article_id}/outline",
    response_model=ArticleResponse,
    summary="Update article outline",
    description="Update the outline of an article",
    responses={
        200: {
            "description": "Outline updated successfully",
            "model": ArticleResponse
        },
        404: {
            "description": "Article not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def update_outline(
    article_id: str,
    outline: OutlineResponse
) -> ArticleResponse:
    """Update an article's outline.
    
    This endpoint updates the outline of an existing article.
    
    Args:
        article_id: The ID of the article to update
        outline: The new outline data
        
    Returns:
        ArticleResponse with updated outline
        
    Raises:
        HTTPException: If article not found or storage operation fails
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    safe_log(
        logger.info,
        "api_request",
        request_id=request_id,
        endpoint=f"PUT /api/articles/{article_id}/outline",
        article_id=article_id
    )
    
    try:
        storage = get_storage()
        
        # Get existing article
        try:
            article = storage.get_article(article_id)
        except NotFoundError as e:
            duration_ms = (time.time() - start_time) * 1000
            safe_log(
                logger.warning,
                "api_not_found",
                request_id=request_id,
                endpoint=f"PUT /api/articles/{article_id}/outline",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = create_error_response_from_exception(
                e,
                suggestion="Please check the article ID"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Update outline
        from src.models import Outline, OutlineSection
        article.outline = Outline(
            sections=[
                OutlineSection(
                    title=section.title,
                    subsections=section.subsections
                )
                for section in outline.sections
            ]
        )
        
        # Save updated article
        storage.save_article(article)
        
        # Convert to response
        response = _article_to_response(article)
        
        duration_ms = (time.time() - start_time) * 1000
        safe_log(
            logger.info,
            "api_response",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/outline",
            status_code=200,
            duration_ms=round(duration_ms, 2),
            article_id=article_id
        )
        
        return response
        
    except HTTPException:
        raise
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        safe_log(
            logger.error,
            "api_error",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/outline",
            error_type="StorageError",
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = create_error_response_from_exception(
            e,
            suggestion="Please try again in a moment"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        safe_log(
            logger.error,
            "api_error",
            request_id=request_id,
            endpoint=f"PUT /api/articles/{article_id}/outline",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while updating outline",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
