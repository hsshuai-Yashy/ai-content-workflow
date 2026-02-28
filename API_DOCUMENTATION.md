# API Documentation

Complete REST API documentation for the AI Content Workflow system.

## Base URL

```
http://localhost:8000/api
```

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## Authentication

Currently, the API does not require authentication. This may be added in future versions.

## Common Response Formats

### Success Response

All successful responses return appropriate HTTP status codes (200, 201, etc.) with JSON data.

### Error Response

All error responses follow this format:

```json
{
  "error": "ErrorType",
  "message": "Human-readable error message",
  "suggestion": "Suggestion for resolving the error"
}
```

Common error types:
- `NotFoundError`: Resource not found (404)
- `ValidationError`: Invalid request data (400)
- `StorageError`: Data storage error (500)
- `InternalServerError`: Unexpected server error (500)

## Endpoints

### Health Check

#### GET /health

Check if the API server is running.

**Response**: 200 OK
```json
{
  "status": "healthy"
}
```

---

## Inspirations

### List Inspirations

#### GET /inspirations

Retrieve all inspirations with optional tag-based filtering.

**Query Parameters**:
- `tags` (optional): Array of tags to filter by. Returns inspirations with ANY of these tags.

**Example Request**:
```bash
# List all inspirations
curl http://localhost:8000/api/inspirations

# Filter by tags
curl "http://localhost:8000/api/inspirations?tags=Python&tags=Tutorial"
```

**Response**: 200 OK
```json
[
  {
    "id": "insp_abc123",
    "content": "Write an article about Python async programming",
    "tags": ["Python", "Async"],
    "created_at": "2024-01-15T10:30:00"
  }
]
```

**Error Responses**:
- 500: Storage error

---

### Create Inspiration

#### POST /inspirations

Create a new inspiration with content and optional tags.

**Request Body**:
```json
{
  "content": "Write an article about Docker containerization",
  "tags": ["Docker", "DevOps"]
}
```

**Validation Rules**:
- `content`: Required, non-empty string
- `tags`: Optional array of strings

**Example Request**:
```bash
curl -X POST http://localhost:8000/api/inspirations \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Write an article about Docker",
    "tags": ["Docker", "Containers"]
  }'
```

**Response**: 201 Created
```json
{
  "id": "insp_xyz789",
  "content": "Write an article about Docker",
  "tags": ["Docker", "Containers"],
  "created_at": "2024-01-15T11:00:00"
}
```

**Error Responses**:
- 400: Validation error (invalid content or tags)
- 500: Storage error

---

## Articles

### List Articles

#### GET /articles

Retrieve all articles with optional status-based filtering.

**Query Parameters**:
- `status` (optional): Filter by status. Values: `draft`, `review`, `published`

**Example Request**:
```bash
# List all articles
curl http://localhost:8000/api/articles

# Filter by status
curl "http://localhost:8000/api/articles?status=published"
```

**Response**: 200 OK
```json
[
  {
    "id": "art_abc123",
    "title": "Python Async Programming Guide",
    "inspiration_id": "insp_xyz789",
    "outline": {
      "sections": [
        {
          "title": "Introduction",
          "subsections": ["What is async?", "Why use async?"]
        }
      ]
    },
    "content": {
      "Introduction": "Async programming allows..."
    },
    "status": "draft",
    "created_at": "2024-01-15T10:30:00",
    "published_at": null,
    "version_count": 0
  }
]
```

**Error Responses**:
- 500: Storage error

---

### Get Article Details

#### GET /articles/{article_id}

Retrieve detailed information about a specific article.

**Path Parameters**:
- `article_id`: Unique article identifier

**Example Request**:
```bash
curl http://localhost:8000/api/articles/art_abc123
```

**Response**: 200 OK
```json
{
  "id": "art_abc123",
  "title": "Python Async Programming Guide",
  "inspiration_id": "insp_xyz789",
  "outline": {
    "sections": [...]
  },
  "content": {
    "Introduction": "Content here..."
  },
  "status": "draft",
  "created_at": "2024-01-15T10:30:00",
  "published_at": null,
  "version_count": 2
}
```

**Error Responses**:
- 404: Article not found
- 500: Storage error

---

### Update Article Content

#### PUT /articles/{article_id}/content

Update the content sections of an article.

**Path Parameters**:
- `article_id`: Unique article identifier

**Request Body**:
```json
{
  "sections": {
    "Introduction": "Updated introduction content...",
    "Core Concepts": "Updated core concepts content..."
  }
}
```

**Example Request**:
```bash
curl -X PUT http://localhost:8000/api/articles/art_abc123/content \
  -H "Content-Type: application/json" \
  -d '{
    "sections": {
      "Introduction": "New content here..."
    }
  }'
```

**Response**: 200 OK
```json
{
  "id": "art_abc123",
  "title": "Python Async Programming Guide",
  "content": {
    "Introduction": "New content here..."
  },
  ...
}
```

**Error Responses**:
- 400: Validation error (invalid sections)
- 404: Article not found
- 500: Storage error

---

### Update Article Status

#### PUT /articles/{article_id}/status

Update the status of an article.

**Path Parameters**:
- `article_id`: Unique article identifier

**Request Body**:
```json
{
  "status": "published"
}
```

**Valid Status Values**:
- `draft`: Article is in draft state
- `review`: Article is under review
- `published`: Article is published (sets `published_at` timestamp)

**Example Request**:
```bash
curl -X PUT http://localhost:8000/api/articles/art_abc123/status \
  -H "Content-Type: application/json" \
  -d '{"status": "published"}'
```

**Response**: 200 OK
```json
{
  "id": "art_abc123",
  "status": "published",
  "published_at": "2024-01-15T12:00:00",
  ...
}
```

**Error Responses**:
- 400: Invalid status value
- 404: Article not found
- 500: Storage error

---

### Export Article

#### GET /articles/{article_id}/export

Export an article's content as a markdown file.

**Path Parameters**:
- `article_id`: Unique article identifier

**Example Request**:
```bash
curl http://localhost:8000/api/articles/art_abc123/export -o article.md
```

**Response**: 200 OK
```
Content-Type: text/markdown
Content-Disposition: attachment; filename="art_abc123.md"

# Python Async Programming Guide

**Status:** published
**Created:** 2024-01-15T10:30:00
**Published:** 2024-01-15T12:00:00

## Outline

### Introduction
- What is async?
- Why use async?

## Content

### Introduction

Async programming allows...
```

**Error Responses**:
- 404: Article not found
- 500: Storage error

---

## Content Generation (with WebSocket Support)

These endpoints support real-time progress updates via WebSocket. Include the `client_id` query parameter to receive updates.

### Generate Outline

#### POST /articles/{article_id}/generate-outline

Generate an outline for an article based on its inspiration.

**Path Parameters**:
- `article_id`: Unique article identifier

**Query Parameters**:
- `client_id` (optional): WebSocket client ID for real-time updates

**Example Request**:
```bash
# Without WebSocket
curl -X POST http://localhost:8000/api/articles/art_abc123/generate-outline

# With WebSocket
curl -X POST "http://localhost:8000/api/articles/art_abc123/generate-outline?client_id=client_xyz"
```

**Response**: 200 OK
```json
{
  "id": "art_abc123",
  "outline": {
    "sections": [
      {
        "title": "Introduction",
        "subsections": ["What is async?", "Why use async?"]
      },
      {
        "title": "Core Concepts",
        "subsections": ["Event Loop", "Coroutines", "Tasks"]
      }
    ]
  },
  ...
}
```

**WebSocket Messages** (if `client_id` provided):
1. Progress: `{"type": "progress", "data": {"stage": "Generating outline..."}}`
2. Complete: `{"type": "complete", "data": {}}`

**Error Responses**:
- 404: Article or inspiration not found
- 500: Generation error

---

### Generate Content

#### POST /articles/{article_id}/generate-content

Generate content for an article with WebSocket streaming.

**Path Parameters**:
- `article_id`: Unique article identifier

**Query Parameters**:
- `client_id` (optional): WebSocket client ID for real-time updates

**Request Body**:
```json
{
  "section_titles": ["Introduction", "Core Concepts"]
}
```

**Validation Rules**:
- `section_titles`: Optional array of section titles. If not provided, generates all sections.

**Example Request**:
```bash
# Generate all sections
curl -X POST http://localhost:8000/api/articles/art_abc123/generate-content \
  -H "Content-Type: application/json" \
  -d '{}'

# Generate specific sections with WebSocket
curl -X POST "http://localhost:8000/api/articles/art_abc123/generate-content?client_id=client_xyz" \
  -H "Content-Type: application/json" \
  -d '{"section_titles": ["Introduction"]}'
```

**Response**: 200 OK
```json
{
  "id": "art_abc123",
  "content": {
    "Introduction": "Generated content for introduction...",
    "Core Concepts": "Generated content for core concepts..."
  },
  ...
}
```

**WebSocket Messages** (if `client_id` provided):
1. Progress: `{"type": "progress", "data": {"stage": "Generating section 1 of 2: Introduction", "percentage": 50}}`
2. Content: `{"type": "content", "data": {"section_title": "Introduction", "content": "..."}}`
3. Progress: `{"type": "progress", "data": {"stage": "Generating section 2 of 2: Core Concepts", "percentage": 100}}`
4. Content: `{"type": "content", "data": {"section_title": "Core Concepts", "content": "..."}}`
5. Complete: `{"type": "complete", "data": {}}`

**Error Responses**:
- 400: Article has no outline
- 404: Article not found
- 500: Generation error

---

### Optimize Content

#### POST /articles/{article_id}/optimize

Optimize article content with version preservation.

**Path Parameters**:
- `article_id`: Unique article identifier

**Query Parameters**:
- `client_id` (optional): WebSocket client ID for real-time updates

**Request Body**:
```json
{
  "optimization_type": "general"
}
```

**Valid Optimization Types**:
- `general`: General content improvement
- `grammar`: Grammar and spelling corrections
- `style`: Writing style improvements
- `readability`: Readability enhancements

**Example Request**:
```bash
curl -X POST http://localhost:8000/api/articles/art_abc123/optimize \
  -H "Content-Type: application/json" \
  -d '{"optimization_type": "grammar"}'
```

**Response**: 200 OK
```json
{
  "id": "art_abc123",
  "content": {
    "Introduction": "Optimized content..."
  },
  "version_count": 1,
  ...
}
```

**Note**: The previous version is automatically saved to the article's version history.

**WebSocket Messages** (if `client_id` provided):
1. Progress: `{"type": "progress", "data": {"stage": "Optimizing content..."}}`
2. Progress: `{"type": "progress", "data": {"stage": "Optimizing section 1 of 2: Introduction", "percentage": 50}}`
3. Complete: `{"type": "complete", "data": {}}`

**Error Responses**:
- 400: Article has no content to optimize
- 404: Article not found
- 500: Optimization error

---

## Rate Limiting

Currently, there is no rate limiting implemented. This may be added in future versions.

## CORS

CORS is configured via the `CORS_ORIGINS` environment variable. By default, it allows:
- `http://localhost:3000`
- `http://localhost:8000`

## Error Handling

The API implements graceful degradation:
- If WebSocket fails, operations continue without real-time updates
- If logging fails, operations continue with degraded logging
- All errors are logged with structured logging for debugging

## Versioning

The API is currently at version 1.0. Future versions may introduce breaking changes with appropriate versioning in the URL path (e.g., `/api/v2/`).
