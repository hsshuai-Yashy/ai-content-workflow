# Article Management Components

This document describes the article management components implemented for Task 21.

## Components Created

### 1. ArticleCard.vue

A reusable card component for displaying individual articles with their metadata and status.

**Features:**
- Displays article title, status badge, and content preview
- Shows outline and content status indicators
- Displays creation date with relative formatting
- Status update buttons (Draft, Review, Publish)
- Click interaction for viewing article details
- Responsive design with Tailwind CSS

**Props:**
- `article` (Object, required): The article object to display
- `clickable` (Boolean, default: true): Whether the card is clickable
- `showActions` (Boolean, default: true): Whether to show action buttons

**Events:**
- `click`: Emitted when card is clicked (passes article object)
- `status-update`: Emitted when status button is clicked (passes { article, newStatus })

**Status Badge Colors:**
- Draft: Gray background
- In Review: Blue background
- Published: Green background

**Validates Requirements:** 3.2, 3.6, 3.7

### 2. ArticleList.vue

The main component for displaying and managing a list of articles with filtering capabilities.

**Features:**
- Grid layout for article cards (responsive: 1/2/3 columns)
- Status filter UI with buttons for each status
- Status statistics display (count per status)
- Loading state with spinner
- Empty state with helpful messages
- Error display with dismiss button
- Automatic article fetching on mount
- Status update handling

**Props:**
None (uses Pinia store directly)

**Events:**
- `article-click`: Emitted when an article card is clicked (passes article object)

**Status Filters:**
- All Articles: Shows all articles
- Draft: Shows only draft articles
- In Review: Shows only review articles
- Published: Shows only published articles

**Validates Requirements:** 3.2, 3.6, 3.7

### 3. ArticlesView.vue (Updated)

Updated the main articles view to use the ArticleList component.

**Features:**
- Container layout with proper spacing
- Handles article click events
- Placeholder for future navigation to article detail view

**Validates Requirements:** 3.2, 3.6, 3.7

## Integration with Pinia Store

Both components integrate with the `useArticleStore` from Task 19:

**Store Features Used:**
- `articles`: Array of all articles
- `draftArticles`: Computed property for draft articles
- `reviewArticles`: Computed property for review articles
- `publishedArticles`: Computed property for published articles
- `getArticlesByStatus`: Function to filter articles by status
- `loading`: Loading state
- `error`: Error state
- `fetchArticles()`: Fetch all articles from API
- `updateStatus()`: Update article status
- `clearError()`: Clear error state

## Testing

Comprehensive unit tests have been created for both components:

### ArticleCard.test.js

Tests cover:
- Rendering article title and content
- Status badge display for all statuses
- Outline and content indicators
- Content preview and truncation
- Date formatting (relative and absolute)
- Click event emission
- Status update event emission
- Conditional rendering based on props
- Edge cases (invalid dates, empty content, etc.)

**Test Count:** 20+ test cases

### ArticleList.test.js

Tests cover:
- Header and statistics display
- Loading state
- Empty state (with and without filters)
- Article card rendering
- Status filtering (all statuses)
- Filter clearing
- Article click event propagation
- Status update handling
- Error display and dismissal
- Article count display

**Test Count:** 15+ test cases

## Styling

Both components use Tailwind CSS for styling:

**Design System:**
- Primary color: Blue (primary-600, primary-700, etc.)
- Status colors: Gray (draft), Blue (review), Green (published)
- Shadows: md for cards, lg on hover
- Transitions: Smooth color and shadow transitions
- Responsive: Mobile-first grid layout
- Typography: Clear hierarchy with proper font sizes and weights

## Usage Example

```vue
<template>
  <div class="container mx-auto px-4 py-8">
    <!-- Use ArticleList component -->
    <ArticleList @article-click="handleArticleClick" />
  </div>
</template>

<script setup>
import ArticleList from '@/components/ArticleList.vue'

function handleArticleClick(article) {
  console.log('Article clicked:', article.id)
  // Navigate to article detail view
}
</script>
```

## Future Enhancements

The following features could be added in future tasks:

1. **Search functionality**: Add text search for article titles
2. **Sorting options**: Sort by date, title, or status
3. **Bulk actions**: Select multiple articles for batch operations
4. **Pagination**: Handle large numbers of articles
5. **Article creation**: Add "New Article" button and form
6. **Quick preview**: Show article preview in a modal
7. **Drag and drop**: Reorder articles or change status by dragging
8. **Export options**: Export multiple articles at once

## Requirements Validation

This implementation validates the following requirements from the spec:

- **Requirement 3.2**: "THE Web_Interface SHALL display a list of all articles with their status and metadata"
  - ✅ ArticleList displays all articles with status badges and metadata

- **Requirement 3.6**: "THE Web_Interface SHALL support filtering articles by status"
  - ✅ Status filter UI with buttons for draft, review, and published

- **Requirement 3.7**: "THE Web_Interface SHALL display articles in a card-based layout with preview information"
  - ✅ ArticleCard component with title, status, content preview, and metadata

## Files Created

1. `src/components/ArticleCard.vue` - Individual article card component
2. `src/components/ArticleList.vue` - Article list with filtering
3. `src/components/__tests__/ArticleCard.test.js` - ArticleCard tests
4. `src/components/__tests__/ArticleList.test.js` - ArticleList tests
5. `src/views/ArticlesView.vue` - Updated to use ArticleList

## Dependencies

- Vue 3.3+ (Composition API)
- Pinia 2.1+ (State management)
- Tailwind CSS 3.3+ (Styling)
- Vue Router 4.2+ (Navigation)
- Vitest 0.34+ (Testing)
- @vue/test-utils 2.4+ (Component testing)

## Notes

- Components follow Vue 3 Composition API best practices
- All components are fully typed with JSDoc comments
- Tests use Vitest and @vue/test-utils
- Styling is consistent with existing InspirationCard/InspirationList components
- Components are designed to be reusable and maintainable
