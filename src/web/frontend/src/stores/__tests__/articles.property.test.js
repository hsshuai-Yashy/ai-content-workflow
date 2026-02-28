import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useArticleStore } from '../articles'
import fc from 'fast-check'

// Mock the API module
vi.mock('@/utils/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn()
  },
  createArticle: vi.fn(),
  generateOutline: vi.fn(),
  generateContent: vi.fn()
}))

describe('Article Store - Property Tests', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  describe('Property 7: Store maintains current article state', () => {
    /**
     * **Validates: Requirements 6.1**
     * 
     * For any article created through the store, the currentArticle state 
     * should always reflect the most recently created or updated article.
     */
    it('should maintain current article state after creation', () => {
      fc.assert(
        fc.property(
          fc.record({
            id: fc.uuid(),
            inspiration_id: fc.uuid(),
            title: fc.string({ minLength: 1, maxLength: 500 }),
            status: fc.constantFrom('draft', 'generating', 'completed', 'failed'),
            outline: fc.option(fc.array(fc.string()), { nil: null }),
            content: fc.option(fc.string(), { nil: null }),
            created_at: fc.date().map(d => d.toISOString()),
            updated_at: fc.date().map(d => d.toISOString())
          }),
          async (article) => {
            const store = useArticleStore()
            const { createArticle } = await import('@/utils/api')
            
            // Mock the API to return the article
            createArticle.mockResolvedValue(article)
            
            // Create the article
            await store.createNewArticle(article.inspiration_id, article.title)
            
            // Verify currentArticle is set correctly
            expect(store.currentArticle).toEqual(article)
            expect(store.currentArticle.id).toBe(article.id)
            expect(store.currentArticle.title).toBe(article.title)
            
            // Verify article is added to articles list
            expect(store.articles).toContainEqual(article)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should maintain current article state after updates', () => {
      fc.assert(
        fc.property(
          fc.record({
            id: fc.uuid(),
            inspiration_id: fc.uuid(),
            title: fc.string({ minLength: 1, maxLength: 500 }),
            status: fc.constantFrom('draft', 'review', 'published'),
            content: fc.dictionary(fc.string(), fc.string())
          }),
          (article) => {
            const store = useArticleStore()
            
            // Set initial article
            store.currentArticle = { ...article, content: {} }
            store.articles = [{ ...article, content: {} }]
            
            // Update with new content
            const updatedArticle = { ...article }
            store.currentArticle = updatedArticle
            
            // Verify currentArticle reflects the update
            expect(store.currentArticle).toEqual(updatedArticle)
            expect(store.currentArticle.id).toBe(article.id)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should maintain article in list after setting current', () => {
      fc.assert(
        fc.property(
          fc.array(
            fc.record({
              id: fc.uuid(),
              title: fc.string({ minLength: 1, maxLength: 100 }),
              status: fc.constantFrom('draft', 'review', 'published')
            }),
            { minLength: 1, maxLength: 10 }
          ),
          (articles) => {
            const store = useArticleStore()
            
            // Set articles list
            store.articles = articles
            
            // Pick a random article to set as current
            const selectedArticle = articles[0]
            store.setCurrentArticle(selectedArticle)
            
            // Verify currentArticle is set
            expect(store.currentArticle).toEqual(selectedArticle)
            
            // Verify article still exists in list
            expect(store.articles).toContainEqual(selectedArticle)
            expect(store.articles.length).toBe(articles.length)
          }
        ),
        { numRuns: 100 }
      )
    })
  })

  describe('Property 8: Store maintains progress state', () => {
    /**
     * **Validates: Requirements 6.2, 6.6**
     * 
     * For any progress update received, the store's generationProgress 
     * and generationMessage should be updated to match the received values.
     */
    it('should update progress state correctly', () => {
      fc.assert(
        fc.property(
          fc.integer({ min: 0, max: 100 }),
          fc.string({ minLength: 1, maxLength: 200 }),
          (progress, message) => {
            const store = useArticleStore()
            
            // Update progress
            store.updateProgress(progress, message)
            
            // Verify state is updated
            expect(store.generationProgress).toBe(progress)
            expect(store.generationMessage).toBe(message)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should maintain progress state across multiple updates', () => {
      fc.assert(
        fc.property(
          fc.array(
            fc.record({
              progress: fc.integer({ min: 0, max: 100 }),
              message: fc.string({ minLength: 1, maxLength: 200 })
            }),
            { minLength: 1, maxLength: 20 }
          ),
          (updates) => {
            const store = useArticleStore()
            
            // Apply all updates
            updates.forEach(update => {
              store.updateProgress(update.progress, update.message)
            })
            
            // Verify final state matches last update
            const lastUpdate = updates[updates.length - 1]
            expect(store.generationProgress).toBe(lastUpdate.progress)
            expect(store.generationMessage).toBe(lastUpdate.message)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should reset progress state correctly', () => {
      fc.assert(
        fc.property(
          fc.integer({ min: 0, max: 100 }),
          fc.string({ minLength: 1, maxLength: 200 }),
          fc.boolean(),
          fc.option(fc.string(), { nil: null }),
          (progress, message, isGenerating, error) => {
            const store = useArticleStore()
            
            // Set some progress state
            store.generationProgress = progress
            store.generationMessage = message
            store.isGenerating = isGenerating
            store.generationError = error
            
            // Reset
            store.resetGeneration()
            
            // Verify all generation state is reset
            expect(store.generationProgress).toBe(0)
            expect(store.generationMessage).toBe('')
            expect(store.isGenerating).toBe(false)
            expect(store.generationError).toBe(null)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should handle progress boundaries correctly', () => {
      fc.assert(
        fc.property(
          fc.constantFrom(0, 25, 50, 75, 100),
          fc.string(),
          (progress, message) => {
            const store = useArticleStore()
            
            store.updateProgress(progress, message)
            
            // Verify progress is within valid range
            expect(store.generationProgress).toBeGreaterThanOrEqual(0)
            expect(store.generationProgress).toBeLessThanOrEqual(100)
            expect(store.generationProgress).toBe(progress)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should maintain isGenerating flag during generation lifecycle', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          fc.string({ minLength: 1, maxLength: 100 }),
          async (inspirationId, title) => {
            const store = useArticleStore()
            const { createArticle } = await import('@/utils/api')
            
            const mockArticle = {
              id: fc.sample(fc.uuid(), 1)[0],
              inspiration_id: inspirationId,
              title: title,
              status: 'draft'
            }
            
            createArticle.mockResolvedValue(mockArticle)
            
            // Initially not generating
            expect(store.isGenerating).toBe(false)
            
            // Start creation
            const promise = store.createNewArticle(inspirationId, title)
            
            // Should be generating during creation
            expect(store.isGenerating).toBe(true)
            
            await promise
            
            // Note: isGenerating stays true after createNewArticle
            // It's only reset by resetGeneration or when startGeneration completes
            expect(store.isGenerating).toBe(true)
          }
        ),
        { numRuns: 50 }
      )
    })
  })

  describe('Property: Store error handling', () => {
    /**
     * For any error during article creation, the store should capture
     * the error and maintain consistent state.
     */
    it('should handle creation errors consistently', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          fc.string({ minLength: 1, maxLength: 100 }),
          fc.string({ minLength: 1, maxLength: 200 }),
          async (inspirationId, title, errorMessage) => {
            const store = useArticleStore()
            const { createArticle } = await import('@/utils/api')
            
            // Mock API to throw error
            createArticle.mockRejectedValue(new Error(errorMessage))
            
            // Attempt to create article
            await expect(
              store.createNewArticle(inspirationId, title)
            ).rejects.toThrow(errorMessage)
            
            // Verify error is captured
            expect(store.generationError).toBe(errorMessage)
            
            // Verify currentArticle is not set
            expect(store.currentArticle).toBe(null)
          }
        ),
        { numRuns: 50 }
      )
    })
  })

  describe('Property: Store article list management', () => {
    /**
     * For any article added to the store, it should be findable by ID
     * and maintain its properties.
     */
    it('should maintain article list integrity', () => {
      fc.assert(
        fc.property(
          fc.array(
            fc.record({
              id: fc.uuid(),
              title: fc.string({ minLength: 1, maxLength: 100 }),
              status: fc.constantFrom('draft', 'review', 'published')
            }),
            { minLength: 1, maxLength: 20 }
          ),
          (articles) => {
            const store = useArticleStore()
            
            // Set articles
            store.articles = articles
            
            // Verify each article can be found by ID
            articles.forEach(article => {
              const found = store.getArticleById(article.id)
              expect(found).toEqual(article)
              expect(found.id).toBe(article.id)
              expect(found.title).toBe(article.title)
              expect(found.status).toBe(article.status)
            })
            
            // Verify list length
            expect(store.articles.length).toBe(articles.length)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should filter articles by status correctly', () => {
      fc.assert(
        fc.property(
          fc.array(
            fc.record({
              id: fc.uuid(),
              title: fc.string({ minLength: 1, maxLength: 100 }),
              status: fc.constantFrom('draft', 'review', 'published')
            }),
            { minLength: 5, maxLength: 20 }
          ),
          (articles) => {
            const store = useArticleStore()
            store.articles = articles
            
            // Test each status filter
            const statuses = ['draft', 'review', 'published']
            statuses.forEach(status => {
              const filtered = store.getArticlesByStatus(status)
              const expected = articles.filter(a => a.status === status)
              
              expect(filtered.length).toBe(expected.length)
              filtered.forEach(article => {
                expect(article.status).toBe(status)
              })
            })
          }
        ),
        { numRuns: 100 }
      )
    })
  })
})
