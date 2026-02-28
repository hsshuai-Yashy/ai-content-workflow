<template>
  <div class="outline-view bg-white rounded-lg shadow-md p-6 border border-gray-200">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-bold text-gray-900">{{ $t('articles.articleOutline') }}</h2>
      
      <!-- Action Buttons -->
      <div class="flex items-center space-x-2">
        <!-- Edit/Save Button (when outline exists) -->
        <button
          v-if="hasOutline && !loading"
          @click="toggleEditMode"
          class="px-4 py-2 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 transition-colors"
          :class="isEditing 
            ? 'bg-green-600 text-white hover:bg-green-700' 
            : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
        >
          <span class="flex items-center">
            <svg v-if="!isEditing" class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                    d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            </svg>
            <svg v-else class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                    d="M5 13l4 4L19 7" />
            </svg>
            {{ isEditing ? $t('common.save') : $t('common.edit') }}
          </span>
        </button>
        
        <!-- Cancel Button (when editing) -->
        <button
          v-if="isEditing"
          @click="cancelEdit"
          class="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 transition-colors"
        >
          {{ $t('common.cancel') }}
        </button>
        
        <!-- Generate Outline Button -->
        <button
          v-if="!hasOutline && !loading"
          @click="handleGenerateOutline"
          :disabled="!canGenerateOutline"
          class="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <span class="flex items-center">
            <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            {{ $t('articles.generateOutline') }}
          </span>
        </button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="flex items-center justify-center py-12">
      <div class="text-center">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
        <p class="text-gray-600">{{ $t('articles.generatingOutline') }}</p>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else-if="!hasOutline" class="text-center py-12">
      <svg class="w-16 h-16 mx-auto text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
      <h3 class="text-lg font-medium text-gray-900 mb-2">{{ $t('articles.noOutlineYet') }}</h3>
      <p class="text-gray-600 mb-4">
        {{ $t('articles.generateOutlineDescription') }}
      </p>
      <p v-if="!canGenerateOutline" class="text-sm text-red-600">
        {{ generateOutlineError }}
      </p>
    </div>

    <!-- Outline Display -->
    <div v-else class="space-y-6">
      <!-- Edit Mode -->
      <div v-if="isEditing" class="space-y-4">
        <div
          v-for="(section, sectionIndex) in editableOutline.sections"
          :key="sectionIndex"
          class="border border-gray-300 rounded-lg p-4 bg-gray-50"
        >
          <!-- Section Title Input -->
          <div class="flex items-start space-x-3 mb-3">
            <span class="mt-2 px-2 py-1 text-xs font-medium bg-primary-100 text-primary-800 rounded flex-shrink-0">
              {{ sectionIndex + 1 }}
            </span>
            <input
              v-model="section.title"
              type="text"
              :placeholder="$t('articles.sectionTitle')"
              class="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            <button
              @click="removeSection(sectionIndex)"
              class="px-3 py-2 text-red-600 bg-red-50 rounded-md hover:bg-red-100 transition-colors"
              :title="$t('articles.removeSection')"
            >
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <!-- Subsections -->
          <div class="ml-10 space-y-2">
            <div
              v-for="(subsection, subIndex) in section.subsections"
              :key="subIndex"
              class="flex items-center space-x-2"
            >
              <svg class="w-4 h-4 text-gray-400 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" 
                      d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" 
                      clip-rule="evenodd" />
              </svg>
              <input
                v-model="section.subsections[subIndex]"
                type="text"
                :placeholder="$t('articles.subsectionTitle')"
                class="flex-1 px-3 py-1.5 text-sm border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <button
                @click="removeSubsection(sectionIndex, subIndex)"
                class="px-2 py-1.5 text-red-600 hover:text-red-800 transition-colors"
                :title="$t('articles.removeSubsection')"
              >
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            
            <!-- Add Subsection Button -->
            <button
              @click="addSubsection(sectionIndex)"
              class="flex items-center text-sm text-primary-600 hover:text-primary-800 transition-colors"
            >
              <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
              </svg>
              {{ $t('articles.addSubsection') }}
            </button>
          </div>
        </div>

        <!-- Add Section Button -->
        <button
          @click="addSection"
          class="w-full px-4 py-3 border-2 border-dashed border-gray-300 rounded-lg text-gray-600 hover:border-primary-500 hover:text-primary-600 transition-colors flex items-center justify-center"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
          </svg>
          {{ $t('articles.addSection') }}
        </button>
      </div>

      <!-- Display Mode -->
      <div v-else>
        <!-- Sections List -->
        <div
          v-for="(section, sectionIndex) in outline.sections"
          :key="sectionIndex"
          class="border-l-4 border-primary-500 pl-4 py-2"
        >
          <!-- Section Title -->
          <div class="flex items-start justify-between mb-2">
            <div class="flex items-center flex-1">
              <input
                type="checkbox"
                :id="`section-${sectionIndex}`"
                v-model="selectedSections"
                :value="section.title"
                class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded mr-3"
              />
              <label
                :for="`section-${sectionIndex}`"
                class="text-lg font-semibold text-gray-900 cursor-pointer"
              >
                {{ section.title }}
              </label>
            </div>
            
            <!-- Section Number Badge -->
            <span class="ml-2 px-2 py-1 text-xs font-medium bg-primary-100 text-primary-800 rounded">
              {{ sectionIndex + 1 }}
            </span>
          </div>

          <!-- Subsections -->
          <ul v-if="section.subsections && section.subsections.length > 0" class="ml-7 mt-2 space-y-1">
            <li
              v-for="(subsection, subIndex) in section.subsections"
              :key="subIndex"
              class="flex items-center text-sm text-gray-700"
            >
              <svg class="w-4 h-4 mr-2 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" 
                      d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" 
                      clip-rule="evenodd" />
              </svg>
              {{ subsection }}
            </li>
          </ul>
        </div>
      </div>

      <!-- Action Buttons -->
      <div v-if="!isEditing" class="flex items-center justify-between pt-6 border-t border-gray-200">
        <!-- Section Selection Info -->
        <div class="text-sm text-gray-600">
          <span v-if="selectedSections.length === 0">
            {{ $t('articles.selectSectionsToGenerate') }}
          </span>
          <span v-else-if="selectedSections.length === outline.sections.length">
            {{ $t('articles.allSectionsSelected', { count: selectedSections.length }) }}
          </span>
          <span v-else>
            {{ $t('articles.sectionsSelected', { selected: selectedSections.length, total: outline.sections.length }) }}
          </span>
        </div>

        <!-- Generate Content Button -->
        <div class="flex space-x-3">
          <!-- Select All / Deselect All -->
          <button
            @click="toggleSelectAll"
            class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2"
          >
            {{ allSelected ? $t('articles.deselectAll') : $t('articles.selectAll') }}
          </button>

          <!-- Generate Content Button -->
          <button
            @click="handleGenerateContent"
            :disabled="selectedSections.length === 0 || generatingContent"
            class="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <span class="flex items-center">
              <svg v-if="!generatingContent" class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                      d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
              </svg>
              <div v-else class="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
              {{ generatingContent ? $t('articles.generating') : $t('articles.generateContent') }}
            </span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useArticleStore } from '@/stores/articles'

/**
 * OutlineView Component
 * 
 * Displays article outline in hierarchical format with section selection
 * 
 * Features:
 * - Shows sections and subsections in hierarchical format
 * - Generate outline button
 * - Section selection with checkboxes
 * - Generate content button (with section selection)
 * - Select all / deselect all functionality
 * 
 * Validates Requirements: 3.4
 */

const { t: $t } = useI18n()

const props = defineProps({
  /**
   * The article object containing outline data
   */
  article: {
    type: Object,
    required: true
  },

  /**
   * Whether content generation is in progress
   */
  generatingContent: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['generate-outline', 'generate-content', 'update-outline'])

// Store
const articleStore = useArticleStore()

// State
const selectedSections = ref([])
const loading = ref(false)
const isEditing = ref(false)
const editableOutline = ref(null)

// Computed properties

/**
 * Get the outline from the article
 */
const outline = computed(() => props.article?.outline || null)

/**
 * Check if article has an outline
 */
const hasOutline = computed(() => {
  return outline.value && 
         outline.value.sections && 
         outline.value.sections.length > 0
})

/**
 * Check if all sections are selected
 */
const allSelected = computed(() => {
  if (!hasOutline.value) return false
  return selectedSections.value.length === outline.value.sections.length
})

/**
 * Check if outline can be generated
 */
const canGenerateOutline = computed(() => {
  return props.article?.title && props.article?.inspiration_id
})

/**
 * Error message for outline generation
 */
const generateOutlineError = computed(() => {
  if (!props.article?.title) {
    return $t('articles.articleTitleRequired')
  }
  if (!props.article?.inspiration_id) {
    return $t('articles.mustBeLinkedToInspiration')
  }
  return ''
})

// Watch for outline changes to initialize selected sections
watch(
  () => outline.value,
  (newOutline) => {
    if (newOutline && newOutline.sections) {
      // Auto-select all sections when outline is first generated
      if (selectedSections.value.length === 0) {
        selectedSections.value = newOutline.sections.map(s => s.title)
      }
    }
  },
  { immediate: true }
)

// Methods

/**
 * Toggle select all / deselect all
 */
const toggleSelectAll = () => {
  if (allSelected.value) {
    selectedSections.value = []
  } else {
    selectedSections.value = outline.value.sections.map(s => s.title)
  }
}

/**
 * Handle generate outline button click
 */
const handleGenerateOutline = async () => {
  if (!canGenerateOutline.value) {
    return
  }

  loading.value = true
  
  try {
    await articleStore.generateOutline(
      props.article.id,
      props.article.inspiration_id,
      props.article.title
    )
    
    // Emit event for parent component
    emit('generate-outline')
  } catch (error) {
    console.error('[OutlineView] Generate outline error:', error)
    // Error is handled by the store
  } finally {
    loading.value = false
  }
}

/**
 * Handle generate content button click
 */
const handleGenerateContent = () => {
  if (selectedSections.value.length === 0) {
    return
  }

  // Emit event with selected sections
  emit('generate-content', selectedSections.value)
}

/**
 * Toggle edit mode
 */
const toggleEditMode = () => {
  if (isEditing.value) {
    // Save changes
    saveOutline()
  } else {
    // Enter edit mode - create deep copy of outline
    editableOutline.value = JSON.parse(JSON.stringify(outline.value))
    isEditing.value = true
  }
}

/**
 * Cancel edit mode
 */
const cancelEdit = () => {
  isEditing.value = false
  editableOutline.value = null
}

/**
 * Save outline changes
 */
const saveOutline = async () => {
  try {
    await articleStore.updateOutline(
      props.article.id,
      editableOutline.value
    )
    
    isEditing.value = false
    editableOutline.value = null
    
    // Emit event for parent component
    emit('update-outline')
  } catch (error) {
    console.error('[OutlineView] Save outline error:', error)
    // Error is handled by the store
  }
}

/**
 * Add a new section
 */
const addSection = () => {
  editableOutline.value.sections.push({
    title: '',
    subsections: []
  })
}

/**
 * Remove a section
 */
const removeSection = (index) => {
  editableOutline.value.sections.splice(index, 1)
}

/**
 * Add a subsection to a section
 */
const addSubsection = (sectionIndex) => {
  editableOutline.value.sections[sectionIndex].subsections.push('')
}

/**
 * Remove a subsection
 */
const removeSubsection = (sectionIndex, subIndex) => {
  editableOutline.value.sections[sectionIndex].subsections.splice(subIndex, 1)
}
</script>

<style scoped>
/* Smooth animations */
.transition-colors {
  transition-property: background-color, border-color, color, fill, stroke;
  transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
  transition-duration: 150ms;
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

/* Checkbox styling */
input[type="checkbox"]:checked {
  background-color: rgb(37, 99, 235);
  border-color: rgb(37, 99, 235);
}

/* Hover effects */
.outline-view button:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

.outline-view button:active:not(:disabled) {
  transform: translateY(0);
}
</style>
