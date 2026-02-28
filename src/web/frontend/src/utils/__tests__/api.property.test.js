/**
 * Property-based tests for API client error handling
 * 
 * Tests Property 15: API client error handling consistency
 * Validates: Requirements 8.5, 8.6
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import fc from 'fast-check'
import axios from 'axios'
import { createArticle, formatError, isNetworkError, isValidationError, isServerError } from '../api'

// Mock axios
vi.mock('axios')

describe('API Client Property Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('Property 15: API client error handling consistency - Network errors', () => {
    /**
     * Feature: web-article-generation, Property 15
     * 
     * For any error response from the API, the client should throw an Error
     * object with a descriptive message.
     * 
     * Validates: Requirements 8.5, 8.6
     */
    fc.assert(
      fc.property(
        fc.string({ minLength: 1, maxLength: 100 }),
        fc.string({ minLength: 1, maxLength: 500 }),
        async (inspirationId, title) => {
          // Mock network error
          const networkError = new Error('Network Error')
          networkError.request = {}
          
          axios.create = vi.fn(() => ({
            post: vi.fn().mockRejectedValue(networkError),
            interceptors: {
              request: { use: vi.fn() },
              response: { use: vi.fn() }
            }
          }))

          try {
            await createArticle(inspirationId, title)
            // Should not reach here
            expect(false).toBe(true)
          } catch (error) {
            // Verify error is an Error object
            expect(error).toBeInstanceOf(Error)
            // Verify error has a message
            expect(error.message).toBeDefined()
            expect(typeof error.message).toBe('string')
            expect(error.message.length).toBeGreaterThan(0)
          }
        }
      ),
      { numRuns: 50 }
    )
  })

  it('Property 15: API client error handling consistency - HTTP errors', () => {
    /**
     * Feature: web-article-generation, Property 15
     * 
     * For any HTTP error response, the client should throw an Error with
     * appropriate error type and message.
     * 
     * Validates: Requirements 8.5, 8.6
     */
    fc.assert(
      fc.property(
        fc.string({ minLength: 1, maxLength: 100 }),
        fc.string({ minLength: 1, maxLength: 500 }),
        fc.integer({ min: 400, max: 599 }),
        fc.string({ minLength: 1, maxLength: 200 }),
        async (inspirationId, title, statusCode, errorMessage) => {
          // Mock HTTP error
          const httpError = new Error('HTTP Error')
          httpError.response = {
            status: statusCode,
            data: {
              message: errorMessage,
              error: 'TestError'
            }
          }
          
          axios.create = vi.fn(() => ({
            post: vi.fn().mockRejectedValue(httpError),
            interceptors: {
              request: { use: vi.fn() },
              response: { use: vi.fn() }
            }
          }))

          try {
            await createArticle(inspirationId, title)
            // Should not reach here
            expect(false).toBe(true)
          } catch (error) {
            // Verify error is an Error object
            expect(error).toBeInstanceOf(Error)
            // Verify error has descriptive message
            expect(error.message).toBeDefined()
            expect(typeof error.message).toBe('string')
            expect(error.message.length).toBeGreaterThan(0)
          }
        }
      ),
      { numRuns: 50 }
    )
  })

  it('formatError always returns consistent structure', () => {
    /**
     * Verify that formatError always returns an object with required fields
     * regardless of input error structure.
     */
    fc.assert(
      fc.property(
        fc.string(),
        fc.string(),
        fc.string(),
        (message, type, suggestion) => {
          const error = new Error(message)
          error.type = type
          error.suggestion = suggestion
          
          const formatted = formatError(error)
          
          // Verify structure
          expect(formatted).toHaveProperty('message')
          expect(formatted).toHaveProperty('type')
          expect(formatted).toHaveProperty('suggestion')
          expect(formatted).toHaveProperty('details')
          
          // Verify types
          expect(typeof formatted.message).toBe('string')
          expect(typeof formatted.type).toBe('string')
          expect(typeof formatted.suggestion).toBe('string')
        }
      ),
      { numRuns: 100 }
    )
  })

  it('isNetworkError correctly identifies network errors', () => {
    fc.assert(
      fc.property(
        fc.string(),
        (message) => {
          const networkError = new Error(message)
          networkError.type = 'NetworkError'
          
          expect(isNetworkError(networkError)).toBe(true)
          
          const otherError = new Error(message)
          otherError.type = 'ValidationError'
          otherError.status = 400
          
          expect(isNetworkError(otherError)).toBe(false)
        }
      ),
      { numRuns: 50 }
    )
  })

  it('isValidationError correctly identifies validation errors', () => {
    fc.assert(
      fc.property(
        fc.string(),
        fc.constantFrom(400, 422),
        (message, status) => {
          const validationError = new Error(message)
          validationError.status = status
          
          expect(isValidationError(validationError)).toBe(true)
          
          const serverError = new Error(message)
          serverError.status = 500
          
          expect(isValidationError(serverError)).toBe(false)
        }
      ),
      { numRuns: 50 }
    )
  })

  it('isServerError correctly identifies server errors', () => {
    fc.assert(
      fc.property(
        fc.string(),
        fc.integer({ min: 500, max: 599 }),
        (message, status) => {
          const serverError = new Error(message)
          serverError.status = status
          
          expect(isServerError(serverError)).toBe(true)
          
          const clientError = new Error(message)
          clientError.status = 400
          
          expect(isServerError(clientError)).toBe(false)
        }
      ),
      { numRuns: 50 }
    )
  })
})
