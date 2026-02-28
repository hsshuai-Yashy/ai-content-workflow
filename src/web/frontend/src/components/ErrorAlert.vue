<template>
  <div
    v-if="visible"
    class="rounded-lg p-4 mb-4 border"
    :class="alertClasses"
    role="alert"
  >
    <div class="flex">
      <!-- Icon -->
      <div class="flex-shrink-0">
        <svg
          v-if="type === 'error'"
          class="h-5 w-5 text-red-400"
          fill="currentColor"
          viewBox="0 0 20 20"
        >
          <path
            fill-rule="evenodd"
            d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
            clip-rule="evenodd"
          />
        </svg>
        <svg
          v-else-if="type === 'warning'"
          class="h-5 w-5 text-yellow-400"
          fill="currentColor"
          viewBox="0 0 20 20"
        >
          <path
            fill-rule="evenodd"
            d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
            clip-rule="evenodd"
          />
        </svg>
        <svg
          v-else-if="type === 'info'"
          class="h-5 w-5 text-blue-400"
          fill="currentColor"
          viewBox="0 0 20 20"
        >
          <path
            fill-rule="evenodd"
            d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
            clip-rule="evenodd"
          />
        </svg>
        <svg
          v-else
          class="h-5 w-5 text-green-400"
          fill="currentColor"
          viewBox="0 0 20 20"
        >
          <path
            fill-rule="evenodd"
            d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
            clip-rule="evenodd"
          />
        </svg>
      </div>

      <!-- Content -->
      <div class="ml-3 flex-1">
        <!-- Title -->
        <h3 v-if="title" class="text-sm font-medium" :class="titleClasses">
          {{ title }}
        </h3>

        <!-- Message -->
        <div class="text-sm" :class="[messageClasses, title ? 'mt-2' : '']">
          <p>{{ message }}</p>
        </div>

        <!-- Suggestion -->
        <div v-if="suggestion" class="mt-2 text-sm" :class="suggestionClasses">
          <p class="font-medium">Suggested action:</p>
          <p class="mt-1">{{ suggestion }}</p>
        </div>

        <!-- Details (for development/debugging) -->
        <div v-if="details && showDetails" class="mt-3 text-xs" :class="detailsClasses">
          <details>
            <summary class="cursor-pointer font-medium">Technical details</summary>
            <pre class="mt-2 p-2 bg-gray-50 rounded overflow-x-auto">{{ formatDetails(details) }}</pre>
          </details>
        </div>

        <!-- Actions -->
        <div v-if="dismissible || retryable" class="mt-4 flex space-x-3">
          <button
            v-if="retryable"
            type="button"
            class="text-sm font-medium focus:outline-none focus:ring-2 focus:ring-offset-2"
            :class="retryButtonClasses"
            @click="handleRetry"
          >
            Retry
          </button>
          <button
            v-if="dismissible"
            type="button"
            class="text-sm font-medium focus:outline-none focus:ring-2 focus:ring-offset-2"
            :class="dismissButtonClasses"
            @click="handleDismiss"
          >
            Dismiss
          </button>
        </div>
      </div>

      <!-- Close button -->
      <div v-if="dismissible" class="ml-auto pl-3">
        <button
          type="button"
          class="inline-flex rounded-md p-1.5 focus:outline-none focus:ring-2 focus:ring-offset-2"
          :class="closeButtonClasses"
          @click="handleDismiss"
        >
          <span class="sr-only">Dismiss</span>
          <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
            <path
              fill-rule="evenodd"
              d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
              clip-rule="evenodd"
            />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

/**
 * ErrorAlert Component
 * 
 * Displays user-friendly error messages with suggested actions
 * 
 * Features:
 * - Shows error message in plain language
 * - Displays suggested solutions or next steps
 * - Supports different alert types (error, warning, info, success)
 * - Optional technical details for debugging
 * - Dismissible with optional retry action
 * 
 * Validates Requirements: 5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3
 */

const props = defineProps({
  /**
   * Whether the alert is visible
   */
  visible: {
    type: Boolean,
    default: true
  },

  /**
   * Alert type
   */
  type: {
    type: String,
    default: 'error',
    validator: (value) => ['error', 'warning', 'info', 'success'].includes(value)
  },

  /**
   * Alert title (optional)
   */
  title: {
    type: String,
    default: ''
  },

  /**
   * Error message (required)
   * Should be user-friendly and describe what went wrong in plain language
   */
  message: {
    type: String,
    required: true
  },

  /**
   * Suggested action or solution (optional)
   * Helps users understand how to fix the problem
   */
  suggestion: {
    type: String,
    default: ''
  },

  /**
   * Technical details (optional)
   * For debugging purposes, can be hidden by default
   */
  details: {
    type: [Object, String],
    default: null
  },

  /**
   * Whether to show technical details
   */
  showDetails: {
    type: Boolean,
    default: false
  },

  /**
   * Whether the alert can be dismissed
   */
  dismissible: {
    type: Boolean,
    default: true
  },

  /**
   * Whether to show a retry button
   */
  retryable: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['dismiss', 'retry'])

/**
 * Alert container classes based on type
 */
const alertClasses = computed(() => {
  const classes = {
    error: 'bg-red-50 border-red-200',
    warning: 'bg-yellow-50 border-yellow-200',
    info: 'bg-blue-50 border-blue-200',
    success: 'bg-green-50 border-green-200'
  }
  return classes[props.type] || classes.error
})

/**
 * Title text classes based on type
 */
const titleClasses = computed(() => {
  const classes = {
    error: 'text-red-800',
    warning: 'text-yellow-800',
    info: 'text-blue-800',
    success: 'text-green-800'
  }
  return classes[props.type] || classes.error
})

/**
 * Message text classes based on type
 */
const messageClasses = computed(() => {
  const classes = {
    error: 'text-red-700',
    warning: 'text-yellow-700',
    info: 'text-blue-700',
    success: 'text-green-700'
  }
  return classes[props.type] || classes.error
})

/**
 * Suggestion text classes based on type
 */
const suggestionClasses = computed(() => {
  const classes = {
    error: 'text-red-700',
    warning: 'text-yellow-700',
    info: 'text-blue-700',
    success: 'text-green-700'
  }
  return classes[props.type] || classes.error
})

/**
 * Details text classes based on type
 */
const detailsClasses = computed(() => {
  const classes = {
    error: 'text-red-600',
    warning: 'text-yellow-600',
    info: 'text-blue-600',
    success: 'text-green-600'
  }
  return classes[props.type] || classes.error
})

/**
 * Retry button classes based on type
 */
const retryButtonClasses = computed(() => {
  const classes = {
    error: 'text-red-700 hover:text-red-600 focus:ring-red-500',
    warning: 'text-yellow-700 hover:text-yellow-600 focus:ring-yellow-500',
    info: 'text-blue-700 hover:text-blue-600 focus:ring-blue-500',
    success: 'text-green-700 hover:text-green-600 focus:ring-green-500'
  }
  return classes[props.type] || classes.error
})

/**
 * Dismiss button classes based on type
 */
const dismissButtonClasses = computed(() => {
  const classes = {
    error: 'text-red-700 hover:text-red-600 focus:ring-red-500',
    warning: 'text-yellow-700 hover:text-yellow-600 focus:ring-yellow-500',
    info: 'text-blue-700 hover:text-blue-600 focus:ring-blue-500',
    success: 'text-green-700 hover:text-green-600 focus:ring-green-500'
  }
  return classes[props.type] || classes.error
})

/**
 * Close button classes based on type
 */
const closeButtonClasses = computed(() => {
  const classes = {
    error: 'text-red-500 hover:bg-red-100 focus:ring-red-600',
    warning: 'text-yellow-500 hover:bg-yellow-100 focus:ring-yellow-600',
    info: 'text-blue-500 hover:bg-blue-100 focus:ring-blue-600',
    success: 'text-green-500 hover:bg-green-100 focus:ring-green-600'
  }
  return classes[props.type] || classes.error
})

/**
 * Format details object for display
 */
const formatDetails = (details) => {
  if (typeof details === 'string') {
    return details
  }
  return JSON.stringify(details, null, 2)
}

/**
 * Handle dismiss action
 */
const handleDismiss = () => {
  emit('dismiss')
}

/**
 * Handle retry action
 */
const handleRetry = () => {
  emit('retry')
}
</script>

<style scoped>
/* Ensure proper spacing and alignment */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}
</style>
