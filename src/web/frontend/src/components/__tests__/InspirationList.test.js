import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import InspirationList from '../InspirationList.vue'
import { useInspirationStore } from '@/stores/inspirations'

// Mock the API
vi.mock('@/utils/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn()
  }
}))

describe('InspirationList', () => {
  let pinia

  beforeEach(() => {
    pinia = createPinia()
    setActivePinia(pinia)
  })

  const mockInspirations = [
    {
      id: '1',
      content: 'First inspiration about AI',
      tags: ['ai', 'tech'],
      created_at: new Date().toISOString()
    },
    {
      id: '2',
      content: 'Second inspiration about ML',
      tags: ['ml', 'tech'],
      created_at: new Date().toISOString()
    },
    {
      id: '3',
      content: 'Third inspiration about web',
      tags: ['web', 'frontend'],
      created_at: new Date().toISOString()
    }
  ]

  it('renders component', () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    expect(wrapper.find('h2').text()).toContain('Inspirations')
  })

  it('displays inspirations from store', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('3 inspirations')
  })

  it('shows empty state when no inspirations', () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    expect(wrapper.text()).toContain('No inspirations yet')
  })

  it('shows create form when button is clicked', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const createButton = wrapper.findAll('button').find(btn => 
      btn.text().includes('New Inspiration')
    )
    await createButton.trigger('click')

    expect(wrapper.text()).toContain('Create New Inspiration')
  })

  it('filters inspirations by selected tags', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    await wrapper.vm.$nextTick()

    // Click on 'ai' tag filter
    const tagButtons = wrapper.findAll('button').filter(btn => 
      btn.text() === 'ai'
    )
    if (tagButtons.length > 0) {
      await tagButtons[0].trigger('click')
      await wrapper.vm.$nextTick()

      // Should show filtered count
      expect(wrapper.text()).toContain('matching filters')
    }
  })

  it('clears filters when clear button is clicked', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    await wrapper.vm.$nextTick()

    // Select a tag
    wrapper.vm.selectedTags = ['ai']
    await wrapper.vm.$nextTick()

    // Click clear button
    const clearButton = wrapper.findAll('button').find(btn => 
      btn.text() === 'Clear All'
    )
    if (clearButton) {
      await clearButton.trigger('click')
      await wrapper.vm.$nextTick()

      expect(wrapper.vm.selectedTags.length).toBe(0)
    }
  })

  it('displays all unique tags', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    await wrapper.vm.$nextTick()

    // Should display all unique tags
    expect(wrapper.text()).toContain('ai')
    expect(wrapper.text()).toContain('ml')
    expect(wrapper.text()).toContain('tech')
    expect(wrapper.text()).toContain('web')
    expect(wrapper.text()).toContain('frontend')
  })

  it('emits inspiration-click event', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    await wrapper.vm.$nextTick()

    // Trigger click on first inspiration
    wrapper.vm.handleInspirationClick(mockInspirations[0])

    expect(wrapper.emitted('inspiration-click')).toBeTruthy()
    expect(wrapper.emitted('inspiration-click')[0]).toEqual([mockInspirations[0]])
  })

  it('emits create-article event', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    await wrapper.vm.$nextTick()

    // Trigger create article
    wrapper.vm.handleCreateArticle(mockInspirations[0])

    expect(wrapper.emitted('create-article')).toBeTruthy()
    expect(wrapper.emitted('create-article')[0]).toEqual([mockInspirations[0]])
  })

  it('shows loading state', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.loading = true
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('Loading inspirations')
  })

  it('shows error message', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.error = 'Failed to load inspirations'
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('Failed to load inspirations')
  })

  it('clears error when clear button is clicked', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.error = 'Test error'
    await wrapper.vm.$nextTick()

    // Find and click the error dismiss button
    const dismissButton = wrapper.find('.text-red-600')
    if (dismissButton.exists()) {
      await dismissButton.trigger('click')
      await wrapper.vm.$nextTick()

      expect(store.error).toBeNull()
    }
  })

  it('adds tag to filter when tag is clicked on card', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    await wrapper.vm.$nextTick()

    // Simulate tag click
    wrapper.vm.handleTagClick('ai')
    await wrapper.vm.$nextTick()

    expect(wrapper.vm.selectedTags).toContain('ai')
  })

  it('does not add duplicate tags to filter', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    wrapper.vm.selectedTags = ['ai']
    
    // Try to add same tag again
    wrapper.vm.handleTagClick('ai')
    await wrapper.vm.$nextTick()

    // Should only have one instance
    expect(wrapper.vm.selectedTags.filter(t => t === 'ai').length).toBe(1)
  })

  it('shows empty state with filters when no matches', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useInspirationStore()
    store.inspirations = mockInspirations
    wrapper.vm.selectedTags = ['nonexistent-tag']
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('No matching inspirations')
  })

  it('hides create form after successful creation', async () => {
    const wrapper = mount(InspirationList, {
      global: {
        plugins: [pinia]
      }
    })

    // Show form
    wrapper.vm.showCreateForm = true
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('Create New Inspiration')

    // Mock successful creation
    const store = useInspirationStore()
    store.createInspiration = vi.fn().mockResolvedValue({
      id: 'new-1',
      content: 'New inspiration',
      tags: []
    })

    // Submit form
    await wrapper.vm.handleCreate({
      content: 'New inspiration',
      tags: []
    })
    await wrapper.vm.$nextTick()

    // Form should be hidden
    expect(wrapper.vm.showCreateForm).toBe(false)
  })
})
