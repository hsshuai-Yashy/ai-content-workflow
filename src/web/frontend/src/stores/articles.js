import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/utils/api'
import { 
  createArticle, 
  generateOutline as apiGenerateOutline, 
  generateContent as apiGenerateContent,
  optimizeArticle as apiOptimizeArticle,
  updateArticleContent as apiUpdateArticleContent,
  updateArticleStatus as apiUpdateArticleStatus,
  exportArticle as apiExportArticle,
  deleteArticle as apiDeleteArticle,
  updateArticleOutline as apiUpdateArticleOutline
} from '@/utils/api'

/**
 * Article Store
 * 
 * Manages article state including:
 * - List of all articles
 * - Current article being viewed/edited
 * - Loading and error states
 * - Filtered views by status
 * - CRUD operations via API
 * - Content generation and optimization
 * 
 * Validates Requirements: 3.1, 3.2, 3.5, 3.6
 */
export const useArticleStore = defineStore('articles', () => {
  // State
  const articles = ref([])
  const currentArticle = ref(null)
  const loading = ref(false)
  const error = ref(null)
  
  // Generation state (Requirements: 6.2)
  const generationProgress = ref(0)
  const generationMessage = ref('')
  const isGenerating = ref(false)
  const generationError = ref(null)

  // Computed properties
  
  /**
   * Get articles with 'draft' status
   * Validates Requirements: 3.6
   */
  const draftArticles = computed(() => 
    articles.value.filter(a => a.status === 'draft')
  )

  /**
   * Get articles with 'review' status
   * Validates Requirements: 3.6
   */
  const reviewArticles = computed(() => 
    articles.value.filter(a => a.status === 'review')
  )

  /**
   * Get articles with 'published' status
   * Validates Requirements: 3.6
   */
  const publishedArticles = computed(() => 
    articles.value.filter(a => a.status === 'published')
  )

  /**
   * Get articles filtered by specific status
   * Returns a function that takes a status and returns matching articles
   */
  const getArticlesByStatus = computed(() => {
    return (status) => {
      if (!status) {
        return articles.value
      }
      
      return articles.value.filter(a => a.status === status)
    }
  })

  /**
   * Check if current article has content
   */
  const hasContent = computed(() => {
    return currentArticle.value?.content && 
           Object.keys(currentArticle.value.content).length > 0
  })

  /**
   * Check if current article has outline
   */
  const hasOutline = computed(() => {
    return currentArticle.value?.outline && 
           currentArticle.value.outline.sections &&
           currentArticle.value.outline.sections.length > 0
  })

  // Actions
  
  /**
   * Fetch articles from the API
   * 
   * @param {string|null} status - Optional status to filter by ('draft', 'review', 'published')
   * @returns {Promise<Array>} Array of articles
   * 
   * Validates Requirements: 3.2, 3.6
   */
  async function fetchArticles(status = null) {
    loading.value = true
    error.value = null
    
    try {
      const params = {}
      if (status) {
        params.status = status
      }
      
      const response = await api.get('/api/articles', { params })
      articles.value = response.data
      
      return response.data
    } catch (err) {
      error.value = err.message || 'Failed to fetch articles'
      console.error('[Article Store] Fetch articles error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Fetch a single article by ID
   * 
   * @param {string} id - The article ID
   * @returns {Promise<Object>} The article
   * 
   * Validates Requirements: 3.4
   */
  async function fetchArticle(id) {
    loading.value = true
    error.value = null
    
    try {
      const response = await api.get(`/api/articles/${id}`)
      currentArticle.value = response.data
      
      // Also update in articles list if present
      const index = articles.value.findIndex(a => a.id === id)
      if (index !== -1) {
        articles.value[index] = response.data
      }
      
      return response.data
    } catch (err) {
      error.value = err.message || 'Failed to fetch article'
      console.error('[Article Store] Fetch article error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Generate outline for an article
   * 
   * @param {string} articleId - The article ID
   * @param {string} inspirationId - The inspiration ID to base outline on
   * @param {string} title - The article title
   * @returns {Promise<Object>} The updated article with outline
   * 
   * Validates Requirements: 3.4
   */
  async function generateOutline(articleId, inspirationId, title) {
    loading.value = true
    error.value = null
    
    try {
      const response = await api.post(`/api/articles/${articleId}/generate-outline`, {
        inspiration_id: inspirationId,
        title
      })
      
      currentArticle.value = response.data
      
      // Update in articles list
      const index = articles.value.findIndex(a => a.id === articleId)
      if (index !== -1) {
        articles.value[index] = response.data
      }
      
      return response.data
    } catch (err) {
      error.value = err.message || 'Failed to generate outline'
      console.error('[Article Store] Generate outline error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Generate content for an article
   * 
   * @param {string} articleId - The article ID
   * @param {Array<string>|null} sectionTitles - Optional specific sections to generate
   * @returns {Promise<Object>} The updated article with content
   * 
   * Validates Requirements: 2.2, 2.3
   */
  async function generateContent(articleId, sectionTitles = null) {
    loading.value = true
    error.value = null
    
    try {
      // Use the API function which has proper timeout configuration (5 minutes)
      const article = await apiGenerateContent(articleId, sectionTitles, null)
      
      currentArticle.value = article
      
      // Update in articles list
      const index = articles.value.findIndex(a => a.id === articleId)
      if (index !== -1) {
        articles.value[index] = article
      }
      
      return article
    } catch (err) {
      error.value = err.message || 'Failed to generate content'
      console.error('[Article Store] Generate content error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Update article content
   * 
   * @param {string} articleId - The article ID
   * @param {Object} sections - Object mapping section titles to content
   * @returns {Promise<Object>} The updated article
   * 
   * Validates Requirements: 4.2
   */
  async function updateContent(articleId, sections) {
    loading.value = true
    error.value = null
    
    try {
      // Validate input
      if (!sections || typeof sections !== 'object') {
        throw new Error('Sections must be an object')
      }
      
      const response = await api.put(
        `/api/articles/${articleId}/content`,
        { sections }
      )
      
      currentArticle.value = response.data
      
      // Update in articles list
      const index = articles.value.findIndex(a => a.id === articleId)
      if (index !== -1) {
        articles.value[index] = response.data
      }
      
      return response.data
    } catch (err) {
      error.value = err.message || 'Failed to update content'
      console.error('[Article Store] Update content error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Update article status
   * 
   * @param {string} articleId - The article ID
   * @param {string} status - The new status ('draft', 'review', 'published')
   * @returns {Promise<Object>} The updated article
   * 
   * Validates Requirements: 3.6
   */
  async function updateStatus(articleId, status) {
    loading.value = true
    error.value = null
    
    try {
      // Validate status
      const validStatuses = ['draft', 'review', 'published']
      if (!validStatuses.includes(status)) {
        throw new Error(`Invalid status: ${status}. Must be one of: ${validStatuses.join(', ')}`)
      }
      
      const response = await api.put(
        `/api/articles/${articleId}/status`,
        { status }
      )
      
      currentArticle.value = response.data
      
      // Update in articles list
      const index = articles.value.findIndex(a => a.id === articleId)
      if (index !== -1) {
        articles.value[index] = response.data
      }
      
      return response.data
    } catch (err) {
      error.value = err.message || 'Failed to update status'
      console.error('[Article Store] Update status error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Optimize article content
   * 
   * @param {string} articleId - The article ID
   * @param {string} optimizationType - Type of optimization ('general', 'grammar', 'style', 'readability')
   * @returns {Promise<Object>} The optimized article
   * 
   * Validates Requirements: 4.3, 4.4
   */
  async function optimizeContent(articleId, optimizationType = 'general') {
    loading.value = true
    error.value = null
    
    try {
      // Use the API function which has proper timeout configuration (5 minutes)
      const article = await apiOptimizeArticle(articleId, optimizationType)
      
      currentArticle.value = article
      
      // Update in articles list
      const index = articles.value.findIndex(a => a.id === articleId)
      if (index !== -1) {
        articles.value[index] = article
      }
      
      return article
    } catch (err) {
      error.value = err.message || 'Failed to optimize content'
      console.error('[Article Store] Optimize content error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Export article to markdown
   * 
   * @param {string} articleId - The article ID
   * @returns {Promise<string>} The markdown content
   */
  async function exportArticle(articleId) {
    loading.value = true
    error.value = null
    
    try {
      const response = await api.get(`/api/articles/${articleId}/export`)
      
      // Response should be markdown text
      return response.data
    } catch (err) {
      error.value = err.message || 'Failed to export article'
      console.error('[Article Store] Export article error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Create a new article from an inspiration
   * 
   * @param {string} inspirationId - The inspiration ID
   * @param {string} title - The article title
   * @returns {Promise<Object>} The created article
   * 
   * Validates Requirements: 6.1, 6.3
   */
  async function createNewArticle(inspirationId, title) {
    isGenerating.value = true
    generationError.value = null
    generationProgress.value = 0
    generationMessage.value = 'Creating article...'
    
    try {
      const article = await createArticle(inspirationId, title)
      currentArticle.value = article
      articles.value.push(article)
      
      return article
    } catch (err) {
      generationError.value = err.message || 'Failed to create article'
      console.error('[Article Store] Create article error:', err)
      throw err
    }
  }

  /**
   * Start the full generation workflow (outline + content)
   * 
   * @param {string} articleId - The article ID
   * @returns {Promise<Object>} The completed article
   * 
   * Note: This method does NOT use WebSocket for progress updates.
   * WebSocket connection should be established separately in the component.
   * 
   * Validates Requirements: 6.4, 6.5
   */
  async function startGeneration(articleId) {
    isGenerating.value = true
    generationError.value = null
    
    try {
      // Generate outline (no client_id - WebSocket is handled separately)
      generationMessage.value = 'Generating outline...'
      await apiGenerateOutline(articleId)
      
      // Generate content (no client_id - WebSocket is handled separately)
      generationMessage.value = 'Generating content...'
      const article = await apiGenerateContent(articleId, null)
      
      generationProgress.value = 100
      generationMessage.value = 'Generation complete!'
      isGenerating.value = false
      
      // Update current article and list
      currentArticle.value = article
      const index = articles.value.findIndex(a => a.id === articleId)
      if (index !== -1) {
        articles.value[index] = article
      }
      
      return article
    } catch (err) {
      generationError.value = err.message || 'Failed to generate article'
      isGenerating.value = false
      console.error('[Article Store] Generation error:', err)
      throw err
    }
  }

  /**
   * Update generation progress from WebSocket messages
   * 
   * @param {number} progress - Progress percentage (0-100)
   * @param {string} message - Progress message
   * 
   * Validates Requirements: 6.6
   */
  function updateProgress(progress, message) {
    generationProgress.value = progress
    generationMessage.value = message
  }

  /**
   * Reset generation state
   * 
   * Validates Requirements: 6.2
   */
  function resetGeneration() {
    isGenerating.value = false
    generationProgress.value = 0
    generationMessage.value = ''
    generationError.value = null
  }

  /**
   * Get an article by ID from local state
   * 
   * @param {string} id - The article ID
   * @returns {Object|null} The article or null if not found
   */
  function getArticleById(id) {
    return articles.value.find(article => article.id === id) || null
  }

  /**
   * Set the current article
   * 
   * @param {Object|null} article - The article to set as current
   */
  function setCurrentArticle(article) {
    currentArticle.value = article
  }

  /**
   * Clear error state
   */
  function clearError() {
    error.value = null
  }

  /**
   * Reset store to initial state
   */
  function reset() {
    articles.value = []
    currentArticle.value = null
    loading.value = false
    error.value = null
  }

  /**
   * Delete an article
   * 
   * @param {string} id - The article ID
   * @returns {Promise<void>}
   */
  async function deleteArticle(id) {
    loading.value = true
    error.value = null
    
    try {
      await apiDeleteArticle(id)
      
      // Remove from local state
      const index = articles.value.findIndex(art => art.id === id)
      if (index !== -1) {
        articles.value.splice(index, 1)
      }
      
      // Clear current article if it was deleted
      if (currentArticle.value && currentArticle.value.id === id) {
        currentArticle.value = null
      }
    } catch (err) {
      error.value = err.message || 'Failed to delete article'
      console.error('[Article Store] Delete error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Update article outline
   * 
   * @param {string} id - The article ID
   * @param {Object} outline - Outline data with sections array
   * @returns {Promise<Object>} Updated article
   */
  async function updateOutline(id, outline) {
    loading.value = true
    error.value = null
    
    try {
      const response = await apiUpdateArticleOutline(id, outline)
      const updatedArticle = response.data
      
      // Update in local state
      const index = articles.value.findIndex(art => art.id === id)
      if (index !== -1) {
        articles.value[index] = updatedArticle
      }
      
      // Update current article if it matches
      if (currentArticle.value && currentArticle.value.id === id) {
        currentArticle.value = updatedArticle
      }
      
      return updatedArticle
    } catch (err) {
      error.value = err.message || 'Failed to update outline'
      console.error('[Article Store] Update outline error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    // State
    articles,
    currentArticle,
    loading,
    error,
    generationProgress,
    generationMessage,
    isGenerating,
    generationError,
    
    // Computed
    draftArticles,
    reviewArticles,
    publishedArticles,
    getArticlesByStatus,
    hasContent,
    hasOutline,
    
    // Actions
    fetchArticles,
    fetchArticle,
    createNewArticle,
    startGeneration,
    updateProgress,
    resetGeneration,
    generateOutline,
    generateContent,
    updateContent,
    updateStatus,
    optimizeContent,
    exportArticle,
    getArticleById,
    setCurrentArticle,
    deleteArticle,
    updateOutline,
    clearError,
    reset
  }
})
