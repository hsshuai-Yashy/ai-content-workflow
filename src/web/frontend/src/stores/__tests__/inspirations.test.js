import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useInspirationStore } from '../inspirations'
import api from '@/utils/api'

// Mock the API module
vi.mock('@/utils/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn()
  }
}))

describe('Inspiration Store', () => {
  beforeEach(() => {
    // Create a fresh pinia instance for each test
    setActivePinia(createPinia())
    // Clear all mocks
    vi.clearAllMocks()
  })

  describe('State Management', () => {
    it('should initialize with empty state', () => {
      const store = useInspirationStore()
      
      expect(store.inspirations).toEqual([])
      expect(store.loading).toBe(false)
      expect(store.error).toBe(null)
    })

    it('should reset to initial state', () => {
      const store = useInspirationStore()
      
      // Modify state
      store.inspirations = [{ id: '1', content: 'test', tags: [] }]
      store.loading = true
      store.error = 'error'
      
      // Reset
      store.reset()
      
      expect(store.inspirations).toEqual([])
      expect(store.loading).toBe(false)
      expect(store.error).toBe(null)
    })
  })

  describe('Computed Properties', () => {
    it('should group inspirations by tag', () => {
      const store = useInspirationStore()
      
      store.inspirations = [
        { id: '1', content: 'test1', tags: ['tech', 'ai'] },
        { id: '2', content: 'test2', tags: ['tech'] },
        { id: '3', content: 'test3', tags: ['ai', 'ml'] }
      ]
      
      const grouped = store.inspirationsByTag
      
      expect(grouped.tech).toHaveLength(2)
      expect(grouped.ai).toHaveLength(2)
      expect(grouped.ml).toHaveLength(1)
    })

    it('should return all unique tags sorted', () => {
      const store = useInspirationStore()
      
      store.inspirations = [
        { id: '1', content: 'test1', tags: ['tech', 'ai'] },
        { id: '2', content: 'test2', tags: ['tech', 'ml'] },
        { id: '3', content: 'test3', tags: ['ai'] }
      ]
      
      const tags = store.allTags
      
      expect(tags).toEqual(['ai', 'ml', 'tech'])
    })

    it('should filter inspirations by tags', () => {
      const store = useInspirationStore()
      
      store.inspirations = [
        { id: '1', content: 'test1', tags: ['tech', 'ai'] },
        { id: '2', content: 'test2', tags: ['tech'] },
        { id: '3', content: 'test3', tags: ['ml'] }
      ]
      
      const filtered = store.getInspirationsByTags(['tech'])
      
      expect(filtered).toHaveLength(2)
      expect(filtered.map(i => i.id)).toEqual(['1', '2'])
    })

    it('should return all inspirations when no tags specified', () => {
      const store = useInspirationStore()
      
      store.inspirations = [
        { id: '1', content: 'test1', tags: ['tech'] },
        { id: '2', content: 'test2', tags: ['ai'] }
      ]
      
      const filtered = store.getInspirationsByTags([])
      
      expect(filtered).toHaveLength(2)
    })
  })

  describe('Actions', () => {
    describe('fetchInspirations', () => {
      it('should fetch inspirations successfully', async () => {
        const store = useInspirationStore()
        const mockData = [
          { id: '1', content: 'test1', tags: ['tech'] },
          { id: '2', content: 'test2', tags: ['ai'] }
        ]
        
        api.get.mockResolvedValue({ data: mockData })
        
        await store.fetchInspirations()
        
        expect(api.get).toHaveBeenCalledWith('/api/inspirations', { params: {} })
        expect(store.inspirations).toEqual(mockData)
        expect(store.loading).toBe(false)
        expect(store.error).toBe(null)
      })

      it('should fetch inspirations with tag filter', async () => {
        const store = useInspirationStore()
        const mockData = [{ id: '1', content: 'test1', tags: ['tech'] }]
        
        api.get.mockResolvedValue({ data: mockData })
        
        await store.fetchInspirations(['tech', 'ai'])
        
        expect(api.get).toHaveBeenCalledWith('/api/inspirations', { 
          params: { tags: 'tech,ai' } 
        })
        expect(store.inspirations).toEqual(mockData)
      })

      it('should handle fetch error', async () => {
        const store = useInspirationStore()
        const error = new Error('Network error')
        
        api.get.mockRejectedValue(error)
        
        await expect(store.fetchInspirations()).rejects.toThrow('Network error')
        expect(store.error).toBe('Network error')
        expect(store.loading).toBe(false)
      })
    })

    describe('createInspiration', () => {
      it('should create inspiration successfully', async () => {
        const store = useInspirationStore()
        const newInspiration = { 
          id: '1', 
          content: 'test content', 
          tags: ['tech'] 
        }
        
        api.post.mockResolvedValue({ data: newInspiration })
        
        const result = await store.createInspiration('test content', ['tech'])
        
        expect(api.post).toHaveBeenCalledWith('/api/inspirations', {
          content: 'test content',
          tags: ['tech']
        })
        expect(result).toEqual(newInspiration)
        expect(store.inspirations[0]).toEqual(newInspiration)
        expect(store.loading).toBe(false)
        expect(store.error).toBe(null)
      })

      it('should validate empty content', async () => {
        const store = useInspirationStore()
        
        await expect(store.createInspiration('')).rejects.toThrow(
          'Inspiration content cannot be empty'
        )
      })

      it('should handle create error', async () => {
        const store = useInspirationStore()
        const error = new Error('Create failed')
        
        api.post.mockRejectedValue(error)
        
        await expect(store.createInspiration('test')).rejects.toThrow('Create failed')
        expect(store.error).toBe('Create failed')
        expect(store.loading).toBe(false)
      })
    })

    describe('getInspirationById', () => {
      it('should return inspiration by id', () => {
        const store = useInspirationStore()
        
        store.inspirations = [
          { id: '1', content: 'test1', tags: [] },
          { id: '2', content: 'test2', tags: [] }
        ]
        
        const result = store.getInspirationById('2')
        
        expect(result).toEqual({ id: '2', content: 'test2', tags: [] })
      })

      it('should return null if not found', () => {
        const store = useInspirationStore()
        
        store.inspirations = [{ id: '1', content: 'test1', tags: [] }]
        
        const result = store.getInspirationById('999')
        
        expect(result).toBe(null)
      })
    })

    describe('clearError', () => {
      it('should clear error state', () => {
        const store = useInspirationStore()
        
        store.error = 'Some error'
        store.clearError()
        
        expect(store.error).toBe(null)
      })
    })
  })
})
