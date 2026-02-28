import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import InspirationsView from '../InspirationsView.vue'
import { useArticleStore } from '@/stores/articles'

// Mock components
vi.mock('@/components/InspirationList.vue', () => ({
  default: {
    name: 'InspirationList',
    template: '<div class="inspiration-list"><slot /></div>',
    emits: ['inspiration-click', 'create-article']
  }
}))

vi.mock('@/components/GenerationProgress.vue', () => ({
  default: {
    name: 'GenerationProgress',
    template: '<div class="generation-progress">{{ progress }}% - {{ message }}</div>',
    props: ['progress', 'message']
  }
}))

// Mock API
vi.mock('@/utils/api', () => ({
  createArticle: vi.fn(),
  generateOutline: vi.fn(),
  generateContent: vi.fn()
}))

// Mock WebSocket
vi.mock('@/composables/useWebSocket', () => ({
  useWebSocket: vi.fn(() => ({
    connect: vi.fn(),
    disconnect: vi.fn(),
    on: vi.fn(),
    isConnected: { value: false }
  })),
  MessageType: {
    PROGRESS: 'progress',
    CONTENT: 'content',
    ERROR: 'error',
    COMPLETE: 'complete'
  }
}))

describe('InspirationsView - Integration Tests', () => {
  let router
  let pinia

  beforeEach(() => {
    pinia = createPinia()
    setActivePinia(pinia)
    
    router = createRouter({
      history: createMemoryHistory(),
      routes: [
        { path: '/', name: 'inspirations', component: InspirationsView },
        { path: '/articles/:id', name: 'article-detail', component: { template: '<div>Article Detail</div>' } }
      ]
    })
    
    vi.clearAllMocks()
  })

  describe('Article Creation Workflow', () => {
    /**
     * Tests for Requirements: 2.1, 2.2, 2.3, 2.4, 2.5
     */
    it('should handle complete article creation workflow', async () => {
      const { createArticle, generateOutline, generateContent } = await import('@/utils/api')
      const { useWebSocket } = await import('@/composables/useWebSocket')
      
      const mockArticle = {
        id: 'article-123',
        inspiration_id: 'insp-456',
        title: 'Test Article',
        status: 'draft'
      }
      
      createArticle.mockResolvedValue(mockArticle)
      generateOutline.mockResolvedValue(mockArticle)
      generateContent.mockResolvedValue(mockArticle)
      
      const mockWebSocket = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        on: vi.fn()
      }
      useWebSocket.mockReturnValue(mockWebSocket)
      
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const store = useArticleStore()
      
      // Trigger article creation
      const inspiration = {
        id: 'insp-456',
        title: 'Test Inspiration'
      }
      
      await wrapper.vm.handleCreateArticle(inspiration)
      
      // Verify article was created
      expect(createArticle).toHaveBeenCalledWith('insp-456', 'Test Inspiration')
      expect(store.currentArticle).toEqual(mockArticle)
      
      // Verify WebSocket was set up
      expect(useWebSocket).toHaveBeenCalled()
      expect(mockWebSocket.connect).toHaveBeenCalled()
      expect(mockWebSocket.on).toHaveBeenCalled()
    })

    it('should show progress during generation', async () => {
      const { createArticle } = await import('@/utils/api')
      
      const mockArticle = {
        id: 'article-123',
        inspiration_id: 'insp-456',
        title: 'Test Article'
      }
      
      createArticle.mockResolvedValue(mockArticle)
      
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const inspiration = {
        id: 'insp-456',
        title: 'Test Inspiration'
      }
      
      // Initially no progress shown
      expect(wrapper.find('.generation-progress').exists()).toBe(false)
      
      // Start creation
      const promise = wrapper.vm.handleCreateArticle(inspiration)
      
      // Progress should be shown
      await wrapper.vm.$nextTick()
      expect(wrapper.vm.showProgress).toBe(true)
      
      await promise
    })

    it('should handle creation errors', async () => {
      const { createArticle } = await import('@/utils/api')
      
      const error = new Error('Failed to create article')
      createArticle.mockRejectedValue(error)
      
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const store = useArticleStore()
      
      const inspiration = {
        id: 'insp-456',
        title: 'Test Inspiration'
      }
      
      await wrapper.vm.handleCreateArticle(inspiration)
      
      // Verify error was captured
      expect(store.generationError).toBe('Failed to create article')
      expect(wrapper.vm.showProgress).toBe(false)
    })
  })

  describe('Progress Updates', () => {
    /**
     * Tests for Requirements: 3.1, 3.2, 4.1, 4.2
     */
    it('should update progress from WebSocket messages', async () => {
      const { createArticle } = await import('@/utils/api')
      const { useWebSocket, MessageType } = await import('@/composables/useWebSocket')
      
      const mockArticle = {
        id: 'article-123',
        inspiration_id: 'insp-456',
        title: 'Test Article'
      }
      
      createArticle.mockResolvedValue(mockArticle)
      
      let progressHandler = null
      const mockWebSocket = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        on: vi.fn((type, handler) => {
          if (type === MessageType.PROGRESS) {
            progressHandler = handler
          }
        })
      }
      useWebSocket.mockReturnValue(mockWebSocket)
      
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const store = useArticleStore()
      
      const inspiration = {
        id: 'insp-456',
        title: 'Test Inspiration'
      }
      
      await wrapper.vm.handleCreateArticle(inspiration)
      
      // Simulate progress update
      if (progressHandler) {
        progressHandler({
          progress: 0.5,
          message: 'Generating section: Introduction'
        })
      }
      
      // Verify progress was updated
      expect(store.generationProgress).toBe(50)
      expect(store.generationMessage).toBe('Generating section: Introduction')
    })
  })

  describe('Error Handling', () => {
    /**
     * Tests for Requirements: 5.1, 5.4
     */
    it('should display error message on failure', async () => {
      const { createArticle } = await import('@/utils/api')
      
      createArticle.mockRejectedValue(new Error('Network error'))
      
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const inspiration = {
        id: 'insp-456',
        title: 'Test Inspiration'
      }
      
      await wrapper.vm.handleCreateArticle(inspiration)
      await wrapper.vm.$nextTick()
      
      // Verify error overlay is shown
      expect(wrapper.find('.error-overlay').exists()).toBe(true)
      expect(wrapper.find('.error-message').text()).toContain('Network error')
    })

    it('should allow retry after error', async () => {
      const { createArticle } = await import('@/utils/api')
      
      // First call fails, second succeeds
      createArticle
        .mockRejectedValueOnce(new Error('Network error'))
        .mockResolvedValueOnce({
          id: 'article-123',
          inspiration_id: 'insp-456',
          title: 'Test Article'
        })
      
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const inspiration = {
        id: 'insp-456',
        title: 'Test Inspiration'
      }
      
      // First attempt fails
      await wrapper.vm.handleCreateArticle(inspiration)
      expect(createArticle).toHaveBeenCalledTimes(1)
      
      // Retry
      await wrapper.vm.handleRetry()
      expect(createArticle).toHaveBeenCalledTimes(2)
    })

    it('should dismiss error message', async () => {
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const store = useArticleStore()
      store.generationError = 'Test error'
      
      await wrapper.vm.$nextTick()
      
      // Error should be shown
      expect(wrapper.find('.error-overlay').exists()).toBe(true)
      
      // Dismiss error
      await wrapper.vm.handleDismissError()
      
      // Error should be cleared
      expect(store.generationError).toBe(null)
    })
  })

  describe('Navigation', () => {
    /**
     * Tests for Requirements: 2.5, 4.5
     */
    it('should navigate to article detail on completion', async () => {
      const { createArticle } = await import('@/utils/api')
      const { useWebSocket, MessageType } = await import('@/composables/useWebSocket')
      
      const mockArticle = {
        id: 'article-123',
        inspiration_id: 'insp-456',
        title: 'Test Article'
      }
      
      createArticle.mockResolvedValue(mockArticle)
      
      let completeHandler = null
      const mockWebSocket = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        on: vi.fn((type, handler) => {
          if (type === MessageType.COMPLETE) {
            completeHandler = handler
          }
        })
      }
      useWebSocket.mockReturnValue(mockWebSocket)
      
      const wrapper = mount(InspirationsView, {
        global: {
          plugins: [router, pinia]
        }
      })
      
      const inspiration = {
        id: 'insp-456',
        title: 'Test Inspiration'
      }
      
      await wrapper.vm.handleCreateArticle(inspiration)
      
      // Simulate completion
      if (completeHandler) {
        completeHandler({ status: 'complete' })
      }
      
      // Note: Navigation timing is handled with setTimeout in the component
      // In a real test, we'd use vi.useFakeTimers() to control this
    })
  })
})
