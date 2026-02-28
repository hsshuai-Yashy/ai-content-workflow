<template>
  <div 
    class="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6 border border-gray-200"
    :class="{ 'cursor-pointer': clickable }"
    @click="handleClick"
  >
    <!-- Article Header -->
    <div class="mb-4">
      <div class="flex items-start justify-between mb-2">
        <h3 class="text-xl font-semibold text-gray-900 flex-1 mr-3">
          {{ article.title }}
        </h3>
        
        <!-- Status Badge -->
        <span
          class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold flex-shrink-0"
          :class="statusClasses"
        >
          {{ statusLabel }}
        </span>
      </div>
      
      <!-- Article Preview -->
      <p v-if="contentPreview" class="text-gray-600 text-sm leading-relaxed line-clamp-2">
        {{ contentPreview }}
      </p>
      <p v-else class="text-gray-400 text-sm italic">
        {{ $t('articles.noContent') }}
      </p>
    </div>

    <!-- Article Metadata -->
    <div class="mb-4 flex flex-wrap gap-3 text-sm text-gray-500">
      <!-- Outline Status -->
      <div class="flex items-center">
        <svg 
          class="w-4 h-4 mr-1.5" 
          :class="hasOutline ? 'text-green-500' : 'text-gray-400'"
          fill="currentColor" 
          viewBox="0 0 20 20"
        >
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
        </svg>
        <span>{{ hasOutline ? $t('articles.outlineReady') : $t('articles.noOutline') }}</span>
      </div>
      
      <!-- Content Status -->
      <div class="flex items-center">
        <svg 
          class="w-4 h-4 mr-1.5" 
          :class="hasContent ? 'text-green-500' : 'text-gray-400'"
          fill="currentColor" 
          viewBox="0 0 20 20"
        >
          <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4z" clip-rule="evenodd" />
        </svg>
        <span>{{ contentSummary }}</span>
      </div>
      
      <!-- Created Date -->
      <div class="flex items-center">
        <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <span>{{ formattedDate }}</span>
      </div>
    </div>

    <!-- Action Buttons -->
    <div v-if="showActions" class="flex items-center justify-between pt-4 border-t border-gray-100">
      <!-- Status Update Buttons -->
      <div class="flex items-center space-x-2">
        <button
          v-if="article.status !== 'draft'"
          @click.stop="handleStatusUpdate('draft')"
          class="px-3 py-1.5 text-xs font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
          :disabled="loading"
          :title="$t('articles.moveToDraft')"
        >
          {{ $t('articles.statuses.draft') }}
        </button>
        <button
          v-if="article.status !== 'review'"
          @click.stop="handleStatusUpdate('review')"
          class="px-3 py-1.5 text-xs font-medium text-blue-700 bg-blue-100 rounded-md hover:bg-blue-200 transition-colors"
          :disabled="loading"
          :title="$t('articles.moveToReview')"
        >
          {{ $t('articles.statuses.review') }}
        </button>
        <button
          v-if="article.status !== 'published'"
          @click.stop="handleStatusUpdate('published')"
          class="px-3 py-1.5 text-xs font-medium text-green-700 bg-green-100 rounded-md hover:bg-green-200 transition-colors"
          :disabled="loading"
          :title="$t('articles.publishArticle')"
        >
          {{ $t('articles.publish') }}
        </button>
      </div>
      
      <!-- View/Edit and Delete Buttons -->
      <div class="flex items-center space-x-2">
        <button
          @click.stop="handleClick"
          class="px-3 py-1.5 text-xs font-medium text-primary-700 bg-primary-50 rounded-md hover:bg-primary-100 transition-colors"
        >
          {{ $t('articles.viewDetails') }} →
        </button>
        <button
          @click.stop="handleDelete"
          class="px-3 py-1.5 text-xs font-medium text-red-600 bg-red-50 rounded-md hover:bg-red-100 transition-colors"
          :title="$t('common.delete')"
        >
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'

/**
 * ArticleCard Component
 * 
 * Displays a single article with its title, status, metadata, and action buttons.
 * Supports status updates and click interactions.
 * 
 * Validates Requirements: 3.2, 3.6, 3.7
 */

const { t: $t } = useI18n()

const props = defineProps({
  article: {
    type: Object,
    required: true,
    validator: (value) => {
      return value && typeof value.title === 'string' && value.id && value.status
    }
  },
  clickable: {
    type: Boolean,
    default: true
  },
  showActions: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['click', 'status-update', 'delete'])

const loading = ref(false)

/**
 * Check if article has outline
 */
const hasOutline = computed(() => {
  return props.article.outline && 
         props.article.outline.sections && 
         props.article.outline.sections.length > 0
})

/**
 * Check if article has content
 */
const hasContent = computed(() => {
  return props.article.content && 
         Object.keys(props.article.content).length > 0
})

/**
 * Get content preview from first section
 */
const contentPreview = computed(() => {
  if (!hasContent.value) {
    return null
  }
  
  // Get first section content
  const firstSection = Object.values(props.article.content)[0]
  if (!firstSection || typeof firstSection !== 'string') {
    return null
  }
  
  // Truncate to ~150 characters
  const maxLength = 150
  if (firstSection.length <= maxLength) {
    return firstSection
  }
  
  return firstSection.substring(0, maxLength).trim() + '...'
})

/**
 * Get content summary text
 */
const contentSummary = computed(() => {
  if (!hasContent.value) {
    return $t('articles.noContent')
  }
  
  const sectionCount = Object.keys(props.article.content).length
  return `${sectionCount} ${sectionCount === 1 ? $t('articles.section') : $t('articles.sections')}`
})

/**
 * Get status label
 */
const statusLabel = computed(() => {
  const statusKey = props.article.status
  return $t(`articles.statuses.${statusKey}`)
})

/**
 * Get status badge classes
 */
const statusClasses = computed(() => {
  const classes = {
    draft: 'bg-gray-100 text-gray-800',
    review: 'bg-blue-100 text-blue-800',
    published: 'bg-green-100 text-green-800'
  }
  
  return classes[props.article.status] || 'bg-gray-100 text-gray-800'
})

/**
 * Format the creation date for display
 */
const formattedDate = computed(() => {
  if (!props.article.created_at) {
    return $t('common.unknownDate')
  }
  
  try {
    const date = new Date(props.article.created_at)
    
    // Check if date is valid
    if (isNaN(date.getTime())) {
      return $t('common.invalidDate')
    }
    
    // Format as relative time if recent, otherwise as date
    const now = new Date()
    const diffMs = now - date
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
    
    if (diffDays === 0) {
      return $t('common.today')
    } else if (diffDays === 1) {
      return $t('common.yesterday')
    } else if (diffDays < 7) {
      return $t('common.daysAgo', { count: diffDays })
    } else {
      // Format as date
      return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }
  } catch (error) {
    console.error('Error formatting date:', error)
    return $t('common.unknownDate')
  }
})

/**
 * Handle card click
 */
function handleClick() {
  if (props.clickable) {
    emit('click', props.article)
  }
}

/**
 * Handle status update
 */
async function handleStatusUpdate(newStatus) {
  if (loading.value) {
    return
  }
  
  loading.value = true
  
  try {
    emit('status-update', {
      article: props.article,
      newStatus
    })
  } finally {
    // Reset loading after a short delay to prevent rapid clicks
    setTimeout(() => {
      loading.value = false
    }, 500)
  }
}

/**
 * Handle delete button click
 */
function handleDelete() {
  emit('delete', props.article)
}
</script>

<style scoped>
/* Line clamp utility for truncating text */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
