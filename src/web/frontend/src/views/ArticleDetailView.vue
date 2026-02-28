<template>
  <div class="article-detail-view">
    <!-- Loading State -->
    <div v-if="loading && !article" class="flex items-center justify-center py-12">
      <div class="text-center">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
        <p class="text-gray-600">{{ $t('articles.loadingArticle') }}</p>
      </div>
    </div>

    <!-- Error State -->
    <ErrorAlert
      v-if="error"
      :visible="true"
      type="error"
      :message="error"
      :dismissible="true"
      :retryable="true"
      @dismiss="clearError"
      @retry="loadArticle"
    />

    <!-- Article Content -->
    <div v-if="article" class="space-y-6">
      <!-- Header -->
      <div class="bg-white rounded-lg shadow-md p-6 border border-gray-200">
        <div class="flex items-start justify-between">
          <div class="flex-1">
            <h1 class="text-3xl font-bold text-gray-900 mb-2">{{ article.title }}</h1>
            <div class="flex items-center space-x-4 text-sm text-gray-600">
              <span class="flex items-center">
                <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                        d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                {{ formatDate(article.created_at) }}
              </span>
              <span class="flex items-center">
                <span
                  class="px-2 py-1 text-xs font-medium rounded"
                  :class="statusClasses[article.status]"
                >
                  {{ article.status }}
                </span>
              </span>
            </div>
          </div>
          
          <!-- Actions -->
          <div class="flex space-x-2">
            <button
              @click="handleExport"
              class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              {{ $t('articles.export') }}
            </button>
          </div>
        </div>
      </div>

      <!-- Progress Bar (shown during generation) -->
      <ProgressBar
        v-if="showProgress"
        :visible="true"
        :stage="progressStage"
        :percentage="progressPercentage"
        :estimated-remaining="estimatedRemaining"
        :show-spinner="progressPercentage === null"
      />

      <!-- WebSocket Error -->
      <ErrorAlert
        v-if="wsError"
        :visible="true"
        type="warning"
        title="Real-time Updates Unavailable"
        :message="wsError"
        suggestion="Content generation will continue, but you won't see live updates. Refresh the page when complete."
        :dismissible="true"
        @dismiss="wsError = null"
      />

      <!-- Outline View -->
      <OutlineView
        :article="article"
        :generating-content="generatingContent"
        @generate-outline="handleGenerateOutline"
        @generate-content="handleGenerateContent"
      />

      <!-- Article Editor -->
      <ArticleEditor
        v-if="hasContent"
        :article="article"
        @save="handleSaveContent"
        @optimize="handleOptimizeContent"
      />

      <!-- Empty Content State -->
      <div v-else-if="hasOutline && !generatingContent" class="bg-white rounded-lg shadow-md p-12 border border-gray-200 text-center">
        <svg class="w-16 h-16 mx-auto text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <h3 class="text-lg font-medium text-gray-900 mb-2">{{ $t('articles.noContentYet') }}</h3>
        <p class="text-gray-600">
          {{ $t('articles.useOutlineToGenerate') }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useArticleStore } from '@/stores/articles'
import { useWebSocket, MessageType } from '@/composables/useWebSocket'
import ArticleEditor from '@/components/ArticleEditor.vue'
import OutlineView from '@/components/OutlineView.vue'
import ProgressBar from '@/components/ProgressBar.vue'
import ErrorAlert from '@/components/ErrorAlert.vue'

/**
 * ArticleDetailView
 * 
 * Main view for viewing and editing article details
 * 
 * Features:
 * - Display article outline and content
 * - Real-time content generation with WebSocket
 * - Progress tracking during generation
 * - Error handling and display
 * - Content editing and optimization
 * 
 * Validates Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 3.4, 4.1, 4.2, 4.3
 */

const route = useRoute()
const articleStore = useArticleStore()

// State
const loading = ref(false)
const error = ref(null)
const wsError = ref(null)
const generatingContent = ref(false)
const showProgress = ref(false)
const progressStage = ref('')
const progressPercentage = ref(null)
const estimatedRemaining = ref(null)

// WebSocket setup
const articleId = computed(() => route.params.id)
const wsUrl = computed(() => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.host
  return `${protocol}//${host}/ws/${articleId.value}`
})

const {
  connect: connectWs,
  disconnect: disconnectWs,
  on: onWsMessage,
  isConnected: wsConnected,
  error: wsConnectionError
} = useWebSocket(wsUrl.value, {
  maxReconnectAttempts: 5,
  reconnectInterval: 1000
})

// Computed properties
const article = computed(() => articleStore.currentArticle)

const hasOutline = computed(() => {
  return article.value?.outline && 
         article.value.outline.sections && 
         article.value.outline.sections.length > 0
})

const hasContent = computed(() => {
  return article.value?.content && 
         Object.keys(article.value.content).length > 0
})

const statusClasses = {
  draft: 'bg-gray-100 text-gray-800',
  review: 'bg-yellow-100 text-yellow-800',
  published: 'bg-green-100 text-green-800'
}

// Methods

/**
 * Format date for display
 */
const formatDate = (dateString) => {
  if (!dateString) return 'Unknown'
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

/**
 * Load article data
 */
const loadArticle = async () => {
  loading.value = true
  error.value = null
  
  try {
    await articleStore.fetchArticle(articleId.value)
  } catch (err) {
    error.value = err.message || 'Failed to load article'
    console.error('[ArticleDetailView] Load article error:', err)
  } finally {
    loading.value = false
  }
}

/**
 * Clear error state
 */
const clearError = () => {
  error.value = null
  articleStore.clearError()
}

/**
 * Handle generate outline
 */
const handleGenerateOutline = async () => {
  // Outline generation is handled by OutlineView component
  // Just reload the article after generation
  await loadArticle()
}

/**
 * Handle generate content with WebSocket
 * 
 * Validates Requirements: 2.1, 2.2, 2.3, 2.4, 2.5
 */
const handleGenerateContent = async (selectedSections) => {
  generatingContent.value = true
  showProgress.value = true
  progressStage.value = 'Starting content generation...'
  progressPercentage.value = null
  wsError.value = null
  
  try {
    // Connect WebSocket for real-time updates
    if (!wsConnected.value) {
      connectWs()
      
      // Wait a bit for connection
      await new Promise(resolve => setTimeout(resolve, 500))
      
      if (!wsConnected.value) {
        wsError.value = 'Failed to establish real-time connection'
      }
    }
    
    // Start content generation
    await articleStore.generateContent(articleId.value, selectedSections)
    
    // If WebSocket didn't provide updates, reload article
    if (!wsConnected.value) {
      await loadArticle()
    }
  } catch (err) {
    error.value = err.message || 'Failed to generate content'
    console.error('[ArticleDetailView] Generate content error:', err)
  } finally {
    generatingContent.value = false
    showProgress.value = false
    progressStage.value = ''
    progressPercentage.value = null
  }
}

/**
 * Handle save content
 * 
 * Validates Requirements: 4.2
 */
const handleSaveContent = async (sections) => {
  try {
    await articleStore.updateContent(articleId.value, sections)
  } catch (err) {
    error.value = err.message || 'Failed to save content'
    console.error('[ArticleDetailView] Save content error:', err)
  }
}

/**
 * Handle optimize content
 * 
 * Validates Requirements: 4.3, 4.4
 */
const handleOptimizeContent = async (optimizationType) => {
  showProgress.value = true
  progressStage.value = 'Optimizing content...'
  progressPercentage.value = null
  
  try {
    // Connect WebSocket for real-time updates
    if (!wsConnected.value) {
      connectWs()
      await new Promise(resolve => setTimeout(resolve, 500))
    }
    
    await articleStore.optimizeContent(articleId.value, optimizationType)
    
    // Reload to get updated content
    await loadArticle()
  } catch (err) {
    error.value = err.message || 'Failed to optimize content'
    console.error('[ArticleDetailView] Optimize content error:', err)
  } finally {
    showProgress.value = false
    progressStage.value = ''
    progressPercentage.value = null
  }
}

/**
 * Handle export article
 */
const handleExport = async () => {
  try {
    const markdown = await articleStore.exportArticle(articleId.value)
    
    // Create download link
    const blob = new Blob([markdown], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${article.value.title.replace(/[^a-z0-9]/gi, '-').toLowerCase()}.md`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  } catch (err) {
    error.value = err.message || 'Failed to export article'
    console.error('[ArticleDetailView] Export error:', err)
  }
}

/**
 * Setup WebSocket message handlers
 * 
 * Validates Requirements: 2.2, 2.3, 2.4, 2.5
 */
const setupWebSocketHandlers = () => {
  // Handle progress messages
  onWsMessage(MessageType.PROGRESS, (data) => {
    console.log('[WebSocket] Progress:', data)
    showProgress.value = true
    progressStage.value = data.stage || 'Processing...'
    progressPercentage.value = data.percentage !== undefined ? data.percentage : null
    estimatedRemaining.value = data.estimated_remaining !== undefined ? data.estimated_remaining : null
  })
  
  // Handle content messages (incremental display)
  onWsMessage(MessageType.CONTENT, (data) => {
    console.log('[WebSocket] Content:', data)
    
    if (data.section_title && data.content) {
      // Update article content incrementally
      if (article.value && article.value.content) {
        article.value.content[data.section_title] = data.content
      } else if (article.value) {
        article.value.content = {
          [data.section_title]: data.content
        }
      }
    }
  })
  
  // Handle error messages
  onWsMessage(MessageType.ERROR, (data) => {
    console.error('[WebSocket] Error:', data)
    
    // Ignore "Invalid message format" errors - these are harmless protocol errors
    // that don't affect content generation
    if (data.error_type === 'MessageError' && data.message === 'Invalid message format') {
      console.warn('[WebSocket] Ignoring harmless protocol error:', data.message)
      return
    }
    
    // Only show errors that actually affect functionality
    error.value = data.message || 'An error occurred during generation'
    
    if (data.suggestion) {
      // Could enhance ErrorAlert to show suggestion
      error.value += ` Suggestion: ${data.suggestion}`
    }
    
    generatingContent.value = false
    showProgress.value = false
  })
  
  // Handle complete messages
  onWsMessage(MessageType.COMPLETE, () => {
    console.log('[WebSocket] Complete')
    generatingContent.value = false
    showProgress.value = false
    progressStage.value = ''
    progressPercentage.value = null
    
    // Reload article to get final state
    loadArticle()
  })
}

// Lifecycle hooks
onMounted(async () => {
  // Load article
  await loadArticle()
  
  // Setup WebSocket handlers
  setupWebSocketHandlers()
})

onUnmounted(() => {
  // Disconnect WebSocket
  disconnectWs()
})
</script>

<style scoped>
/* Smooth animations */
.article-detail-view {
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Spinner animation */
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.animate-spin {
  animation: spin 1s linear infinite;
}
</style>
