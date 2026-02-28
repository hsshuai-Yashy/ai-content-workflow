<template>
  <div class="container mx-auto px-4 py-8 max-w-7xl">
    <InspirationList
      @inspiration-click="handleInspirationClick"
      @create-article="handleCreateArticle"
      @delete-inspiration="handleDeleteInspiration"
    />
    
    <!-- Delete confirmation dialog -->
    <ConfirmDialog
      v-if="showDeleteConfirm"
      :title="$t('inspirations.deleteConfirm')"
      :message="inspirationToDelete ? inspirationToDelete.content : ''"
      @confirm="confirmDelete"
      @cancel="cancelDelete"
    />
    
    <!-- Simple generation overlay -->
    <div v-if="isGenerating" class="generation-overlay">
      <div class="generation-content">
        <div class="spinner"></div>
        <h3 class="generation-title">文章正在生成</h3>
        <p class="generation-time">已用时间: {{ elapsedTime }}秒</p>
      </div>
    </div>
    
    <!-- Completion overlay -->
    <div v-if="showCompletion" class="completion-overlay">
      <div class="completion-content">
        <div class="success-icon">✓</div>
        <h3 class="completion-title">文章生成完成！</h3>
        <p class="completion-time">总用时: {{ totalTime }}秒</p>
        <button @click="navigateToArticle" class="view-button">
          查看文章详情
        </button>
      </div>
    </div>
    
    <!-- Error message -->
    <div v-if="generationError" class="error-overlay">
      <div class="error-content">
        <h3 class="error-title">生成失败</h3>
        <p class="error-message">{{ generationError }}</p>
        <button @click="handleRetry" class="retry-button">
          重试
        </button>
        <button @click="handleDismissError" class="dismiss-button">
          关闭
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useArticleStore } from '@/stores/articles'
import { useInspirationStore } from '@/stores/inspirations'
import InspirationList from '@/components/InspirationList.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import { useI18n } from 'vue-i18n'

const { t: $t } = useI18n()
const router = useRouter()
const articleStore = useArticleStore()
const inspirationStore = useInspirationStore()
const isGenerating = ref(false)
const showCompletion = ref(false)
const generationError = ref(null)
const elapsedTime = ref(0)
const totalTime = ref(0)
const showDeleteConfirm = ref(false)
const inspirationToDelete = ref(null)
let timerInterval = null
let lastInspiration = null
let generatedArticleId = null

function handleInspirationClick(inspiration) {
  console.log('Inspiration clicked:', inspiration)
}

function handleDeleteInspiration(inspiration) {
  inspirationToDelete.value = inspiration
  showDeleteConfirm.value = true
}

async function confirmDelete() {
  if (!inspirationToDelete.value) return
  
  try {
    await inspirationStore.deleteInspiration(inspirationToDelete.value.id)
    showDeleteConfirm.value = false
    inspirationToDelete.value = null
  } catch (error) {
    console.error('[InspirationsView] Delete error:', error)
    generationError.value = error.message || '删除失败，请重试'
    showDeleteConfirm.value = false
    inspirationToDelete.value = null
  }
}

function cancelDelete() {
  showDeleteConfirm.value = false
  inspirationToDelete.value = null
}

async function handleCreateArticle(inspiration) {
  try {
    console.log('[InspirationsView] Creating article from inspiration:', inspiration)
    lastInspiration = inspiration
    isGenerating.value = true
    generationError.value = null
    elapsedTime.value = 0
    
    // Start timer
    const startTime = Date.now()
    timerInterval = setInterval(() => {
      elapsedTime.value = Math.floor((Date.now() - startTime) / 1000)
    }, 1000)
    
    // Create article
    const article = await articleStore.createNewArticle(
      inspiration.id,
      inspiration.content || 'Untitled Article'
    )
    
    console.log('[InspirationsView] Article created:', article.id)
    generatedArticleId = article.id
    
    // Start generation (this will take time)
    await articleStore.startGeneration(article.id)
    
    // Stop timer
    if (timerInterval) {
      clearInterval(timerInterval)
      timerInterval = null
    }
    totalTime.value = Math.floor((Date.now() - startTime) / 1000)
    
    // Show completion
    isGenerating.value = false
    showCompletion.value = true
    
    console.log('[InspirationsView] Generation complete')
    
  } catch (error) {
    console.error('[InspirationsView] Failed to create article:', error)
    
    // Stop timer
    if (timerInterval) {
      clearInterval(timerInterval)
      timerInterval = null
    }
    
    isGenerating.value = false
    generationError.value = error.message || '文章生成失败，请重试'
  }
}

function navigateToArticle() {
  showCompletion.value = false
  if (generatedArticleId) {
    router.push({ name: 'article-detail', params: { id: generatedArticleId } })
  }
}

function handleRetry() {
  generationError.value = null
  if (lastInspiration) {
    handleCreateArticle(lastInspiration)
  }
}

function handleDismissError() {
  generationError.value = null
  lastInspiration = null
}
</script>

<style scoped>
/* Generation overlay */
.generation-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1001;
}

.generation-content {
  background-color: white;
  border-radius: 8px;
  padding: 3rem 2rem;
  min-width: 300px;
  text-align: center;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #e5e7eb;
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.generation-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #111827;
  margin-bottom: 0.5rem;
}

.generation-time {
  font-size: 1rem;
  color: #6b7280;
}

/* Completion overlay */
.completion-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1001;
}

.completion-content {
  background-color: white;
  border-radius: 8px;
  padding: 3rem 2rem;
  min-width: 300px;
  text-align: center;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.success-icon {
  width: 60px;
  height: 60px;
  background-color: #10b981;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  margin: 0 auto 1.5rem;
}

.completion-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #111827;
  margin-bottom: 0.5rem;
}

.completion-time {
  font-size: 1rem;
  color: #6b7280;
  margin-bottom: 1.5rem;
}

.view-button {
  padding: 0.75rem 1.5rem;
  background-color: #3b82f6;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.view-button:hover {
  background-color: #2563eb;
}

/* Error overlay */
.error-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1001;
}

.error-content {
  background-color: white;
  border-radius: 8px;
  padding: 2rem;
  min-width: 300px;
  max-width: 500px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.error-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #dc2626;
  margin-bottom: 1rem;
}

.error-message {
  font-size: 1rem;
  color: #374151;
  margin-bottom: 1.5rem;
}

.retry-button,
.dismiss-button {
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  margin-right: 0.5rem;
}

.retry-button {
  background-color: #3b82f6;
  color: white;
  border: none;
}

.retry-button:hover {
  background-color: #2563eb;
}

.dismiss-button {
  background-color: #e5e7eb;
  color: #374151;
  border: none;
}

.dismiss-button:hover {
  background-color: #d1d5db;
}

/* Responsive design */
@media (max-width: 768px) {
  .generation-content,
  .completion-content,
  .error-content {
    min-width: 280px;
    max-width: 90%;
    padding: 1.5rem;
  }
}
</style>
