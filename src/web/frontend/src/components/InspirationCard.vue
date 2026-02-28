<template>
  <div 
    class="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6 border border-gray-200"
    :class="{ 'cursor-pointer': clickable }"
    @click="handleClick"
  >
    <!-- Inspiration Content -->
    <div class="mb-4">
      <p class="text-gray-800 text-base leading-relaxed line-clamp-3">
        {{ inspiration.content }}
      </p>
    </div>

    <!-- Tags -->
    <div v-if="inspiration.tags && inspiration.tags.length > 0" class="mb-3">
      <div class="flex flex-wrap gap-2">
        <span
          v-for="tag in inspiration.tags"
          :key="tag"
          class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-800 hover:bg-primary-200 transition-colors"
          @click.stop="handleTagClick(tag)"
        >
          {{ tag }}
        </span>
      </div>
    </div>

    <!-- Metadata Footer -->
    <div class="flex items-center justify-between text-sm text-gray-500 pt-3 border-t border-gray-100">
      <div class="flex items-center">
        <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <span>{{ formattedDate }}</span>
      </div>
      
      <div class="flex items-center space-x-2">
        <button
          v-if="showActions"
          @click.stop="$emit('create-article', inspiration)"
          class="text-primary-600 hover:text-primary-800 font-medium transition-colors"
          :title="$t('inspirations.createArticle')"
        >
          {{ $t('inspirations.createArticle') }}
        </button>
        <button
          v-if="showActions"
          @click.stop="$emit('delete', inspiration)"
          class="text-red-600 hover:text-red-800 font-medium transition-colors"
          :title="$t('common.delete')"
        >
          {{ $t('common.delete') }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

/**
 * InspirationCard Component
 * 
 * Displays a single inspiration with its content, tags, and metadata.
 * Supports click interactions and tag filtering.
 * 
 * Validates Requirements: 3.1, 3.3, 3.5
 */

const { t: $t } = useI18n()

const props = defineProps({
  inspiration: {
    type: Object,
    required: true,
    validator: (value) => {
      return value && typeof value.content === 'string' && value.id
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

const emit = defineEmits(['click', 'tag-click', 'create-article', 'delete'])

/**
 * Format the creation date for display
 */
const formattedDate = computed(() => {
  if (!props.inspiration.created_at) {
    return $t('common.unknownDate')
  }
  
  try {
    const date = new Date(props.inspiration.created_at)
    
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
    emit('click', props.inspiration)
  }
}

/**
 * Handle tag click
 */
function handleTagClick(tag) {
  emit('tag-click', tag)
}
</script>

<style scoped>
/* Line clamp utility for truncating text */
.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
