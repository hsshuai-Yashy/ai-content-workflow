<template>
  <div v-if="visible" class="bg-white rounded-lg shadow-md p-6 border border-gray-200">
    <!-- Stage Description -->
    <div class="mb-4">
      <h3 class="text-lg font-semibold text-gray-900 mb-2">
        {{ stage || 'Processing...' }}
      </h3>
      <p v-if="description" class="text-sm text-gray-600">
        {{ description }}
      </p>
    </div>

    <!-- Progress Bar -->
    <div class="mb-4">
      <div class="flex items-center justify-between mb-2">
        <span class="text-sm font-medium text-gray-700">
          Progress
        </span>
        <span v-if="percentage !== null" class="text-sm font-medium text-primary-600">
          {{ Math.round(percentage) }}%
        </span>
      </div>
      
      <div class="w-full bg-gray-200 rounded-full h-2.5 overflow-hidden">
        <div
          v-if="percentage !== null"
          class="bg-primary-600 h-2.5 rounded-full transition-all duration-300 ease-out"
          :style="{ width: `${Math.min(100, Math.max(0, percentage))}%` }"
        ></div>
        <div
          v-else
          class="bg-primary-600 h-2.5 rounded-full animate-pulse"
          style="width: 100%"
        ></div>
      </div>
    </div>

    <!-- Estimated Time Remaining -->
    <div v-if="estimatedRemaining !== null" class="flex items-center text-sm text-gray-600">
      <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
              d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      <span>
        Estimated time remaining: {{ formatTime(estimatedRemaining) }}
      </span>
    </div>

    <!-- Spinner for indeterminate progress -->
    <div v-if="percentage === null && showSpinner" class="flex items-center justify-center mt-4">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

/**
 * ProgressBar Component
 * 
 * Displays progress visualization for long-running operations
 * 
 * Features:
 * - Shows percentage completion when determinable
 * - Shows estimated time remaining when calculable
 * - Displays current operation stage
 * - Animated progress bar with smooth transitions
 * - Indeterminate progress indicator (spinner) when percentage is unknown
 * 
 * Validates Requirements: 5.1, 5.2, 5.3, 5.4
 */

const props = defineProps({
  /**
   * Whether the progress bar is visible
   */
  visible: {
    type: Boolean,
    default: true
  },
  
  /**
   * Current operation stage description
   * Examples: "Generating outline...", "Generating content...", "Optimizing content..."
   */
  stage: {
    type: String,
    default: ''
  },
  
  /**
   * Optional detailed description of the current stage
   */
  description: {
    type: String,
    default: ''
  },
  
  /**
   * Progress percentage (0-100)
   * Set to null for indeterminate progress
   */
  percentage: {
    type: Number,
    default: null,
    validator: (value) => value === null || (value >= 0 && value <= 100)
  },
  
  /**
   * Estimated time remaining in seconds
   * Set to null if not calculable
   */
  estimatedRemaining: {
    type: Number,
    default: null,
    validator: (value) => value === null || value >= 0
  },
  
  /**
   * Whether to show spinner for indeterminate progress
   */
  showSpinner: {
    type: Boolean,
    default: true
  }
})

/**
 * Format time in seconds to human-readable format
 * @param {number} seconds - Time in seconds
 * @returns {string} Formatted time string
 */
const formatTime = (seconds) => {
  if (seconds === null || seconds === undefined) {
    return 'Unknown'
  }
  
  if (seconds < 60) {
    return `${Math.round(seconds)} seconds`
  } else if (seconds < 3600) {
    const minutes = Math.floor(seconds / 60)
    const remainingSeconds = Math.round(seconds % 60)
    return remainingSeconds > 0 
      ? `${minutes} min ${remainingSeconds} sec`
      : `${minutes} min`
  } else {
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    return minutes > 0
      ? `${hours} hr ${minutes} min`
      : `${hours} hr`
  }
}
</script>

<style scoped>
/* Smooth animation for progress bar */
.transition-all {
  transition-property: all;
  transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
  transition-duration: 300ms;
}

/* Pulse animation for indeterminate progress */
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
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
