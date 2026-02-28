import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import ArticleList from '../ArticleList.vue'
import ArticleCard from '../ArticleCard.vue'
import { useArticleStore } from '@/stores/articles'

// Mock the API
vi.mock('@/utils/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn()
  }
}))

describe('ArticleList', () => {
  let pinia

  const mockArticles = [
    {
      id: 'article-1',
      title: 'Draft Article',
      status: 'draft',
      content: { 'Section 1': 'Content 1' },
      outline: { sections: [{ title: 'Section 1', subsections: [] }] },
      created_at: new Date().toISOString(),
      inspiration_id: 'insp-1'
    },
    {
      id: 'article-2',
      title: 'Review Article',
      status: 'review',
      content: { 'Section 1': 'Content 1' },
      outline: { sections: [{ title: 'Section 1', subsections: [] }] },
      created_at: new Date().toISOString(),
      inspiration_id: 'insp-2'
    },
    {
      id: 'article-3',
      title: 'Published Article',
      status: 'published',
      content: { 'Section 1': 'Content 1' },
      outline: { sections: [{ title: 'Section 1', subsections: [] }] },
      created_at: new Date().toISOString(),
      inspiration_id: 'insp-3'
    }
  ]

  beforeEach(() => {
    pinia = createPinia()
    setActivePinia(pinia)
  })

  it('renders article list header', () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    expect(wrapper.text()).toContain('Articles')
  })

  it('displays loading state', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.loading = true

    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('Loading articles')
  })

  it('displays empty state when no articles', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = []
    store.loading = false

    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('No articles yet')
  })

  it('displays article cards when articles exist', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    const cards = wrapper.findAllComponents(ArticleCard)
    expect(cards.length).toBe(mockArticles.length)
  })

  it('displays status filter buttons', () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    expect(wrapper.text()).toContain('All Articles')
    expect(wrapper.text()).toContain('Draft')
    expect(wrapper.text()).toContain('In Review')
    expect(wrapper.text()).toContain('Published')
  })

  it('filters articles by draft status', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    // Click draft filter button
    const buttons = wrapper.findAll('button')
    const draftButton = buttons.find(btn => 
      btn.text().includes('Draft') && !btn.text().includes('All')
    )
    
    await draftButton.trigger('click')
    await wrapper.vm.$nextTick()

    const cards = wrapper.findAllComponents(ArticleCard)
    expect(cards.length).toBe(1)
    expect(cards[0].props('article').status).toBe('draft')
  })

  it('filters articles by review status', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    // Click review filter button
    const buttons = wrapper.findAll('button')
    const reviewButton = buttons.find(btn => 
      btn.text().includes('In Review')
    )
    
    await reviewButton.trigger('click')
    await wrapper.vm.$nextTick()

    const cards = wrapper.findAllComponents(ArticleCard)
    expect(cards.length).toBe(1)
    expect(cards[0].props('article').status).toBe('review')
  })

  it('filters articles by published status', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    // Click published filter button
    const buttons = wrapper.findAll('button')
    const publishedButton = buttons.find(btn => 
      btn.text().includes('Published') && !btn.text().includes('All')
    )
    
    await publishedButton.trigger('click')
    await wrapper.vm.$nextTick()

    const cards = wrapper.findAllComponents(ArticleCard)
    expect(cards.length).toBe(1)
    expect(cards[0].props('article').status).toBe('published')
  })

  it('clears filter when clear button is clicked', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    // Apply draft filter
    const buttons = wrapper.findAll('button')
    const draftButton = buttons.find(btn => 
      btn.text().includes('Draft') && !btn.text().includes('All')
    )
    await draftButton.trigger('click')
    await wrapper.vm.$nextTick()

    // Should show only 1 card
    let cards = wrapper.findAllComponents(ArticleCard)
    expect(cards.length).toBe(1)

    // Click clear filter button
    const clearButton = wrapper.find('button:contains("Clear Filter")')
    if (clearButton.exists()) {
      await clearButton.trigger('click')
      await wrapper.vm.$nextTick()

      // Should show all cards again
      cards = wrapper.findAllComponents(ArticleCard)
      expect(cards.length).toBe(mockArticles.length)
    }
  })

  it('displays status statistics', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    // Should show counts for each status
    expect(wrapper.text()).toContain('1 Draft')
    expect(wrapper.text()).toContain('1 Review')
    expect(wrapper.text()).toContain('1 Published')
  })

  it('displays article count in header', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('3 articles')
  })

  it('emits article-click event when card is clicked', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false

    await wrapper.vm.$nextTick()

    const cards = wrapper.findAllComponents(ArticleCard)
    await cards[0].vm.$emit('click', mockArticles[0])

    expect(wrapper.emitted('article-click')).toBeTruthy()
    expect(wrapper.emitted('article-click')[0]).toEqual([mockArticles[0]])
  })

  it('handles status update from card', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.articles = mockArticles
    store.loading = false
    
    // Mock the updateStatus method
    store.updateStatus = vi.fn().mockResolvedValue({
      ...mockArticles[0],
      status: 'review'
    })

    await wrapper.vm.$nextTick()

    const cards = wrapper.findAllComponents(ArticleCard)
    await cards[0].vm.$emit('status-update', {
      article: mockArticles[0],
      newStatus: 'review'
    })

    await wrapper.vm.$nextTick()

    expect(store.updateStatus).toHaveBeenCalledWith(mockArticles[0].id, 'review')
  })

  it('displays error message when error occurs', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.error = 'Failed to load articles'
    store.loading = false

    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('Failed to load articles')
  })

  it('clears error when close button is clicked', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    store.error = 'Test error'
    store.clearError = vi.fn()

    await wrapper.vm.$nextTick()

    // Find and click the error close button
    const errorAlert = wrapper.find('.bg-red-50')
    const closeButton = errorAlert.find('button')
    
    await closeButton.trigger('click')

    expect(store.clearError).toHaveBeenCalled()
  })

  it('shows empty state with filter message when filtered results are empty', async () => {
    const wrapper = mount(ArticleList, {
      global: {
        plugins: [pinia]
      }
    })

    const store = useArticleStore()
    // Only draft articles
    store.articles = [mockArticles[0]]
    store.loading = false

    await wrapper.vm.$nextTick()

    // Filter by published
    const buttons = wrapper.findAll('button')
    const publishedButton = buttons.find(btn => 
      btn.text().includes('Published') && !btn.text().includes('All')
    )
    
    await publishedButton.trigger('click')
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('No Published articles')
  })
})
