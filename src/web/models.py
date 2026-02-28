"""Pydantic models for API request and response validation.

This module defines all request and response models for the FastAPI web interface.
Models include validation rules for input data and structured formats for responses.

Requirements: 6.7, 11.6
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ArticleStatusEnum(str, Enum):
    """Article status values."""
    DRAFT = "draft"
    REVIEW = "review"
    PUBLISHED = "published"


class OptimizationTypeEnum(str, Enum):
    """Content optimization types."""
    GENERAL = "general"
    GRAMMAR = "grammar"
    STYLE = "style"
    READABILITY = "readability"


# ============================================================================
# Request Models
# ============================================================================

class CreateInspirationRequest(BaseModel):
    """Request model for creating a new inspiration.
    
    Attributes:
        content: The inspiration content (1-5000 characters)
        tags: Optional list of tags for categorization
    """
    content: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Inspiration content",
        examples=["Write about the future of AI in healthcare"]
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Tags for categorization",
        examples=[["AI", "healthcare", "technology"]]
    )
    
    @field_validator("content")
    @classmethod
    def validate_content_not_empty(cls, v: str) -> str:
        """Validate that content is not just whitespace."""
        if not v.strip():
            raise ValueError("Content cannot be empty or only whitespace")
        return v.strip()
    
    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: List[str]) -> List[str]:
        """Validate that tags are non-empty strings."""
        validated_tags = []
        for tag in v:
            if not isinstance(tag, str):
                raise ValueError("All tags must be strings")
            tag_stripped = tag.strip()
            if tag_stripped:
                validated_tags.append(tag_stripped)
        return validated_tags


class ArticleCreate(BaseModel):
    """Request model for creating a new article.
    
    Attributes:
        inspiration_id: ID of the inspiration to base the article on
        title: Article title (1-500 characters)
    """
    inspiration_id: str = Field(
        ...,
        min_length=1,
        description="ID of the inspiration",
        examples=["insp_123"]
    )
    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Article title",
        examples=["The Future of AI in Healthcare"]
    )
    
    @field_validator("title")
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        """Validate that title is not just whitespace."""
        if not v.strip():
            raise ValueError("Title cannot be empty or only whitespace")
        return v.strip()
    
    @field_validator("inspiration_id")
    @classmethod
    def validate_inspiration_id_not_empty(cls, v: str) -> str:
        """Validate that inspiration_id is not just whitespace."""
        if not v.strip():
            raise ValueError("Inspiration ID cannot be empty or only whitespace")
        return v.strip()


class GenerateOutlineRequest(BaseModel):
    """Request model for generating an article outline.
    
    Attributes:
        inspiration_id: ID of the inspiration to base the outline on
        title: Article title (1-200 characters)
    """
    inspiration_id: str = Field(
        ...,
        min_length=1,
        description="ID of the inspiration",
        examples=["insp_123"]
    )
    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Article title",
        examples=["The Future of AI in Healthcare"]
    )
    
    @field_validator("title")
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        """Validate that title is not just whitespace."""
        if not v.strip():
            raise ValueError("Title cannot be empty or only whitespace")
        return v.strip()
    
    @field_validator("inspiration_id")
    @classmethod
    def validate_inspiration_id_not_empty(cls, v: str) -> str:
        """Validate that inspiration_id is not just whitespace."""
        if not v.strip():
            raise ValueError("Inspiration ID cannot be empty or only whitespace")
        return v.strip()


class GenerateContentRequest(BaseModel):
    """Request model for generating article content.
    
    Attributes:
        section_titles: Optional list of specific sections to generate.
                       If None, generates all sections from the outline.
    """
    section_titles: Optional[List[str]] = Field(
        default=None,
        description="Specific sections to generate (None = all sections)",
        examples=[["Introduction", "Main Benefits", "Conclusion"]]
    )
    
    @field_validator("section_titles")
    @classmethod
    def validate_section_titles(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        """Validate that section titles are non-empty strings."""
        if v is None:
            return None
        
        if len(v) == 0:
            raise ValueError("Section titles list cannot be empty (use None to generate all sections)")
        
        validated_titles = []
        for title in v:
            if not isinstance(title, str):
                raise ValueError("All section titles must be strings")
            title_stripped = title.strip()
            if not title_stripped:
                raise ValueError("Section titles cannot be empty or only whitespace")
            validated_titles.append(title_stripped)
        
        return validated_titles


class OptimizeContentRequest(BaseModel):
    """Request model for optimizing article content.
    
    Attributes:
        optimization_type: Type of optimization to perform
    """
    optimization_type: OptimizationTypeEnum = Field(
        default=OptimizationTypeEnum.GENERAL,
        description="Type of optimization",
        examples=["general"]
    )


class UpdateContentRequest(BaseModel):
    """Request model for updating article content.
    
    Attributes:
        sections: Dictionary mapping section titles to their new content
    """
    sections: Dict[str, str] = Field(
        ...,
        description="Section title to content mapping",
        examples=[{"Introduction": "Updated introduction text..."}]
    )
    
    @field_validator("sections")
    @classmethod
    def validate_sections(cls, v: Dict[str, str]) -> Dict[str, str]:
        """Validate that sections dict is not empty and contains valid data."""
        if not v:
            raise ValueError("Sections dictionary cannot be empty")
        
        validated_sections = {}
        for title, content in v.items():
            if not isinstance(title, str) or not isinstance(content, str):
                raise ValueError("Section titles and content must be strings")
            
            title_stripped = title.strip()
            if not title_stripped:
                raise ValueError("Section titles cannot be empty or only whitespace")
            
            # Content can be empty (user might want to clear a section)
            validated_sections[title_stripped] = content
        
        return validated_sections


class UpdateStatusRequest(BaseModel):
    """Request model for updating article status.
    
    Attributes:
        status: New status for the article
    """
    status: ArticleStatusEnum = Field(
        ...,
        description="New article status",
        examples=["published"]
    )


# ============================================================================
# Response Models
# ============================================================================

class InspirationResponse(BaseModel):
    """Response model for inspiration data.
    
    Attributes:
        id: Unique inspiration identifier
        content: Inspiration content
        tags: List of tags
        created_at: Creation timestamp
    """
    id: str = Field(..., description="Unique inspiration ID")
    content: str = Field(..., description="Inspiration content")
    tags: List[str] = Field(default_factory=list, description="Tags")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "insp_123",
                    "content": "Write about the future of AI in healthcare",
                    "tags": ["AI", "healthcare"],
                    "created_at": "2024-01-15T10:30:00Z"
                }
            ]
        }
    }


class OutlineSectionResponse(BaseModel):
    """Response model for an outline section.
    
    Attributes:
        title: Section title
        subsections: List of subsection titles
    """
    title: str = Field(..., description="Section title")
    subsections: List[str] = Field(
        default_factory=list,
        description="Subsection titles"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Introduction",
                    "subsections": ["Background", "Motivation"]
                }
            ]
        }
    }


class OutlineResponse(BaseModel):
    """Response model for article outline.
    
    Attributes:
        sections: List of outline sections
    """
    sections: List[OutlineSectionResponse] = Field(
        ...,
        description="Outline sections"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "sections": [
                        {
                            "title": "Introduction",
                            "subsections": ["Background", "Motivation"]
                        },
                        {
                            "title": "Main Content",
                            "subsections": ["Key Points", "Examples"]
                        }
                    ]
                }
            ]
        }
    }


class ArticleResponse(BaseModel):
    """Response model for article data.
    
    Attributes:
        id: Unique article identifier
        title: Article title
        inspiration_id: ID of the source inspiration
        outline: Article outline (if generated)
        content: Article content sections (if generated)
        status: Current article status
        created_at: Creation timestamp
        published_at: Publication timestamp (if published)
        version_count: Number of content versions
    """
    id: str = Field(..., description="Unique article ID")
    title: str = Field(..., description="Article title")
    inspiration_id: str = Field(..., description="Source inspiration ID")
    outline: Optional[OutlineResponse] = Field(
        default=None,
        description="Article outline"
    )
    content: Optional[Dict[str, str]] = Field(
        default=None,
        description="Section title to content mapping"
    )
    status: ArticleStatusEnum = Field(..., description="Article status")
    created_at: datetime = Field(..., description="Creation timestamp")
    published_at: Optional[datetime] = Field(
        default=None,
        description="Publication timestamp"
    )
    version_count: int = Field(
        default=0,
        ge=0,
        description="Number of content versions"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "art_456",
                    "title": "The Future of AI in Healthcare",
                    "inspiration_id": "insp_123",
                    "outline": {
                        "sections": [
                            {
                                "title": "Introduction",
                                "subsections": []
                            }
                        ]
                    },
                    "content": {
                        "Introduction": "AI is transforming healthcare..."
                    },
                    "status": "draft",
                    "created_at": "2024-01-15T10:35:00Z",
                    "published_at": None,
                    "version_count": 1
                }
            ]
        }
    }


class ErrorResponse(BaseModel):
    """Response model for error responses.
    
    Attributes:
        error: Error type/category
        message: User-friendly error message
        suggestion: Optional suggestion for resolving the error
        details: Optional additional error details (e.g., field-specific info)
    """
    error: str = Field(
        ...,
        description="Error type",
        examples=["ValidationError"]
    )
    message: str = Field(
        ...,
        description="User-friendly error message",
        examples=["Invalid input provided"]
    )
    suggestion: Optional[str] = Field(
        default=None,
        description="Suggestion for resolving the error",
        examples=["Please check the content field and try again"]
    )
    details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional error details",
        examples=[{"field": "content", "reason": "Content cannot be empty"}]
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "error": "ValidationError",
                    "message": "Invalid input: content",
                    "suggestion": "Please check the content field and try again",
                    "details": {
                        "field": "content",
                        "reason": "Content cannot be empty"
                    }
                }
            ]
        }
    }


# ============================================================================
# Helper Functions
# ============================================================================

def create_validation_error_response(
    field: str,
    reason: str,
    suggestion: Optional[str] = None
) -> ErrorResponse:
    """Create a standardized validation error response.
    
    This helper function creates an ErrorResponse with proper structure
    for validation errors, ensuring consistent error reporting across
    the API (Requirement 6.7).
    
    Args:
        field: The field that failed validation
        reason: The reason for validation failure
        suggestion: Optional suggestion for fixing the error
        
    Returns:
        ErrorResponse with validation error details
        
    Example:
        >>> error = create_validation_error_response(
        ...     field="content",
        ...     reason="Content cannot be empty",
        ...     suggestion="Please provide content text"
        ... )
        >>> error.error
        'ValidationError'
        >>> error.details["field"]
        'content'
    """
    return ErrorResponse(
        error="ValidationError",
        message=f"Invalid input: {field}",
        suggestion=suggestion or f"Please check the {field} field and try again",
        details={
            "field": field,
            "reason": reason
        }
    )


def create_error_response_from_exception(
    exception: Exception,
    suggestion: Optional[str] = None
) -> ErrorResponse:
    """Create an error response from an exception.
    
    This helper function converts exceptions into standardized ErrorResponse
    objects with appropriate error types and user-friendly messages
    (Requirements 6.1, 11.6).
    
    Args:
        exception: The exception to convert
        suggestion: Optional suggestion for resolving the error
        
    Returns:
        ErrorResponse with error details
        
    Example:
        >>> from src.exceptions import ValidationError
        >>> exc = ValidationError("Invalid content")
        >>> error = create_error_response_from_exception(exc)
        >>> error.error
        'ValidationError'
    """
    error_type = exception.__class__.__name__
    message = str(exception)
    
    # Ensure message is user-friendly (no internal details)
    if not message or len(message.strip()) == 0:
        message = f"An error occurred: {error_type}"
    
    return ErrorResponse(
        error=error_type,
        message=message,
        suggestion=suggestion,
        details=None
    )
