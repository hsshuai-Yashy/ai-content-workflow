<template>
  <div class="generation-progress">
    <div class="progress-content">
      <h3 class="progress-title">{{ message || 'Generating...' }}</h3>
      
      <div class="progress-bar-container">
        <div 
          class="progress-bar-fill" 
          :style="{ width: `${progress}%` }"
          role="progressbar"
          :aria-valuenow="progress"
          aria-valuemin="0"
          aria-valuemax="100"
        ></div>
      </div>
      
      <p class="progress-percentage">{{ Math.round(progress) }}%</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

/**
 * GenerationProgress Component
 * 
 * Displays article generation progress with a progress bar and message.
 * 
 * Props:
 * - progress: Number (0-100) - Current progress percentage
 * - message: String - Current generation message/status
 * 
 * Validates Requirements: 4.1, 4.2, 9.4
 */
const props = defineProps({
  progress: {
    type: Number,
    required: true,
    default: 0,
    validator: (value) => value >= 0 && value <= 100
  },
  message: {
    type: String,
    default: ''
  }
})
</script>

<style scoped>
.generation-progress {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.progress-content {
  background-color: white;
  border-radius: 8px;
  padding: 2rem;
  min-width: 300px;
  max-width: 500px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.progress-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 1.5rem;
  text-align: center;
}

.progress-bar-container {
  width: 100%;
  height: 12px;
  background-color: #e5e7eb;
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 1rem;
}

.progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%);
  transition: width 0.3s ease;
  border-radius: 6px;
}

.progress-percentage {
  font-size: 1rem;
  font-weight: 500;
  color: #6b7280;
  text-align: center;
  margin: 0;
}

/* Responsive design - Requirements: 9.1, 9.2, 9.3, 9.4 */
@media (max-width: 768px) {
  .progress-content {
    min-width: 280px;
    max-width: 90%;
    padding: 1.5rem;
  }
  
  .progress-title {
    font-size: 1.125rem;
  }
  
  .progress-percentage {
    font-size: 0.875rem;
  }
}

@media (min-width: 768px) and (max-width: 1024px) {
  .progress-content {
    min-width: 350px;
    max-width: 450px;
  }
}

@media (min-width: 1024px) {
  .progress-content {
    min-width: 400px;
    max-width: 500px;
  }
}
</style>
