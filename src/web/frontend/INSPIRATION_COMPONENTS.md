# Inspiration Management Components

This document describes the inspiration management components implemented in Task 20.

## Components Created

### 1. InspirationCard.vue

A reusable card component for displaying individual inspirations.

**Features:**
- Displays inspiration content with line clamping (3 lines max)
- Shows tags as clickable badges
- Displays formatted creation date (relative time for recent, absolute for older)
- Supports click interactions on card and tags
- Optional "Create Article" action button
- Responsive design with hover effects
- Tailwind CSS styling

**Props:**
- `inspiration` (Object, required): The inspiration data
- `clickable` (Boolean, default: true): Whether the card is clickable
- `showActions` (Boolean, default: true): Whether to show action buttons

**Events:**
- `click`: Emitted when card is clicked (if clickable)
- `tag-click`: Emitted when a tag is clicked
- `create-article`: Emitted when "Create Article" button is clicked

**Validates Requirements:** 3.1, 3.3, 3.5

### 2. CreateInspirationForm.vue

A form component for creating new inspirations.

**Features:**
- Content textarea with character counter (max 5000 chars)
- Tag input with multiple ways to add tags (Enter, comma, button)
- Tag management (add, remove, prevent duplicates)
- Tag normalization (lowercase)
- Form validation
- Loading state with spinner
- Optional cancel button
- Error display
- Responsive design
- Tailwind CSS styling

**Props:**
- `loading` (Boolean, default: false): Whether the form is submitting
- `showCancel` (Boolean, default: false): Whether to show cancel button

**Events:**
- `submit`: Emitted with form data { content, tags }
- `cancel`: Emitted when cancel button is clicked

**Methods (exposed):**
- `reset()`: Resets form to initial state

**Validates Requirements:** 3.1

### 3. InspirationList.vue

The main component for managing inspirations.

**Features:**
- Displays all inspirations in a responsive grid (1/2/3 columns)
- Tag filtering UI with visual feedback
- Create new inspiration (collapsible form)
- Loading state with spinner
- Empty state with helpful message
- Error display with dismiss button
- Inspiration count display
- Filter status display
- Click to view inspiration details
- Create article from inspiration
- Wired to Pinia store (useInspirationStore)
- Tailwind CSS styling with transitions

**Events:**
- `inspiration-click`: Emitted when an inspiration is clicked
- `create-article`: Emitted when "Create Article" is clicked on a card

**State Management:**
- Uses `useInspirationStore` from Pinia
- Fetches inspirations on mount
- Handles creation, filtering, and error states

**Validates Requirements:** 3.1, 3.3, 3.5

## View Integration

### InspirationsView.vue

Updated to use the InspirationList component.

**Features:**
- Container layout with proper spacing
- Handles inspiration click events
- Handles create article events (navigates to articles view)
- Responsive design

## Store Integration

All components are integrated with the `useInspirationStore` Pinia store:

- **State:** inspirations, loading, error
- **Computed:** allTags, inspirationsByTag, getInspirationsByTags
- **Actions:** fetchInspirations, createInspiration, clearError

## Styling

All components use Tailwind CSS with:
- Primary color scheme (blue)
- Responsive breakpoints (md, lg)
- Hover and focus states
- Transitions and animations
- Shadow effects
- Consistent spacing and typography

## Testing

Created comprehensive unit tests for all components:

### InspirationCard.test.js
- Renders content and tags
- Emits events correctly
- Handles clickable/non-clickable states
- Shows/hides action buttons
- Formats dates correctly
- Handles invalid data gracefully

### CreateInspirationForm.test.js
- Renders form fields
- Validates required fields
- Emits submit with correct data
- Adds/removes tags correctly
- Prevents duplicate tags
- Normalizes tags to lowercase
- Shows character count
- Handles loading state
- Resets form correctly
- Validates content length

### InspirationList.test.js
- Renders component
- Displays inspirations from store
- Shows empty state
- Shows/hides create form
- Filters by tags
- Clears filters
- Displays all unique tags
- Emits events correctly
- Shows loading and error states
- Handles tag clicks
- Prevents duplicate filter tags

## Usage Example

```vue
<template>
  <div class="container mx-auto px-4 py-8">
    <InspirationList
      @inspiration-click="handleClick"
      @create-article="handleCreateArticle"
    />
  </div>
</template>

<script setup>
import InspirationList from '@/components/InspirationList.vue'
import { useRouter } from 'vue-router'

const router = useRouter()

function handleClick(inspiration) {
  console.log('Clicked:', inspiration)
}

function handleCreateArticle(inspiration) {
  router.push({ 
    name: 'articles',
    query: { inspiration_id: inspiration.id }
  })
}
</script>
```

## API Integration

The components integrate with the following API endpoints:

- `GET /api/inspirations?tags=tag1,tag2` - Fetch inspirations (with optional tag filter)
- `POST /api/inspirations` - Create new inspiration

Request format for creation:
```json
{
  "content": "Inspiration content here",
  "tags": ["tag1", "tag2"]
}
```

Response format:
```json
{
  "id": "uuid",
  "content": "Inspiration content here",
  "tags": ["tag1", "tag2"],
  "created_at": "2024-01-01T00:00:00Z"
}
```

## Future Enhancements

Potential improvements for future tasks:
- Inspiration detail view
- Edit inspiration functionality
- Delete inspiration functionality
- Search/filter by content
- Sort options (date, alphabetical)
- Pagination for large lists
- Bulk operations
- Export inspirations
- Rich text editor for content
- Image attachments
