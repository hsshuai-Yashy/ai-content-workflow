<template>
  <div class="bg-white rounded-lg shadow-md p-6 border border-gray-200">
    <h3 class="text-lg font-semibold text-gray-900 mb-4">Create New Inspiration</h3>
    
    <form @submit.prevent="handleSubmit">
      <!-- Content Textarea -->
      <div class="mb-4">
        <label for="content" class="block text-sm font-medium text-gray-700 mb-2">
          Content <span class="text-red-500">*</span>
        </label>
        <textarea
          id="content"
          v-model="formData.content"
          rows="4"
          class="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-colors"
          :class="{ 'border-red-500': errors.content }"
          placeholder="Enter your inspiration here..."
          maxlength="5000"
          required
        ></textarea>
        <div class="flex justify-between mt-1">
          <p v-if="errors.content" class="text-sm text-red-600">{{ errors.content }}</p>
          <p class="text-sm text-gray-500 ml-auto">
            {{ formData.content.length }} / 5000
          </p>
        </div>
      </div>

      <!-- Tags Input -->
      <div class="mb-4">
        <label for="tags-input" class="block text-sm font-medium text-gray-700 mb-2">
          Tags
        </label>
        <div class="flex gap-2 mb-2">
          <input
            id="tags-input"
            v-model="tagInput"
            type="text"
            class="flex-1 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-colors"
            placeholder="Add a tag and press Enter"
            @keydown.enter.prevent="addTag"
            @keydown.comma.prevent="addTag"
          />
          <button
            type="button"
            @click="addTag"
            class="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 transition-colors font-medium"
          >
            Add Tag
          </button>
        </div>
        
        <!-- Tag List -->
        <div v-if="formData.tags.length > 0" class="flex flex-wrap gap-2">
          <span
            v-for="(tag, index) in formData.tags"
            :key="index"
            class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-primary-100 text-primary-800"
          >
            {{ tag }}
            <button
              type="button"
              @click="removeTag(index)"
              class="ml-2 text-primary-600 hover:text-primary-800 focus:outline-none"
              aria-label="Remove tag"
            >
              <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
              </svg>
            </button>
          </span>
        </div>
        <p class="text-sm text-gray-500 mt-1">
          Press Enter or comma to add a tag
        </p>
      </div>

      <!-- Action Buttons -->
      <div class="flex justify-end gap-3">
        <button
          v-if="showCancel"
          type="button"
          @click="handleCancel"
          class="px-4 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50 transition-colors font-medium"
          :disabled="loading"
        >
          Cancel
        </button>
        <button
          type="submit"
          class="px-6 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed"
          :disabled="loading || !isValid"
        >
          <span v-if="loading" class="flex items-center">
            <svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Creating...
          </span>
          <span v-else>Create Inspiration</span>
        </button>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

/**
 * CreateInspirationForm Component
 * 
 * Form for creating new inspirations with content and tags.
 * Includes validation and error handling.
 * 
 * Validates Requirements: 3.1
 */

const props = defineProps({
  loading: {
    type: Boolean,
    default: false
  },
  showCancel: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['submit', 'cancel'])

// Form state
const formData = ref({
  content: '',
  tags: []
})

const tagInput = ref('')
const errors = ref({
  content: null
})

/**
 * Check if form is valid
 */
const isValid = computed(() => {
  return formData.value.content.trim().length > 0 && 
         formData.value.content.length <= 5000
})

/**
 * Add a tag to the list
 */
function addTag() {
  const tag = tagInput.value.trim().toLowerCase()
  
  // Validate tag
  if (!tag) {
    return
  }
  
  if (tag.length > 50) {
    return
  }
  
  // Check for duplicates
  if (formData.value.tags.includes(tag)) {
    tagInput.value = ''
    return
  }
  
  // Add tag
  formData.value.tags.push(tag)
  tagInput.value = ''
}

/**
 * Remove a tag from the list
 */
function removeTag(index) {
  formData.value.tags.splice(index, 1)
}

/**
 * Validate form data
 */
function validate() {
  errors.value = {
    content: null
  }
  
  let isValid = true
  
  // Validate content
  if (!formData.value.content.trim()) {
    errors.value.content = 'Content is required'
    isValid = false
  } else if (formData.value.content.length > 5000) {
    errors.value.content = 'Content must be 5000 characters or less'
    isValid = false
  }
  
  return isValid
}

/**
 * Handle form submission
 */
function handleSubmit() {
  if (!validate()) {
    return
  }
  
  emit('submit', {
    content: formData.value.content.trim(),
    tags: formData.value.tags
  })
}

/**
 * Handle cancel
 */
function handleCancel() {
  emit('cancel')
}

/**
 * Reset form to initial state
 */
function reset() {
  formData.value = {
    content: '',
    tags: []
  }
  tagInput.value = ''
  errors.value = {
    content: null
  }
}

// Expose reset method for parent components
defineExpose({
  reset
})
</script>

<style scoped>
/* Custom styles if needed */
</style>
