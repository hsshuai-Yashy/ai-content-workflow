<template>
  <div class="space-y-6">
    <!-- Header with Stats -->
    <div class="flex justify-between items-center">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">{{ $t('articles.title') }}</h2>
        <p class="text-gray-600 mt-1">
          {{ filteredArticles.length }} 
          {{ filteredArticles.length === 1 ? $t('articles.article') : $t('articles.articles') }}
          {{ selectedStatus ? ` ${$t('articles.statuses.' + selectedStatus)} ${$t('articles.inTotal')}` : $t('common.total') }}
        </p>
      </div>
      
      <!-- Status Stats -->
      <div class="flex items-center space-x-4 text-sm">
        <div class="flex items-center">
          <span class="w-3 h-3 rounded-full bg-gray-400 mr-2"></span>
          <span class="text-gray-600">{{ store.draftArticles.length }} {{ $t('articles.statuses.draft') }}</span>
        </div>
        <div class="flex items-center">
          <span class="w-3 h-3 rounded-full bg-blue-400 mr-2"></span>
          <span class="text-gray-600">{{ store.reviewArticles.length }} {{ $t('articles.statuses.review') }}</span>
        </div>
        <div class="flex items-center">
          <span class="w-3 h-3 rounded-full bg-green-400 mr-2"></span>
          <span class="text-gray-600">{{ store.publishedArticles.length }} {{ $t('articles.statuses.published') }}</span>
        </div>
      </div>
    </div>

    <!-- Error Alert -->
    <div
      v-if="store.error"
      class="bg-red-50 border border-red-200 rounded-md p-4 flex items-start"
    >
      <svg class="w-5 h-5 text-red-600 mt-0.5 mr-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
      </svg>
      <div class="flex-1">
        <h3 class="text-sm font-medium text-red-800">{{ $t('common.error') }}</h3>
        <p class="text-sm text-red-700 mt-1">{{ store.error }}</p>
      </div>
      <button
        @click="store.clearError()"
        class="text-red-600 hover:text-red-800 ml-3"
      >
        <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
        </svg>
      </button>
    </div>

    <!-- Status Filter -->
    <div class="bg-white rounded-lg shadow-sm p-4 border border-gray-200">
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-semibold text-gray-900">{{ $t('articles.filterByStatus') }}</h3>
        <button
          v-if="selectedStatus"
          @click="clearFilter"
          class="text-sm text-primary-600 hover:text-primary-800 font-medium"
        >
          {{ $t('common.clearAll') }}
        </button>
      </div>
      
      <!-- Status Buttons -->
      <div class="flex flex-wrap gap-2">
        <button
          @click="selectStatus(null)"
          class="px-4 py-2 rounded-md text-sm font-medium transition-colors"
          :class="selectedStatus === null
            ? 'bg-primary-600 text-white hover:bg-primary-700'
            : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
        >
          {{ $t('articles.allArticles') }}
          <span class="ml-1.5 text-xs opacity-75">({{ store.articles.length }})</span>
        </button>
        
        <button
          @click="selectStatus('draft')"
          class="px-4 py-2 rounded-md text-sm font-medium transition-colors"
          :class="selectedStatus === 'draft'
            ? 'bg-gray-600 text-white hover:bg-gray-700'
            : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
        >
          <span class="inline-block w-2 h-2 rounded-full bg-current mr-2 opacity-75"></span>
          {{ $t('articles.statuses.draft') }}
          <span class="ml-1.5 text-xs opacity-75">({{ store.draftArticles.length }})</span>
        </button>
        
        <button
          @click="selectStatus('review')"
          class="px-4 py-2 rounded-md text-sm font-medium transition-colors"
          :class="selectedStatus === 'review'
            ? 'bg-blue-600 text-white hover:bg-blue-700'
            : 'bg-blue-100 text-blue-700 hover:bg-blue-200'"
        >
          <span class="inline-block w-2 h-2 rounded-full bg-current mr-2 opacity-75"></span>
          {{ $t('articles.statuses.inReview') }}
          <span class="ml-1.5 text-xs opacity-75">({{ store.reviewArticles.length }})</span>
        </button>
        
        <button
          @click="selectStatus('published')"
          class="px-4 py-2 rounded-md text-sm font-medium transition-colors"
          :class="selectedStatus === 'published'
            ? 'bg-green-600 text-white hover:bg-green-700'
            : 'bg-green-100 text-green-700 hover:bg-green-200'"
        >
          <span class="inline-block w-2 h-2 rounded-full bg-current mr-2 opacity-75"></span>
          {{ $t('articles.statuses.published') }}
          <span class="ml-1.5 text-xs opacity-75">({{ store.publishedArticles.length }})</span>
        </button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="store.loading" class="flex justify-center py-12">
      <div class="flex flex-col items-center">
        <svg class="animate-spin h-10 w-10 text-primary-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <p class="text-gray-600 mt-3">{{ $t('articles.loadingArticles') }}</p>
      </div>
    </div>

    <!-- Empty State -->
    <div
      v-else-if="filteredArticles.length === 0 && !store.loading"
      class="text-center py-12 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300"
    >
      <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
      <h3 class="mt-4 text-lg font-medium text-gray-900">
        {{ selectedStatus ? $t('articles.noMatchingArticles') : $t('articles.noArticles') }}
      </h3>
      <p class="mt-2 text-gray-600">
        {{ selectedStatus 
          ? $t('articles.tryAdjustingFilter')
          : $t('articles.noArticles')
        }}
      </p>
      <button
        v-if="selectedStatus"
        @click="clearFilter"
        class="mt-4 px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors font-medium"
      >
        {{ $t('articles.viewAllArticles') }}
      </button>
    </div>

    <!-- Article Grid -->
    <div
      v-else-if="!store.loading"
      class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
    >
      <ArticleCard
        v-for="article in filteredArticles"
        :key="article.id"
        :article="article"
        @click="handleArticleClick"
        @status-update="handleStatusUpdate"
        @delete="handleDeleteArticle"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useArticleStore } from '@/stores/articles'
import ArticleCard from './ArticleCard.vue'

/**
 * ArticleList Component
 * 
 * Main component for displaying and managing articles.
 * Features:
 * - Display all articles in a grid layout
 * - Filter articles by status (draft, review, published)
 * - Status update buttons on each card
 * - Click to view article details
 * - Status statistics display
 * 
 * Validates Requirements: 3.2, 3.6, 3.7
 */

const emit = defineEmits(['article-click', 'delete-article'])

// Store
const store = useArticleStore()

// Component state
const selectedStatus = ref(null)

// Status labels for display
const statusLabels = {
  draft: 'Draft',
  review: 'Review',
  published: 'Published'
}

/**
 * Get filtered articles based on selected status
 */
const filteredArticles = computed(() => {
  if (!selectedStatus.value) {
    return store.articles
  }
  
  return store.getArticlesByStatus(selectedStatus.value)
})

/**
 * Select a status filter
 */
function selectStatus(status) {
  selectedStatus.value = status
  
  // Optionally fetch filtered articles from API
  // This is useful if the API supports server-side filtering
  // For now, we filter client-side using the computed property
}

/**
 * Clear status filter
 */
function clearFilter() {
  selectedStatus.value = null
}

/**
 * Handle article card click
 */
function handleArticleClick(article) {
  emit('article-click', article)
}

/**
 * Handle status update from card
 */
async function handleStatusUpdate({ article, newStatus }) {
  try {
    await store.updateStatus(article.id, newStatus)
    
    // Success feedback could be added here
    console.log(`Article "${article.title}" moved to ${newStatus}`)
  } catch (error) {
    // Error is already set in store
    console.error('Failed to update article status:', error)
  }
}

/**
 * Handle delete article
 */
function handleDeleteArticle(article) {
  emit('delete-article', article)
}

/**
 * Load articles on mount
 */
onMounted(async () => {
  try {
    await store.fetchArticles()
  } catch (error) {
    console.error('Failed to load articles:', error)
  }
})
</script>

<style scoped>
/* Additional styles if needed */
</style>
