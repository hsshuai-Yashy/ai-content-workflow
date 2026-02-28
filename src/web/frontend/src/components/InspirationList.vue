<template>
  <div class="space-y-6">
    <!-- Header with Create Button -->
    <div class="flex justify-between items-center">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">{{ $t('nav.inspirations') }}</h2>
        <p class="text-gray-600 mt-1">
          {{ filteredInspirations.length }} 
          {{ filteredInspirations.length === 1 ? $t('inspirations.inspiration') : $t('inspirations.inspirations') }}
          {{ selectedTags.length > 0 ? $t('common.matchingFilters') : $t('common.total') }}
        </p>
      </div>
      <button
        @click="toggleCreateForm"
        class="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 transition-colors font-medium flex items-center"
      >
        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        {{ $t('inspirations.newInspiration') }}
      </button>
    </div>

    <!-- Create Form (collapsible) -->
    <transition name="slide-fade">
      <CreateInspirationForm
        v-if="showCreateForm"
        :loading="store.loading"
        show-cancel
        @submit="handleCreate"
        @cancel="toggleCreateForm"
        ref="createFormRef"
      />
    </transition>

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

    <!-- Tag Filter -->
    <div class="bg-white rounded-lg shadow-sm p-4 border border-gray-200">
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-semibold text-gray-900">{{ $t('inspirations.filterByTags') }}</h3>
        <button
          v-if="selectedTags.length > 0"
          @click="clearFilters"
          class="text-sm text-primary-600 hover:text-primary-800 font-medium"
        >
          {{ $t('common.clearAll') }}
        </button>
      </div>
      
      <!-- All Tags -->
      <div v-if="store.allTags.length > 0" class="flex flex-wrap gap-2">
        <button
          v-for="tag in store.allTags"
          :key="tag"
          @click="toggleTag(tag)"
          class="px-3 py-1.5 rounded-full text-sm font-medium transition-colors"
          :class="selectedTags.includes(tag)
            ? 'bg-primary-600 text-white hover:bg-primary-700'
            : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
        >
          {{ tag }}
          <span v-if="selectedTags.includes(tag)" class="ml-1">✓</span>
        </button>
      </div>
      <p v-else class="text-sm text-gray-500">
        {{ $t('inspirations.noTagsAvailable') }}
      </p>
    </div>

    <!-- Loading State -->
    <div v-if="store.loading && !showCreateForm" class="flex justify-center py-12">
      <div class="flex flex-col items-center">
        <svg class="animate-spin h-10 w-10 text-primary-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <p class="text-gray-600 mt-3">{{ $t('common.loading') }}</p>
      </div>
    </div>

    <!-- Empty State -->
    <div
      v-else-if="filteredInspirations.length === 0 && !store.loading"
      class="text-center py-12 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300"
    >
      <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
      </svg>
      <h3 class="mt-4 text-lg font-medium text-gray-900">
        {{ selectedTags.length > 0 ? $t('inspirations.noMatchingInspirations') : $t('inspirations.noInspirations') }}
      </h3>
      <p class="mt-2 text-gray-600">
        {{ selectedTags.length > 0 
          ? $t('inspirations.tryAdjustingFilters')
          : $t('inspirations.getStarted')
        }}
      </p>
      <button
        v-if="!showCreateForm"
        @click="toggleCreateForm"
        class="mt-4 px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors font-medium"
      >
        {{ $t('inspirations.createFirstInspiration') }}
      </button>
    </div>

    <!-- Inspiration Grid -->
    <div
      v-else-if="!store.loading"
      class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
    >
      <InspirationCard
        v-for="inspiration in filteredInspirations"
        :key="inspiration.id"
        :inspiration="inspiration"
        @click="handleInspirationClick"
        @tag-click="handleTagClick"
        @create-article="handleCreateArticle"
        @delete="handleDeleteInspiration"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useInspirationStore } from '@/stores/inspirations'
import InspirationCard from './InspirationCard.vue'
import CreateInspirationForm from './CreateInspirationForm.vue'

/**
 * InspirationList Component
 * 
 * Main component for displaying and managing inspirations.
 * Features:
 * - Display all inspirations in a grid layout
 * - Filter inspirations by tags
 * - Create new inspirations
 * - Click to view inspiration details
 * - Create articles from inspirations
 * 
 * Validates Requirements: 3.1, 3.3, 3.5
 */

const emit = defineEmits(['inspiration-click', 'create-article', 'delete-inspiration'])

// Store
const store = useInspirationStore()

// Component state
const showCreateForm = ref(false)
const selectedTags = ref([])
const createFormRef = ref(null)

/**
 * Get filtered inspirations based on selected tags
 */
const filteredInspirations = computed(() => {
  if (selectedTags.value.length === 0) {
    return store.inspirations
  }
  
  return store.getInspirationsByTags(selectedTags.value)
})

/**
 * Toggle tag filter
 */
function toggleTag(tag) {
  const index = selectedTags.value.indexOf(tag)
  
  if (index === -1) {
    // Add tag to filter
    selectedTags.value.push(tag)
  } else {
    // Remove tag from filter
    selectedTags.value.splice(index, 1)
  }
}

/**
 * Clear all tag filters
 */
function clearFilters() {
  selectedTags.value = []
}

/**
 * Toggle create form visibility
 */
function toggleCreateForm() {
  showCreateForm.value = !showCreateForm.value
  
  // Clear error when opening form
  if (showCreateForm.value) {
    store.clearError()
  }
}

/**
 * Handle inspiration creation
 */
async function handleCreate(data) {
  try {
    await store.createInspiration(data.content, data.tags)
    
    // Success - close form and reset
    showCreateForm.value = false
    if (createFormRef.value) {
      createFormRef.value.reset()
    }
    
    // Clear filters to show the new inspiration
    selectedTags.value = []
  } catch (error) {
    // Error is already set in store
    console.error('Failed to create inspiration:', error)
  }
}

/**
 * Handle inspiration card click
 */
function handleInspirationClick(inspiration) {
  emit('inspiration-click', inspiration)
}

/**
 * Handle tag click on a card
 */
function handleTagClick(tag) {
  // Add tag to filter if not already selected
  if (!selectedTags.value.includes(tag)) {
    selectedTags.value.push(tag)
  }
}

/**
 * Handle create article from inspiration
 */
function handleCreateArticle(inspiration) {
  emit('create-article', inspiration)
}

/**
 * Handle delete inspiration
 */
function handleDeleteInspiration(inspiration) {
  emit('delete-inspiration', inspiration)
}

/**
 * Load inspirations on mount
 */
onMounted(async () => {
  try {
    await store.fetchInspirations()
  } catch (error) {
    console.error('Failed to load inspirations:', error)
  }
})
</script>

<style scoped>
/* Slide fade transition for create form */
.slide-fade-enter-active {
  transition: all 0.3s ease-out;
}

.slide-fade-leave-active {
  transition: all 0.2s ease-in;
}

.slide-fade-enter-from {
  transform: translateY(-10px);
  opacity: 0;
}

.slide-fade-leave-to {
  transform: translateY(-10px);
  opacity: 0;
}
</style>
