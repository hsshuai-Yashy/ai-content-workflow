import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/utils/api'
import { deleteInspiration as apiDeleteInspiration } from '@/utils/api'

/**
 * Inspiration Store
 * 
 * Manages inspiration state including:
 * - List of all inspirations
 * - Loading and error states
 * - Filtered views by tags
 * - CRUD operations via API
 * 
 * Validates Requirements: 3.1, 3.2, 3.5, 3.6
 */
export const useInspirationStore = defineStore('inspirations', () => {
  // State
  const inspirations = ref([])
  const loading = ref(false)
  const error = ref(null)

  // Computed properties
  
  /**
   * Get inspirations grouped by tag
   * Returns an object where keys are tags and values are arrays of inspirations
   * 
   * Example: { 'tech': [inspiration1, inspiration2], 'ai': [inspiration1] }
   */
  const inspirationsByTag = computed(() => {
    const grouped = {}
    
    inspirations.value.forEach(inspiration => {
      if (inspiration.tags && Array.isArray(inspiration.tags)) {
        inspiration.tags.forEach(tag => {
          if (!grouped[tag]) {
            grouped[tag] = []
          }
          grouped[tag].push(inspiration)
        })
      }
    })
    
    return grouped
  })

  /**
   * Get all unique tags from all inspirations
   * Returns a sorted array of unique tag strings
   */
  const allTags = computed(() => {
    const tagSet = new Set()
    
    inspirations.value.forEach(inspiration => {
      if (inspiration.tags && Array.isArray(inspiration.tags)) {
        inspiration.tags.forEach(tag => tagSet.add(tag))
      }
    })
    
    return Array.from(tagSet).sort()
  })

  /**
   * Get inspirations filtered by specific tags
   * Returns a function that takes an array of tags and returns matching inspirations
   */
  const getInspirationsByTags = computed(() => {
    return (tags) => {
      if (!tags || tags.length === 0) {
        return inspirations.value
      }
      
      return inspirations.value.filter(inspiration => {
        if (!inspiration.tags || !Array.isArray(inspiration.tags)) {
          return false
        }
        
        // Return true if inspiration has at least one of the specified tags
        return tags.some(tag => inspiration.tags.includes(tag))
      })
    }
  })

  // Actions
  
  /**
   * Fetch inspirations from the API
   * 
   * @param {Array<string>|null} tags - Optional array of tags to filter by
   * @returns {Promise<void>}
   * 
   * Validates Requirements: 3.1, 3.5
   */
  async function fetchInspirations(tags = null) {
    loading.value = true
    error.value = null
    
    try {
      const params = {}
      if (tags && tags.length > 0) {
        // Join tags with comma for query parameter
        params.tags = tags.join(',')
      }
      
      const response = await api.get('/api/inspirations', { params })
      inspirations.value = response.data
      
      return response.data
    } catch (err) {
      // Extract user-friendly error message
      error.value = err.message || 'Failed to fetch inspirations'
      console.error('[Inspiration Store] Fetch error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Create a new inspiration
   * 
   * @param {string} content - The inspiration content
   * @param {Array<string>} tags - Array of tags for the inspiration
   * @returns {Promise<Object>} The created inspiration
   * 
   * Validates Requirements: 3.1
   */
  async function createInspiration(content, tags = []) {
    loading.value = true
    error.value = null
    
    try {
      // Validate input
      if (!content || content.trim().length === 0) {
        throw new Error('Inspiration content cannot be empty')
      }
      
      const response = await api.post('/api/inspirations', {
        content: content.trim(),
        tags: tags || []
      })
      
      const newInspiration = response.data
      
      // Add to local state
      inspirations.value.unshift(newInspiration)
      
      return newInspiration
    } catch (err) {
      // Extract user-friendly error message
      error.value = err.message || 'Failed to create inspiration'
      console.error('[Inspiration Store] Create error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Get a single inspiration by ID
   * 
   * @param {string} id - The inspiration ID
   * @returns {Object|null} The inspiration or null if not found
   */
  function getInspirationById(id) {
    return inspirations.value.find(inspiration => inspiration.id === id) || null
  }

  /**
   * Clear error state
   */
  function clearError() {
    error.value = null
  }

  /**
   * Delete an inspiration
   * 
   * @param {string} id - The inspiration ID
   * @returns {Promise<void>}
   */
  async function deleteInspiration(id) {
    loading.value = true
    error.value = null
    
    try {
      await apiDeleteInspiration(id)
      
      // Remove from local state
      const index = inspirations.value.findIndex(insp => insp.id === id)
      if (index !== -1) {
        inspirations.value.splice(index, 1)
      }
    } catch (err) {
      error.value = err.message || 'Failed to delete inspiration'
      console.error('[Inspiration Store] Delete error:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * Reset store to initial state
   */
  function reset() {
    inspirations.value = []
    loading.value = false
    error.value = null
  }

  return {
    // State
    inspirations,
    loading,
    error,
    
    // Computed
    inspirationsByTag,
    allTags,
    getInspirationsByTags,
    
    // Actions
    fetchInspirations,
    createInspiration,
    getInspirationById,
    deleteInspiration,
    clearError,
    reset
  }
})
