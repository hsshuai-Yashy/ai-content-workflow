<template>
  <div class="article-editor bg-white rounded-lg shadow-md">
    <!-- Editor Header -->
    <div class="border-b border-gray-200 p-6">
      <div class="flex items-start justify-between mb-4">
        <div class="flex-1">
          <h2 class="text-2xl font-bold text-gray-900 mb-2">
            {{ article.title }}
          </h2>
          <div class="flex items-center space-x-4 text-sm text-gray-600">
            <span class="flex items-center">
              <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {{ formattedDate }}
            </span>
            <span 
              class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold"
              :class="statusClasses"
            >
              {{ statusLabel }}
            </span>
            <span v-if="article.version_count > 0" class="flex items-center">
              <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {{ article.version_count }} {{ article.version_count === 1 ? $t('articles.version') : $t('articles.versions') }}
            </span>
          </div>
        </div>
        
        <!-- Action Buttons -->
        <div class="flex items-center space-x-3">
          <button
            @click="toggleVersionHistory"
            :disabled="article.version_count === 0"
            class="px-4 py-2 text-sm font-medium rounded-md transition-colors"
            :class="article.version_count === 0 
              ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
            :title="$t('articles.versionHistory')"
          >
            <svg class="w-4 h-4 inline-block mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {{ $t('articles.history') }}
          </button>
          
          <button
            @click="handleOptimize"
            :disabled="!hasContent || loading || optimizing"
            class="px-4 py-2 text-sm font-medium text-white rounded-md transition-colors"
            :class="!hasContent || loading || optimizing
              ? 'bg-purple-300 cursor-not-allowed'
              : 'bg-purple-600 hover:bg-purple-700'"
            :title="$t('articles.optimizeContent')"
          >
            <svg 
              v-if="optimizing"
              class="animate-spin w-4 h-4 inline-block mr-1.5" 
              fill="none" 
              viewBox="0 0 24 24"
            >
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <svg v-else class="w-4 h-4 inline-block mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            {{ optimizing ? $t('articles.optimizing') : $t('articles.optimize') }}
          </button>
          
          <button
            @click="handleSave"
            :disabled="!hasChanges || loading || saving"
            class="px-4 py-2 text-sm font-medium text-white rounded-md transition-colors"
            :class="!hasChanges || loading || saving
              ? 'bg-primary-300 cursor-not-allowed'
              : 'bg-primary-600 hover:bg-primary-700'"
            :title="$t('common.save')"
          >
            <svg 
              v-if="saving"
              class="animate-spin w-4 h-4 inline-block mr-1.5" 
              fill="none" 
              viewBox="0 0 24 24"
            >
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <svg v-else class="w-4 h-4 inline-block mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4" />
            </svg>
            {{ saving ? $t('articles.saving') : $t('common.save') }}
          </button>
        </div>
      </div>
      
      <!-- Success/Error Messages -->
      <div v-if="successMessage" class="mt-4 bg-green-50 border border-green-200 rounded-md p-3 flex items-start">
        <svg class="w-5 h-5 text-green-600 mt-0.5 mr-2 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
        </svg>
        <p class="text-sm text-green-800">{{ successMessage }}</p>
      </div>
      
      <div v-if="errorMessage" class="mt-4 bg-red-50 border border-red-200 rounded-md p-3 flex items-start">
        <svg class="w-5 h-5 text-red-600 mt-0.5 mr-2 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
        </svg>
        <div class="flex-1">
          <p class="text-sm text-red-800">{{ errorMessage }}</p>
        </div>
        <button @click="errorMessage = null" class="text-red-600 hover:text-red-800 ml-2">
          <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
          </svg>
        </button>
      </div>
    </div>

    <!-- Version History Sidebar -->
    <div 
      v-if="showVersionHistory"
      class="border-b border-gray-200 bg-gray-50 p-6"
    >
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-semibold text-gray-900">{{ $t('articles.versionHistory') }}</h3>
        <button
          @click="showVersionHistory = false"
          class="text-gray-500 hover:text-gray-700"
        >
          <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
          </svg>
        </button>
      </div>
      
      <div class="space-y-3">
        <!-- Current Version -->
        <div class="bg-white rounded-md p-4 border-2 border-primary-500">
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm font-semibold text-primary-700">{{ $t('articles.currentVersion') }}</span>
            <span class="text-xs text-gray-500">{{ formattedDate }}</span>
          </div>
          <p class="text-sm text-gray-600">
            {{ getSectionCount(article.content) }} {{ getSectionCount(article.content) === 1 ? $t('articles.section') : $t('articles.sections') }}
          </p>
        </div>
        
        <!-- Previous Versions -->
        <div 
          v-for="(version, index) in displayedVersions"
          :key="index"
          class="bg-white rounded-md p-4 border border-gray-200 hover:border-gray-300 transition-colors"
        >
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm font-medium text-gray-700">{{ $t('articles.version') }} {{ article.version_count - index }}</span>
            <span class="text-xs text-gray-500">{{ getVersionTimestamp(index) }}</span>
          </div>
          <div class="flex items-center justify-between">
            <p class="text-sm text-gray-600">
              {{ getSectionCount(version.sections) }} {{ getSectionCount(version.sections) === 1 ? $t('articles.section') : $t('articles.sections') }}
            </p>
            <button
              @click="handleRevert(index)"
              :disabled="reverting"
              class="px-3 py-1 text-xs font-medium text-primary-700 bg-primary-50 rounded hover:bg-primary-100 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {{ reverting ? $t('articles.reverting') : $t('articles.revert') }}
            </button>
          </div>
        </div>
        
        <!-- No versions message -->
        <div v-if="article.version_count === 0" class="text-center py-6 text-gray-500 text-sm">
          {{ $t('articles.noPreviousVersions') }}
        </div>
      </div>
    </div>

    <!-- Content Editor -->
    <div class="p-6">
      <div v-if="!hasContent" class="text-center py-12 text-gray-500">
        <svg class="mx-auto h-12 w-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <p class="text-lg font-medium">{{ $t('articles.noContentYetEditor') }}</p>
        <p class="text-sm mt-2">{{ $t('articles.generateContentToStart') }}</p>
      </div>
      
      <div v-else class="space-y-6">
        <!-- Section Editors -->
        <div
          v-for="(content, sectionTitle) in editableSections"
          :key="sectionTitle"
          class="border border-gray-200 rounded-lg overflow-hidden"
        >
          <!-- Section Header -->
          <div class="bg-gray-50 px-4 py-3 border-b border-gray-200">
            <h3 class="text-lg font-semibold text-gray-900">{{ sectionTitle }}</h3>
          </div>
          
          <!-- Section Content Editor -->
          <div class="p-4">
            <textarea
              v-model="editableSections[sectionTitle]"
              @input="handleContentChange"
              class="w-full min-h-[200px] p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-y font-mono text-sm"
              :placeholder="$t('articles.enterContent') + ` ${sectionTitle}...`"
            ></textarea>
            
            <!-- Character count -->
            <div class="mt-2 text-xs text-gray-500 text-right">
              {{ content.length }} {{ $t('articles.characters') }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useArticleStore } from '@/stores/articles'

/**
 * ArticleEditor Component
 * 
 * Rich text editor for editing article content with version history support.
 * Features:
 * - Edit content sections with textarea editors
 * - Save button to persist changes
 * - Optimize button to trigger AI optimization
 * - Version history display with timestamps
 * - Revert to previous version functionality
 * 
 * Validates Requirements: 4.1, 4.2, 4.3, 4.5, 4.6
 */

const { t: $t } = useI18n()

const props = defineProps({
  article: {
    type: Object,
    required: true,
    validator: (value) => {
      return value && value.id && value.title
    }
  }
})

const emit = defineEmits(['saved', 'optimized', 'reverted'])

// Store
const store = useArticleStore()

// Component state
const editableSections = ref({})
const originalSections = ref({})
const loading = ref(false)
const saving = ref(false)
const optimizing = ref(false)
const reverting = ref(false)
const showVersionHistory = ref(false)
const successMessage = ref(null)
const errorMessage = ref(null)

/**
 * Check if article has content
 */
const hasContent = computed(() => {
  return props.article.content && 
         Object.keys(props.article.content).length > 0
})

/**
 * Check if there are unsaved changes
 */
const hasChanges = computed(() => {
  if (!hasContent.value) {
    return false
  }
  
  // Compare current editable sections with original
  for (const [title, content] of Object.entries(editableSections.value)) {
    if (originalSections.value[title] !== content) {
      return true
    }
  }
  
  return false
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
 * Format the creation date
 */
const formattedDate = computed(() => {
  if (!props.article.created_at) {
    return 'Unknown date'
  }
  
  try {
    const date = new Date(props.article.created_at)
    
    if (isNaN(date.getTime())) {
      return 'Invalid date'
    }
    
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch (error) {
    console.error('Error formatting date:', error)
    return 'Unknown date'
  }
})

/**
 * Get displayed versions (limited to last 10)
 */
const displayedVersions = computed(() => {
  // Note: The backend doesn't currently expose content_versions in the API
  // This is a placeholder for when that functionality is added
  // For now, we'll show a message based on version_count
  return []
})

/**
 * Get section count from content object
 */
function getSectionCount(content) {
  if (!content) {
    return 0
  }
  
  if (typeof content === 'object') {
    return Object.keys(content).length
  }
  
  return 0
}

/**
 * Get version timestamp (placeholder)
 */
function getVersionTimestamp(index) {
  // This is a placeholder - actual timestamps would come from the backend
  const now = new Date()
  const hoursAgo = (index + 1) * 2
  const versionDate = new Date(now.getTime() - hoursAgo * 60 * 60 * 1000)
  
  return versionDate.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

/**
 * Initialize editable sections from article content
 */
function initializeEditableSections() {
  if (hasContent.value) {
    // Deep copy the content
    editableSections.value = { ...props.article.content }
    originalSections.value = { ...props.article.content }
  } else {
    editableSections.value = {}
    originalSections.value = {}
  }
}

/**
 * Handle content change in editor
 */
function handleContentChange() {
  // Clear any success messages when user starts editing
  if (successMessage.value) {
    successMessage.value = null
  }
}

/**
 * Handle save button click
 * Validates Requirements: 4.2
 */
async function handleSave() {
  if (!hasChanges.value || saving.value) {
    return
  }
  
  saving.value = true
  errorMessage.value = null
  successMessage.value = null
  
  try {
    // Call the store to update content
    await store.updateContent(props.article.id, editableSections.value)
    
    // Update original sections to match saved content
    originalSections.value = { ...editableSections.value }
    
    successMessage.value = $t('articles.contentSavedSuccessfully')
    
    // Clear success message after 3 seconds
    setTimeout(() => {
      successMessage.value = null
    }, 3000)
    
    emit('saved', props.article)
  } catch (error) {
    console.error('Failed to save content:', error)
    errorMessage.value = error.message || $t('articles.failedToSave')
  } finally {
    saving.value = false
  }
}

/**
 * Handle optimize button click
 * Validates Requirements: 4.3, 4.4
 */
async function handleOptimize() {
  if (!hasContent.value || optimizing.value) {
    return
  }
  
  // Confirm if there are unsaved changes
  if (hasChanges.value) {
    const confirmed = confirm($t('articles.unsavedChanges'))
    
    if (!confirmed) {
      return
    }
  }
  
  optimizing.value = true
  errorMessage.value = null
  successMessage.value = null
  
  try {
    // Call the store to optimize content
    await store.optimizeContent(props.article.id, 'general')
    
    // Reinitialize editable sections with optimized content
    initializeEditableSections()
    
    successMessage.value = $t('articles.contentOptimizedSuccessfully')
    
    // Clear success message after 3 seconds
    setTimeout(() => {
      successMessage.value = null
    }, 3000)
    
    emit('optimized', props.article)
  } catch (error) {
    console.error('Failed to optimize content:', error)
    errorMessage.value = error.message || $t('articles.failedToOptimize')
  } finally {
    optimizing.value = false
  }
}

/**
 * Handle revert to previous version
 * Validates Requirements: 4.6
 */
async function handleRevert(versionIndex) {
  if (reverting.value) {
    return
  }
  
  // Confirm revert action
  const confirmed = confirm($t('articles.confirmRevert', { version: props.article.version_count - versionIndex }))
  
  if (!confirmed) {
    return
  }
  
  reverting.value = true
  errorMessage.value = null
  successMessage.value = null
  
  try {
    // Note: The backend doesn't currently have a revert endpoint
    // This would need to be implemented in the backend API
    // For now, show an error message
    errorMessage.value = $t('articles.revertNotAvailable')
    
    // TODO: Implement revert API call when backend supports it
    // const versionContent = displayedVersions.value[versionIndex].sections
    // await store.updateContent(props.article.id, versionContent)
    // initializeEditableSections()
    // successMessage.value = `Reverted to version ${props.article.version_count - versionIndex}`
    // emit('reverted', props.article)
  } catch (error) {
    console.error('Failed to revert content:', error)
    errorMessage.value = error.message || $t('articles.failedToSave')
  } finally {
    reverting.value = false
  }
}

/**
 * Toggle version history display
 */
function toggleVersionHistory() {
  if (props.article.version_count === 0) {
    return
  }
  
  showVersionHistory.value = !showVersionHistory.value
}

/**
 * Watch for article changes and reinitialize
 */
watch(
  () => props.article,
  () => {
    initializeEditableSections()
  },
  { deep: true }
)

/**
 * Initialize on mount
 */
onMounted(() => {
  initializeEditableSections()
})
</script>

<style scoped>
/* Custom scrollbar for textareas */
textarea::-webkit-scrollbar {
  width: 8px;
}

textarea::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

textarea::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 4px;
}

textarea::-webkit-scrollbar-thumb:hover {
  background: #555;
}
</style>
