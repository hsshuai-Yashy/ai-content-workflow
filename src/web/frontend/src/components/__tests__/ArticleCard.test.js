import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import ArticleCard from '../ArticleCard.vue'

describe('ArticleCard', () => {
  const mockArticle = {
    id: 'article-1',
    title: 'Test Article About AI',
    status: 'draft',
    content: {
      'Introduction': 'This is the introduction section with some content.',
      'Main Content': 'This is the main content section.'
    },
    outline: {
      sections: [
        { title: 'Introduction', subsections: [] },
        { title: 'Main Content', subsections: [] }
      ]
    },
    created_at: new Date().toISOString(),
    inspiration_id: 'insp-1'
  }

  it('renders article title', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: mockArticle
      }
    })

    expect(wrapper.text()).toContain(mockArticle.title)
  })

  it('displays correct status badge for draft', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'draft' }
      }
    })

    expect(wrapper.text()).toContain('Draft')
  })

  it('displays correct status badge for review', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'review' }
      }
    })

    expect(wrapper.text()).toContain('In Review')
  })

  it('displays correct status badge for published', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'published' }
      }
    })

    expect(wrapper.text()).toContain('Published')
  })

  it('shows outline ready indicator when article has outline', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: mockArticle
      }
    })

    expect(wrapper.text()).toContain('Outline ready')
  })

  it('shows no outline indicator when article has no outline', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, outline: null }
      }
    })

    expect(wrapper.text()).toContain('No outline')
  })

  it('shows content section count when article has content', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: mockArticle
      }
    })

    expect(wrapper.text()).toContain('2 sections')
  })

  it('shows no content indicator when article has no content', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, content: {} }
      }
    })

    expect(wrapper.text()).toContain('No content')
  })

  it('displays content preview from first section', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: mockArticle
      }
    })

    expect(wrapper.text()).toContain('This is the introduction section')
  })

  it('emits click event when card is clicked', async () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: mockArticle,
        clickable: true
      }
    })

    await wrapper.trigger('click')
    
    expect(wrapper.emitted('click')).toBeTruthy()
    expect(wrapper.emitted('click')[0]).toEqual([mockArticle])
  })

  it('does not emit click when clickable is false', async () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: mockArticle,
        clickable: false
      }
    })

    await wrapper.trigger('click')
    
    expect(wrapper.emitted('click')).toBeFalsy()
  })

  it('shows status update buttons when showActions is true', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'draft' },
        showActions: true
      }
    })

    // Draft article should show Review and Publish buttons
    expect(wrapper.text()).toContain('Review')
    expect(wrapper.text()).toContain('Publish')
  })

  it('hides status update buttons when showActions is false', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: mockArticle,
        showActions: false
      }
    })

    // Should not show status buttons
    const buttons = wrapper.findAll('button')
    expect(buttons.length).toBe(0)
  })

  it('emits status-update event when status button is clicked', async () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'draft' },
        showActions: true
      }
    })

    // Find and click the Review button
    const buttons = wrapper.findAll('button')
    const reviewButton = buttons.find(btn => btn.text().includes('Review'))
    
    await reviewButton.trigger('click')
    
    expect(wrapper.emitted('status-update')).toBeTruthy()
    expect(wrapper.emitted('status-update')[0][0]).toEqual({
      article: mockArticle,
      newStatus: 'review'
    })
  })

  it('shows only appropriate status buttons based on current status', () => {
    // Draft article should not show Draft button
    const draftWrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'draft' },
        showActions: true
      }
    })
    
    const draftButtons = draftWrapper.findAll('button').map(b => b.text())
    expect(draftButtons.some(text => text.includes('Draft'))).toBe(false)
    expect(draftButtons.some(text => text.includes('Review'))).toBe(true)
    expect(draftButtons.some(text => text.includes('Publish'))).toBe(true)

    // Review article should not show Review button
    const reviewWrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'review' },
        showActions: true
      }
    })
    
    const reviewButtons = reviewWrapper.findAll('button').map(b => b.text())
    expect(reviewButtons.some(text => text.includes('Draft'))).toBe(true)
    expect(reviewButtons.some(text => text.includes('Review'))).toBe(false)
    expect(reviewButtons.some(text => text.includes('Publish'))).toBe(true)

    // Published article should not show Publish button
    const publishedWrapper = mount(ArticleCard, {
      props: {
        article: { ...mockArticle, status: 'published' },
        showActions: true
      }
    })
    
    const publishedButtons = publishedWrapper.findAll('button').map(b => b.text())
    expect(publishedButtons.some(text => text.includes('Draft'))).toBe(true)
    expect(publishedButtons.some(text => text.includes('Review'))).toBe(true)
    expect(publishedButtons.some(text => text.includes('Publish'))).toBe(false)
  })

  it('formats date correctly', () => {
    const today = new Date()
    const wrapper = mount(ArticleCard, {
      props: {
        article: {
          ...mockArticle,
          created_at: today.toISOString()
        }
      }
    })

    expect(wrapper.text()).toContain('Today')
  })

  it('handles invalid date gracefully', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: {
          ...mockArticle,
          created_at: 'invalid-date'
        }
      }
    })

    expect(wrapper.text()).toContain('Invalid date')
  })

  it('truncates long content preview', () => {
    const longContent = 'A'.repeat(200)
    const wrapper = mount(ArticleCard, {
      props: {
        article: {
          ...mockArticle,
          content: {
            'Section': longContent
          }
        }
      }
    })

    const text = wrapper.text()
    // Should be truncated with ellipsis
    expect(text).toContain('...')
    // Should not contain the full content
    expect(text).not.toContain(longContent)
  })

  it('handles article with no content preview gracefully', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: {
          ...mockArticle,
          content: {}
        }
      }
    })

    expect(wrapper.text()).toContain('No content yet')
  })

  it('shows singular "section" for one section', () => {
    const wrapper = mount(ArticleCard, {
      props: {
        article: {
          ...mockArticle,
          content: {
            'Only Section': 'Content'
          }
        }
      }
    })

    expect(wrapper.text()).toContain('1 section')
  })
})
