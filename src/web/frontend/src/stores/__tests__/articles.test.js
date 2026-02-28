import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useArticleStore } from '../articles'
import api from '@/utils/api'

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

describe('Article Store', () => {
  beforeEach(() => {
    // Create a fresh pinia instance for each test
    setActivePinia(createPinia())
    // Clear all mocks
    vi.clearAllMocks()
  })

  describe('State Management', () => {
    it('should initialize with empty state', () => {
      const store = useArticleStore()
      
      expect(store.articles).toEqual([])
      expect(store.currentArticle).toBe(null)
      expect(store.loading).toBe(false)
      expect(store.error).toBe(null)
    })

    it('should reset to initial state', () => {
      const store = useArticleStore()
      
      // Modify state
      store.articles = [{ id: '1', title: 'test', status: 'draft' }]
      store.currentArticle = { id: '1', title: 'test' }
      store.loading = true
      store.error = 'error'
      
      // Reset
      store.reset()
      
      expect(store.articles).toEqual([])
      expect(store.currentArticle).toBe(null)
      expect(store.loading).toBe(false)
      expect(store.error).toBe(null)
    })
  })

  describe('Computed Properties', () => {
    it('should filter draft articles', () => {
      const store = useArticleStore()
      
      store.articles = [
        { id: '1', title: 'test1', status: 'draft' },
        { id: '2', title: 'test2', status: 'published' },
        { id: '3', title: 'test3', status: 'draft' }
      ]
      
      expect(store.draftArticles).toHaveLength(2)
      expect(store.draftArticles.map(a => a.id)).toEqual(['1', '3'])
    })

    it('should filter review articles', () => {
      const store = useArticleStore()
      
      store.articles = [
        { id: '1', title: 'test1', status: 'draft' },
        { id: '2', title: 'test2', status: 'review' },
        { id: '3', title: 'test3', status: 'review' }
      ]
      
      expect(store.reviewArticles).toHaveLength(2)
      expect(store.reviewArticles.map(a => a.id)).toEqual(['2', '3'])
    })

    it('should filter published articles', () => {
      const store = useArticleStore()
      
      store.articles = [
        { id: '1', title: 'test1', status: 'draft' },
        { id: '2', title: 'test2', status: 'published' }
      ]
      
      expect(store.publishedArticles).toHaveLength(1)
      expect(store.publishedArticles[0].id).toBe('2')
    })

    it('should filter articles by status', () => {
      const store = useArticleStore()
      
      store.articles = [
        { id: '1', title: 'test1', status: 'draft' },
        { id: '2', title: 'test2', status: 'published' }
      ]
      
      const filtered = store.getArticlesByStatus('draft')
      
      expect(filtered).toHaveLength(1)
      expect(filtered[0].id).toBe('1')
    })

    it('should return all articles when no status specified', () => {
      const store = useArticleStore()
      
      store.articles = [
        { id: '1', title: 'test1', status: 'draft' },
        { id: '2', title: 'test2', status: 'published' }
      ]
      
      const filtered = store.getArticlesByStatus(null)
      
      expect(filtered).toHaveLength(2)
    })

    it('should check if current article has content', () => {
      const store = useArticleStore()
      
      store.currentArticle = { id: '1', content: { section1: 'content' } }
      expect(store.hasContent).toBe(true)
      
      store.currentArticle = { id: '1', content: {} }
      expect(store.hasContent).toBe(false)
      
      store.currentArticle = { id: '1' }
      expect(store.hasContent).toBe(false)
    })

    it('should check if current article has outline', () => {
      const store = useArticleStore()
      
      store.currentArticle = { 
        id: '1', 
        outline: { sections: [{ title: 'Section 1' }] } 
      }
      expect(store.hasOutline).toBe(true)
      
      store.currentArticle = { id: '1', outline: { sections: [] } }
      expect(store.hasOutline).toBe(false)
      
      store.currentArticle = { id: '1' }
      expect(store.hasOutline).toBe(false)
    })
  })

  describe('Actions', () => {
    describe('fetchArticles', () => {
      it('should fetch articles successfully', async () => {
        const store = useArticleStore()
        const mockData = [
          { id: '1', title: 'test1', status: 'draft' },
          { id: '2', title: 'test2', status: 'published' }
        ]
        
        api.get.mockResolvedValue({ data: mockData })
        
        await store.fetchArticles()
        
        expect(api.get).toHaveBeenCalledWith('/api/articles', { params: {} })
        expect(store.articles).toEqual(mockData)
        expect(store.loading).toBe(false)
        expect(store.error).toBe(null)
      })

      it('should fetch articles with status filter', async () => {
        const store = useArticleStore()
        const mockData = [{ id: '1', title: 'test1', status: 'draft' }]
        
        api.get.mockResolvedValue({ data: mockData })
        
        await store.fetchArticles('draft')
        
        expect(api.get).toHaveBeenCalledWith('/api/articles', { 
          params: { status: 'draft' } 
        })
        expect(store.articles).toEqual(mockData)
      })

      it('should handle fetch error', async () => {
        const store = useArticleStore()
        const error = new Error('Network error')
        
        api.get.mockRejectedValue(error)
        
        await expect(store.fetchArticles()).rejects.toThrow('Network error')
        expect(store.error).toBe('Network error')
        expect(store.loading).toBe(false)
      })
    })

    describe('fetchArticle', () => {
      it('should fetch single article successfully', async () => {
        const store = useArticleStore()
        const mockArticle = { id: '1', title: 'test', status: 'draft' }
        
        api.get.mockResolvedValue({ data: mockArticle })
        
        await store.fetchArticle('1')
        
        expect(api.get).toHaveBeenCalledWith('/api/articles/1')
        expect(store.currentArticle).toEqual(mockArticle)
        expect(store.loading).toBe(false)
      })

      it('should update article in list when fetched', async () => {
        const store = useArticleStore()
        store.articles = [
          { id: '1', title: 'old', status: 'draft' },
          { id: '2', title: 'test2', status: 'draft' }
        ]
        
        const updatedArticle = { id: '1', title: 'updated', status: 'published' }
        api.get.mockResolvedValue({ data: updatedArticle })
        
        await store.fetchArticle('1')
        
        expect(store.articles[0]).toEqual(updatedArticle)
      })
    })

    describe('generateOutline', () => {
      it('should generate outline successfully', async () => {
        const store = useArticleStore()
        const mockArticle = { 
          id: '1', 
          title: 'test',
          outline: { sections: [{ title: 'Section 1' }] }
        }
        
        api.post.mockResolvedValue({ data: mockArticle })
        
        await store.generateOutline('1', 'insp-1', 'Test Title')
        
        expect(api.post).toHaveBeenCalledWith('/api/articles/1/generate-outline', {
          inspiration_id: 'insp-1',
          title: 'Test Title'
        })
        expect(store.currentArticle).toEqual(mockArticle)
      })
    })

    describe('generateContent', () => {
      it('should generate content successfully', async () => {
        const store = useArticleStore()
        const mockArticle = { 
          id: '1', 
          content: { section1: 'content' }
        }
        
        api.post.mockResolvedValue({ data: mockArticle })
        
        await store.generateContent('1')
        
        expect(api.post).toHaveBeenCalledWith(
          '/api/articles/1/generate-content',
          {}
        )
        expect(store.currentArticle).toEqual(mockArticle)
      })

      it('should generate content for specific sections', async () => {
        const store = useArticleStore()
        const mockArticle = { id: '1', content: {} }
        
        api.post.mockResolvedValue({ data: mockArticle })
        
        await store.generateContent('1', ['Section 1', 'Section 2'])
        
        expect(api.post).toHaveBeenCalledWith(
          '/api/articles/1/generate-content',
          { section_titles: ['Section 1', 'Section 2'] }
        )
      })
    })

    describe('updateContent', () => {
      it('should update content successfully', async () => {
        const store = useArticleStore()
        const sections = { section1: 'updated content' }
        const mockArticle = { id: '1', content: sections }
        
        api.put.mockResolvedValue({ data: mockArticle })
        
        await store.updateContent('1', sections)
        
        expect(api.put).toHaveBeenCalledWith(
          '/api/articles/1/content',
          { sections }
        )
        expect(store.currentArticle).toEqual(mockArticle)
      })

      it('should validate sections parameter', async () => {
        const store = useArticleStore()
        
        await expect(store.updateContent('1', null)).rejects.toThrow(
          'Sections must be an object'
        )
      })
    })

    describe('updateStatus', () => {
      it('should update status successfully', async () => {
        const store = useArticleStore()
        const mockArticle = { id: '1', status: 'published' }
        
        api.put.mockResolvedValue({ data: mockArticle })
        
        await store.updateStatus('1', 'published')
        
        expect(api.put).toHaveBeenCalledWith(
          '/api/articles/1/status',
          { status: 'published' }
        )
        expect(store.currentArticle).toEqual(mockArticle)
      })

      it('should validate status value', async () => {
        const store = useArticleStore()
        
        await expect(store.updateStatus('1', 'invalid')).rejects.toThrow(
          'Invalid status'
        )
      })
    })

    describe('optimizeContent', () => {
      it('should optimize content successfully', async () => {
        const store = useArticleStore()
        const mockArticle = { id: '1', content: { section1: 'optimized' } }
        
        api.post.mockResolvedValue({ data: mockArticle })
        
        await store.optimizeContent('1', 'grammar')
        
        expect(api.post).toHaveBeenCalledWith(
          '/api/articles/1/optimize',
          { optimization_type: 'grammar' }
        )
        expect(store.currentArticle).toEqual(mockArticle)
      })

      it('should use default optimization type', async () => {
        const store = useArticleStore()
        const mockArticle = { id: '1', content: {} }
        
        api.post.mockResolvedValue({ data: mockArticle })
        
        await store.optimizeContent('1')
        
        expect(api.post).toHaveBeenCalledWith(
          '/api/articles/1/optimize',
          { optimization_type: 'general' }
        )
      })
    })

    describe('exportArticle', () => {
      it('should export article successfully', async () => {
        const store = useArticleStore()
        const markdown = '# Test Article\n\nContent here'
        
        api.get.mockResolvedValue({ data: markdown })
        
        const result = await store.exportArticle('1')
        
        expect(api.get).toHaveBeenCalledWith('/api/articles/1/export')
        expect(result).toBe(markdown)
      })
    })

    describe('getArticleById', () => {
      it('should return article by id', () => {
        const store = useArticleStore()
        
        store.articles = [
          { id: '1', title: 'test1' },
          { id: '2', title: 'test2' }
        ]
        
        const result = store.getArticleById('2')
        
        expect(result).toEqual({ id: '2', title: 'test2' })
      })

      it('should return null if not found', () => {
        const store = useArticleStore()
        
        store.articles = [{ id: '1', title: 'test1' }]
        
        const result = store.getArticleById('999')
        
        expect(result).toBe(null)
      })
    })

    describe('setCurrentArticle', () => {
      it('should set current article', () => {
        const store = useArticleStore()
        const article = { id: '1', title: 'test' }
        
        store.setCurrentArticle(article)
        
        expect(store.currentArticle).toEqual(article)
      })
    })

    describe('clearError', () => {
      it('should clear error state', () => {
        const store = useArticleStore()
        
        store.error = 'Some error'
        store.clearError()
        
        expect(store.error).toBe(null)
      })
    })

    describe('createNewArticle', () => {
      /**
       * Tests for Requirements: 6.1, 6.3
       */
      it('should create new article successfully', async () => {
        const store = useArticleStore()
        const { createArticle } = await import('@/utils/api')
        
        const mockArticle = {
          id: 'article-1',
          inspiration_id: 'insp-1',
          title: 'Test Article',
          status: 'draft',
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        }
        
        createArticle.mockResolvedValue(mockArticle)
        
        const result = await store.createNewArticle('insp-1', 'Test Article')
        
        expect(createArticle).toHaveBeenCalledWith('insp-1', 'Test Article')
        expect(store.currentArticle).toEqual(mockArticle)
        expect(store.articles).toContainEqual(mockArticle)
        expect(result).toEqual(mockArticle)
        expect(store.generationProgress).toBe(0)
        expect(store.generationMessage).toBe('Creating article...')
      })

      it('should handle creation error', async () => {
        const store = useArticleStore()
        const { createArticle } = await import('@/utils/api')
        
        const error = new Error('Failed to create article')
        createArticle.mockRejectedValue(error)
        
        await expect(
          store.createNewArticle('insp-1', 'Test Article')
        ).rejects.toThrow('Failed to create article')
        
        expect(store.generationError).toBe('Failed to create article')
        expect(store.currentArticle).toBe(null)
      })

      it('should set isGenerating flag during creation', async () => {
        const store = useArticleStore()
        const { createArticle } = await import('@/utils/api')
        
        const mockArticle = {
          id: 'article-1',
          inspiration_id: 'insp-1',
          title: 'Test Article',
          status: 'draft'
        }
        
        createArticle.mockResolvedValue(mockArticle)
        
        expect(store.isGenerating).toBe(false)
        
        await store.createNewArticle('insp-1', 'Test Article')
        
        expect(store.isGenerating).toBe(true)
      })
    })

    describe('startGeneration', () => {
      /**
       * Tests for Requirements: 6.4, 6.5
       */
      it('should start generation workflow successfully', async () => {
        const store = useArticleStore()
        const { generateOutline, generateContent } = await import('@/utils/api')
        
        const mockArticle = {
          id: 'article-1',
          title: 'Test Article',
          outline: { sections: [{ title: 'Section 1' }] },
          content: { 'Section 1': 'Content here' }
        }
        
        generateOutline.mockResolvedValue(mockArticle)
        generateContent.mockResolvedValue(mockArticle)
        
        await store.startGeneration('article-1')
        
        expect(generateOutline).toHaveBeenCalledWith('article-1', null)
        expect(generateContent).toHaveBeenCalledWith('article-1', null, null)
        expect(store.currentArticle).toEqual(mockArticle)
        expect(store.generationProgress).toBe(100)
        expect(store.generationMessage).toBe('Generation complete!')
        expect(store.isGenerating).toBe(false)
      })

      it('should pass clientId to generation APIs', async () => {
        const store = useArticleStore()
        const { generateOutline, generateContent } = await import('@/utils/api')
        
        const mockArticle = { id: 'article-1', title: 'Test' }
        
        generateOutline.mockResolvedValue(mockArticle)
        generateContent.mockResolvedValue(mockArticle)
        
        await store.startGeneration('article-1', 'client-123')
        
        expect(generateOutline).toHaveBeenCalledWith('article-1', 'client-123')
        expect(generateContent).toHaveBeenCalledWith('article-1', null, 'client-123')
      })

      it('should handle generation error', async () => {
        const store = useArticleStore()
        const { generateOutline } = await import('@/utils/api')
        
        const error = new Error('Generation failed')
        generateOutline.mockRejectedValue(error)
        
        await expect(
          store.startGeneration('article-1')
        ).rejects.toThrow('Generation failed')
        
        expect(store.generationError).toBe('Generation failed')
        expect(store.isGenerating).toBe(false)
      })

      it('should update article in list after generation', async () => {
        const store = useArticleStore()
        const { generateOutline, generateContent } = await import('@/utils/api')
        
        store.articles = [
          { id: 'article-1', title: 'Old', status: 'draft' },
          { id: 'article-2', title: 'Other', status: 'draft' }
        ]
        
        const updatedArticle = {
          id: 'article-1',
          title: 'Updated',
          status: 'completed',
          content: { section: 'content' }
        }
        
        generateOutline.mockResolvedValue(updatedArticle)
        generateContent.mockResolvedValue(updatedArticle)
        
        await store.startGeneration('article-1')
        
        expect(store.articles[0]).toEqual(updatedArticle)
        expect(store.articles[1].id).toBe('article-2')
      })
    })

    describe('updateProgress', () => {
      /**
       * Tests for Requirements: 6.6
       */
      it('should update progress state', () => {
        const store = useArticleStore()
        
        store.updateProgress(50, 'Generating section 1')
        
        expect(store.generationProgress).toBe(50)
        expect(store.generationMessage).toBe('Generating section 1')
      })

      it('should handle progress boundaries', () => {
        const store = useArticleStore()
        
        store.updateProgress(0, 'Starting')
        expect(store.generationProgress).toBe(0)
        
        store.updateProgress(100, 'Complete')
        expect(store.generationProgress).toBe(100)
      })

      it('should update progress multiple times', () => {
        const store = useArticleStore()
        
        store.updateProgress(25, 'Step 1')
        expect(store.generationProgress).toBe(25)
        
        store.updateProgress(50, 'Step 2')
        expect(store.generationProgress).toBe(50)
        
        store.updateProgress(75, 'Step 3')
        expect(store.generationProgress).toBe(75)
      })
    })

    describe('resetGeneration', () => {
      /**
       * Tests for Requirements: 6.2
       */
      it('should reset all generation state', () => {
        const store = useArticleStore()
        
        // Set some generation state
        store.isGenerating = true
        store.generationProgress = 75
        store.generationMessage = 'Generating...'
        store.generationError = 'Some error'
        
        // Reset
        store.resetGeneration()
        
        expect(store.isGenerating).toBe(false)
        expect(store.generationProgress).toBe(0)
        expect(store.generationMessage).toBe('')
        expect(store.generationError).toBe(null)
      })

      it('should reset from any state', () => {
        const store = useArticleStore()
        
        // Test resetting from different states
        store.isGenerating = false
        store.generationProgress = 0
        store.generationMessage = ''
        store.generationError = null
        
        store.resetGeneration()
        
        expect(store.isGenerating).toBe(false)
        expect(store.generationProgress).toBe(0)
        expect(store.generationMessage).toBe('')
        expect(store.generationError).toBe(null)
      })
    })
  })
})
