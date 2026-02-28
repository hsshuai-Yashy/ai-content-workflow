/**
 * API Configuration
 * 
 * Centralized configuration for API client settings
 */

/**
 * API Timeout Configuration (in milliseconds)
 * 
 * These values can be overridden by environment variables:
 * - VITE_API_TIMEOUT_DEFAULT: Default timeout for all requests
 * - VITE_API_TIMEOUT_AI: Timeout for AI generation requests
 */
export const API_TIMEOUTS = {
  // Default timeout for regular API requests (30 seconds)
  DEFAULT: parseInt(import.meta.env.VITE_API_TIMEOUT_DEFAULT) || 30000,
  
  // Timeout for AI generation requests (5 minutes)
  // Used for: generate-outline, generate-content, optimize
  AI_GENERATION: parseInt(import.meta.env.VITE_API_TIMEOUT_AI) || 300000,
  
  // Specific timeouts (can be customized)
  CREATE_ARTICLE: parseInt(import.meta.env.VITE_API_TIMEOUT_CREATE) || 30000,
  UPDATE_ARTICLE: parseInt(import.meta.env.VITE_API_TIMEOUT_UPDATE) || 30000,
  LIST_ARTICLES: parseInt(import.meta.env.VITE_API_TIMEOUT_LIST) || 30000,
  GET_ARTICLE: parseInt(import.meta.env.VITE_API_TIMEOUT_GET) || 30000,
}

/**
 * API Base URL Configuration
 */
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

/**
 * Get timeout for specific operation
 * @param {string} operation - Operation name
 * @returns {number} Timeout in milliseconds
 */
export function getTimeout(operation) {
  const aiOperations = [
    'generate-outline',
    'generate-content',
    'optimize',
    'generate',
  ]
  
  if (aiOperations.some(op => operation.includes(op))) {
    return API_TIMEOUTS.AI_GENERATION
  }
  
  return API_TIMEOUTS.DEFAULT
}

export default {
  API_TIMEOUTS,
  API_BASE_URL,
  getTimeout,
}
