"""Inspirations API endpoints.

This module implements REST API endpoints for managing inspirations.
Provides endpoints for listing and creating inspirations with tag-based filtering.

Requirements: 13.1, 13.2, 3.5
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime
import uuid

from src.web.models import (
    CreateInspirationRequest,
    InspirationResponse,
    ErrorResponse,
    create_error_response_from_exception,
    create_validation_error_response
)
from src.models import Inspiration
from src.storage import JSONStorage
from src.web.config import Settings
from src.exceptions import StorageError, ValidationError, NotFoundError
from src.logging_config import get_logger
import time

logger = get_logger(__name__)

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


@router.get(
    "",
    response_model=List[InspirationResponse],
    summary="List inspirations",
    description="Retrieve all inspirations with optional tag-based filtering",
    responses={
        200: {
            "description": "List of inspirations",
            "model": List[InspirationResponse]
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def list_inspirations(
    tags: Optional[List[str]] = Query(
        default=None,
        description="Filter by tags (returns inspirations with ANY of these tags)"
    )
) -> List[InspirationResponse]:
    """List all inspirations with optional tag filtering.
    
    This endpoint retrieves all inspirations from storage. If tags are provided,
    only inspirations that contain at least one of the specified tags are returned.
    Results are sorted by creation date in descending order (newest first).
    
    Args:
        tags: Optional list of tags to filter by
        
    Returns:
        List of InspirationResponse objects
        
    Raises:
        HTTPException: If storage operation fails
        
    Requirements:
        - 13.1: GET /api/inspirations endpoint to list inspirations
        - 3.5: Support filtering inspirations by tags
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint="GET /api/inspirations",
        filter_tags=tags
    )
    
    try:
        storage = get_storage()
        
        # Retrieve inspirations with optional tag filtering
        inspirations = storage.list_inspirations(tags=tags)
        
        # Transform domain models to API response models
        response = [
            InspirationResponse(
                id=insp.id,
                content=insp.content,
                tags=insp.tags,
                created_at=insp.created_at
            )
            for insp in inspirations
        ]
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint="GET /api/inspirations",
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
            endpoint="GET /api/inspirations",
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
            endpoint="GET /api/inspirations",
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


@router.post(
    "",
    response_model=InspirationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create inspiration",
    description="Create a new inspiration with content and optional tags",
    responses={
        201: {
            "description": "Inspiration created successfully",
            "model": InspirationResponse
        },
        400: {
            "description": "Invalid request data",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def create_inspiration(
    request: CreateInspirationRequest
) -> InspirationResponse:
    """Create a new inspiration.
    
    This endpoint creates a new inspiration with the provided content and tags.
    The inspiration is assigned a unique ID and timestamp, then persisted to storage.
    
    Args:
        request: CreateInspirationRequest with content and tags
        
    Returns:
        InspirationResponse with the created inspiration data
        
    Raises:
        HTTPException: If validation fails or storage operation fails
        
    Requirements:
        - 13.2: POST /api/inspirations endpoint to create inspirations
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint="POST /api/inspirations",
        content_length=len(request.content),
        tags_count=len(request.tags)
    )
    
    try:
        storage = get_storage()
        
        # Create domain model
        inspiration = Inspiration(
            id=f"insp_{uuid.uuid4().hex[:12]}",
            content=request.content,
            tags=request.tags,
            created_at=datetime.now()
        )
        
        # Save to storage
        storage.save_inspiration(inspiration)
        
        # Transform to API response model
        response = InspirationResponse(
            id=inspiration.id,
            content=inspiration.content,
            tags=inspiration.tags,
            created_at=inspiration.created_at
        )
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint="POST /api/inspirations",
            status_code=201,
            duration_ms=round(duration_ms, 2),
            inspiration_id=inspiration.id
        )
        
        return response
        
    except ValidationError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.warning(
            "api_validation_error",
            request_id=request_id,
            endpoint="POST /api/inspirations",
            error=str(e),
            duration_ms=round(duration_ms, 2)
        )
        
        error_response = create_validation_error_response(
            field="content",
            reason=str(e),
            suggestion="Please provide valid inspiration content"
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
            endpoint="POST /api/inspirations",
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
            endpoint="POST /api/inspirations",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while creating inspiration",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.delete(
    "/{inspiration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete inspiration",
    description="Delete an inspiration by ID",
    responses={
        204: {
            "description": "Inspiration deleted successfully"
        },
        404: {
            "description": "Inspiration not found",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def delete_inspiration(inspiration_id: str):
    """Delete an inspiration.
    
    This endpoint deletes an inspiration by its ID.
    
    Args:
        inspiration_id: The ID of the inspiration to delete
        
    Raises:
        HTTPException: If inspiration not found or storage operation fails
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    logger.info(
        "api_request",
        request_id=request_id,
        endpoint=f"DELETE /api/inspirations/{inspiration_id}",
        inspiration_id=inspiration_id
    )
    
    try:
        storage = get_storage()
        
        # Check if inspiration exists
        try:
            storage.get_inspiration(inspiration_id)
        except NotFoundError as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.warning(
                "api_not_found",
                request_id=request_id,
                endpoint=f"DELETE /api/inspirations/{inspiration_id}",
                inspiration_id=inspiration_id,
                duration_ms=round(duration_ms, 2)
            )
            
            error_response = create_error_response_from_exception(
                e,
                suggestion="Please check the inspiration ID"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response.model_dump()
            )
        
        # Delete the inspiration
        storage.delete_inspiration(inspiration_id)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "api_response",
            request_id=request_id,
            endpoint=f"DELETE /api/inspirations/{inspiration_id}",
            status_code=204,
            duration_ms=round(duration_ms, 2),
            inspiration_id=inspiration_id
        )
        
        return None
        
    except HTTPException:
        raise
        
    except StorageError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "api_error",
            request_id=request_id,
            endpoint=f"DELETE /api/inspirations/{inspiration_id}",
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
            endpoint=f"DELETE /api/inspirations/{inspiration_id}",
            error_type=type(e).__name__,
            error=str(e),
            duration_ms=round(duration_ms, 2),
            exc_info=True
        )
        
        error_response = ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred while deleting inspiration",
            suggestion="Please try again later"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
