<template>
  <div class="container mx-auto px-4 py-8">
    <ArticleList 
      @article-click="handleArticleClick"
      @delete-article="handleDeleteArticle"
    />
    
    <!-- Delete Confirmation Dialog -->
    <ConfirmDialog
      v-if="showDeleteConfirm"
      :title="$t('articles.deleteConfirm')"
      :message="articleToDelete ? `${$t('articles.deleteMessage')}: ${articleToDelete.title}` : ''"
      :confirm-text="$t('common.delete')"
      @confirm="confirmDelete"
      @cancel="cancelDelete"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useArticleStore } from '@/stores/articles'
import ArticleList from '@/components/ArticleList.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'

/**
 * ArticlesView
 * 
 * Main view for the articles page.
 * Displays the ArticleList component and handles navigation to article details.
 * 
 * Validates Requirements: 3.2, 3.6, 3.7
 */

const router = useRouter()
const articleStore = useArticleStore()

// Delete confirmation state
const showDeleteConfirm = ref(false)
const articleToDelete = ref(null)

/**
 * Handle article click - navigate to article detail view
 */
function handleArticleClick(article) {
  console.log('[ArticlesView] Navigating to article:', article.id)
  router.push({ name: 'article-detail', params: { id: article.id } })
}

/**
 * Handle delete article - show confirmation dialog
 */
function handleDeleteArticle(article) {
  articleToDelete.value = article
  showDeleteConfirm.value = true
}

/**
 * Confirm delete - actually delete the article
 */
async function confirmDelete() {
  if (!articleToDelete.value) return
  
  try {
    await articleStore.deleteArticle(articleToDelete.value.id)
    showDeleteConfirm.value = false
    articleToDelete.value = null
  } catch (error) {
    console.error('[ArticlesView] Delete article error:', error)
    // Error is handled by the store
  }
}

/**
 * Cancel delete - close dialog
 */
function cancelDelete() {
  showDeleteConfirm.value = false
  articleToDelete.value = null
}
</script>

