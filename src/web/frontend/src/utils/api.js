import axios from 'axios'
import { API_BASE_URL, API_TIMEOUTS } from '@/config/api.config'

/**
 * API Client Configuration
 * 
 * Provides a configured Axios instance with:
 * - Base URL configuration from environment
 * - Request/response interceptors for error handling
 * - Timeout configuration
 * - Automatic error transformation to user-friendly messages
 */

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUTS.DEFAULT,
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * Request interceptor
 * Adds authentication tokens and custom headers to outgoing requests
 */
api.interceptors.request.use(
  (config) => {
    // Add timestamp for request tracking
    config.metadata = { startTime: new Date() }
    
    // Add any auth tokens from localStorage if available
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    // Log request with timeout information
    if (import.meta.env.DEV) {
      console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`, {
        data: config.data,
        timeout: config.timeout,
        timeoutMinutes: config.timeout ? (config.timeout / 60000).toFixed(1) : 'default'
      })
    }
    
    // CRITICAL: Log timeout for generate-content requests to help debug
    if (config.url && config.url.includes('generate-content')) {
      console.log(`[TIMEOUT DEBUG] generate-content request timeout: ${config.timeout}ms (${(config.timeout / 60000).toFixed(1)} minutes)`)
    }
    
    return config
  },
  (error) => {
    console.error('[API Request Error]', error)
    return Promise.reject(error)
  }
)

/**
 * Response interceptor
 * Handles errors globally and transforms them to user-friendly messages
 */
api.interceptors.response.use(
  (response) => {
    // Log response time in development
    if (import.meta.env.DEV && response.config.metadata) {
      const duration = new Date() - response.config.metadata.startTime
      console.log(`[API Response] ${response.config.method?.toUpperCase()} ${response.config.url} - ${duration}ms`)
    }
    
    return response
  },
  (error) => {
    // Calculate request duration if available
    let duration = null
    if (error.config?.metadata) {
      duration = new Date() - error.config.metadata.startTime
    }
    
    // Enhanced error handling with user-friendly messages
    let errorMessage = 'An unexpected error occurred'
    let errorType = 'UnknownError'
    let suggestion = 'Please try again later'
    let details = null
    
    if (error.response) {
      // Server responded with error status
      const status = error.response.status
      const data = error.response.data
      
      // Extract error information from response
      if (data && typeof data === 'object') {
        errorMessage = data.message || data.error || errorMessage
        errorType = data.error || `HTTP${status}Error`
        suggestion = data.suggestion || suggestion
        details = data.details || null
      }
      
      // Provide specific messages for common HTTP status codes
      switch (status) {
        case 400:
          errorType = 'ValidationError'
          suggestion = suggestion || 'Please check your input and try again'
          break
        case 401:
          errorType = 'AuthenticationError'
          errorMessage = 'Authentication required'
          suggestion = 'Please log in and try again'
          break
        case 403:
          errorType = 'AuthorizationError'
          errorMessage = 'You do not have permission to perform this action'
          suggestion = 'Please contact an administrator'
          break
        case 404:
          errorType = 'NotFoundError'
          errorMessage = data?.message || 'The requested resource was not found'
          suggestion = 'Please verify the ID and try again'
          break
        case 422:
          errorType = 'ValidationError'
          errorMessage = 'Invalid input data'
          suggestion = 'Please check your input fields'
          break
        case 429:
          errorType = 'RateLimitError'
          errorMessage = 'Too many requests'
          suggestion = 'Please wait a moment and try again'
          break
        case 500:
          errorType = 'ServerError'
          errorMessage = 'Internal server error'
          suggestion = 'Please try again later or contact support'
          break
        case 502:
          errorType = 'AIProviderError'
          errorMessage = 'Content generation service unavailable'
          suggestion = 'Please try again in a moment'
          break
        case 503:
          errorType = 'ServiceUnavailableError'
          errorMessage = 'Service temporarily unavailable'
          suggestion = 'Please try again in a few moments'
          break
      }
      
      console.error(`[API Error] ${status} ${errorType}:`, errorMessage, details)
    } else if (error.request) {
      // Request made but no response received
      errorType = 'NetworkError'
      errorMessage = 'Connection failed'
      suggestion = 'Please check your internet connection and try again'
      
      // Check if this is a timeout error
      if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
        errorType = 'TimeoutError'
        errorMessage = 'Request timed out'
        suggestion = 'The operation took too long. Please try again.'
        
        // Log detailed timeout information
        console.error('[API Timeout Error]', {
          url: error.config?.url,
          method: error.config?.method,
          configuredTimeout: error.config?.timeout,
          duration: duration,
          message: error.message
        })
      } else {
        console.error('[API Network Error]', error.message)
      }
    } else {
      // Something else happened in setting up the request
      errorType = 'RequestError'
      errorMessage = error.message || errorMessage
      console.error('[API Request Setup Error]', error.message)
    }
    
    // Log duration if available
    if (duration !== null && import.meta.env.DEV) {
      console.log(`[API Error Duration] ${duration}ms`)
    }
    
    // Create enhanced error object
    const enhancedError = new Error(errorMessage)
    enhancedError.type = errorType
    enhancedError.suggestion = suggestion
    enhancedError.details = details
    enhancedError.status = error.response?.status
    enhancedError.originalError = error
    
    return Promise.reject(enhancedError)
  }
)

/**
 * Helper function to check if an error is a network error
 * @param {Error} error - The error to check
 * @returns {boolean} True if the error is a network error
 */
export function isNetworkError(error) {
  return error.type === 'NetworkError' || !error.status
}

/**
 * Helper function to check if an error is a validation error
 * @param {Error} error - The error to check
 * @returns {boolean} True if the error is a validation error
 */
export function isValidationError(error) {
  return error.type === 'ValidationError' || error.status === 400 || error.status === 422
}

/**
 * Helper function to check if an error is a server error
 * @param {Error} error - The error to check
 * @returns {boolean} True if the error is a server error
 */
export function isServerError(error) {
  return error.status >= 500
}

/**
 * Helper function to format error for display
 * @param {Error} error - The error to format
 * @returns {Object} Formatted error object with message, type, and suggestion
 */
export function formatError(error) {
  return {
    message: error.message || 'An unexpected error occurred',
    type: error.type || 'UnknownError',
    suggestion: error.suggestion || 'Please try again later',
    details: error.details || null
  }
}

export default api

// ============================================================================
// Article API Methods
// ============================================================================

/**
 * Create a new article from an inspiration
 * @param {string} inspirationId - The ID of the inspiration
 * @param {string} title - The article title
 * @returns {Promise<Object>} The created article object
 * @throws {Error} If the request fails
 * 
 * Requirements: 8.1, 8.5, 8.6
 */
export async function createArticle(inspirationId, title) {
  try {
    const response = await api.post('/api/articles', {
      inspiration_id: inspirationId,
      title: title
    })
    return response.data
  } catch (error) {
    // Error is already enhanced by interceptor
    throw error
  }
}

/**
 * Generate outline for an article
 * @param {string} articleId - The ID of the article
 * @param {string} clientId - Optional WebSocket client ID for real-time updates
 * @returns {Promise<Object>} The article with generated outline
 * @throws {Error} If the request fails
 */
export async function generateOutline(articleId, clientId = null) {
  try {
    const params = clientId ? { client_id: clientId } : {}
    const response = await api.post(
      `/api/articles/${articleId}/generate-outline`, 
      {}, 
      { 
        params,
        timeout: API_TIMEOUTS.AI_GENERATION
      }
    )
    return response.data
  } catch (error) {
    throw error
  }
}

/**
 * Generate content for an article
 * @param {string} articleId - The ID of the article
 * @param {Array<string>} sectionTitles - Optional array of section titles to generate
 * @param {string} clientId - Optional WebSocket client ID for real-time updates
 * @returns {Promise<Object>} The article with generated content
 * @throws {Error} If the request fails
 */
export async function generateContent(articleId, sectionTitles = null, clientId = null) {
  try {
    const params = clientId ? { client_id: clientId } : {}
    const response = await api.post(
      `/api/articles/${articleId}/generate-content`,
      { section_titles: sectionTitles },
      { 
        params,
        timeout: API_TIMEOUTS.AI_GENERATION
      }
    )
    return response.data
  } catch (error) {
    throw error
  }
}

/**
 * Get article by ID
 * @param {string} articleId - The ID of the article
 * @returns {Promise<Object>} The article object
 * @throws {Error} If the request fails
 */
export async function getArticle(articleId) {
  try {
    const response = await api.get(`/api/articles/${articleId}`)
    return response.data
  } catch (error) {
    throw error
  }
}

/**
 * List all articles with optional status filter
 * @param {string} status - Optional status filter (draft, review, published)
 * @returns {Promise<Array>} Array of article objects
 * @throws {Error} If the request fails
 */
export async function listArticles(status = null) {
  try {
    const params = status ? { status } : {}
    const response = await api.get('/api/articles', { params })
    return response.data
  } catch (error) {
    throw error
  }
}

/**
 * Update article content
 * @param {string} articleId - The ID of the article
 * @param {Object} sections - Object mapping section titles to content
 * @returns {Promise<Object>} The updated article
 * @throws {Error} If the request fails
 */
export async function updateArticleContent(articleId, sections) {
  try {
    const response = await api.put(
      `/api/articles/${articleId}/content`,
      { sections }
    )
    return response.data
  } catch (error) {
    throw error
  }
}

/**
 * Update article status
 * @param {string} articleId - The ID of the article
 * @param {string} status - The new status (draft, review, published)
 * @returns {Promise<Object>} The updated article
 * @throws {Error} If the request fails
 */
export async function updateArticleStatus(articleId, status) {
  try {
    const response = await api.put(
      `/api/articles/${articleId}/status`,
      { status }
    )
    return response.data
  } catch (error) {
    throw error
  }
}

/**
 * Optimize article content using AI
 * @param {string} articleId - The ID of the article
 * @param {string} optimizationType - Type of optimization (general, grammar, style, readability)
 * @returns {Promise<Object>} The optimized article
 * @throws {Error} If the request fails
 */
export async function optimizeArticle(articleId, optimizationType = 'general') {
  try {
    const response = await api.post(
      `/api/articles/${articleId}/optimize`,
      { optimization_type: optimizationType },
      {
        timeout: API_TIMEOUTS.AI_GENERATION  // Use AI timeout for optimization
      }
    )
    return response.data
  } catch (error) {
    throw error
  }
}

/**
 * Export article to markdown
 * @param {string} articleId - The ID of the article
 * @returns {Promise<string>} The markdown content
 * @throws {Error} If the request fails
 */
export async function exportArticle(articleId) {
  try {
    const response = await api.get(`/api/articles/${articleId}/export`)
    return response.data
  } catch (error) {
    throw error
  }
}


/**
 * Delete an inspiration
 * @param {string} inspirationId - Inspiration ID
 * @returns {Promise<void>}
 */
export const deleteInspiration = (inspirationId) => {
  return api.delete(`/api/inspirations/${inspirationId}`)
}

/**
 * Delete an article
 * @param {string} articleId - Article ID
 * @returns {Promise<void>}
 */
export const deleteArticle = (articleId) => {
  return api.delete(`/api/articles/${articleId}`)
}

/**
 * Update article outline
 * @param {string} articleId - Article ID
 * @param {Object} outline - Outline data with sections array
 * @returns {Promise<Object>} Updated article
 */
export const updateArticleOutline = (articleId, outline) => {
  return api.put(`/api/articles/${articleId}/outline`, outline, {
    timeout: API_TIMEOUTS.DEFAULT
  })
}
