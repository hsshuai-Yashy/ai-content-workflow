import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import InspirationCard from '../InspirationCard.vue'

describe('InspirationCard', () => {
  const mockInspiration = {
    id: 'test-1',
    content: 'This is a test inspiration about AI and machine learning',
    tags: ['ai', 'ml', 'tech'],
    created_at: new Date().toISOString()
  }

  it('renders inspiration content', () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: mockInspiration
      }
    })

    expect(wrapper.text()).toContain(mockInspiration.content)
  })

  it('renders all tags', () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: mockInspiration
      }
    })

    mockInspiration.tags.forEach(tag => {
      expect(wrapper.text()).toContain(tag)
    })
  })

  it('emits click event when card is clicked', async () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: mockInspiration,
        clickable: true
      }
    })

    await wrapper.trigger('click')
    
    expect(wrapper.emitted('click')).toBeTruthy()
    expect(wrapper.emitted('click')[0]).toEqual([mockInspiration])
  })

  it('emits tag-click event when tag is clicked', async () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: mockInspiration
      }
    })

    const tagButton = wrapper.findAll('span').find(el => 
      el.text() === mockInspiration.tags[0]
    )
    
    await tagButton.trigger('click')
    
    expect(wrapper.emitted('tag-click')).toBeTruthy()
    expect(wrapper.emitted('tag-click')[0]).toEqual([mockInspiration.tags[0]])
  })

  it('does not emit click when clickable is false', async () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: mockInspiration,
        clickable: false
      }
    })

    await wrapper.trigger('click')
    
    expect(wrapper.emitted('click')).toBeFalsy()
  })

  it('shows create article button when showActions is true', () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: mockInspiration,
        showActions: true
      }
    })

    expect(wrapper.text()).toContain('Create Article')
  })

  it('hides create article button when showActions is false', () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: mockInspiration,
        showActions: false
      }
    })

    expect(wrapper.text()).not.toContain('Create Article')
  })

  it('formats date correctly', () => {
    const today = new Date()
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: {
          ...mockInspiration,
          created_at: today.toISOString()
        }
      }
    })

    expect(wrapper.text()).toContain('Today')
  })

  it('handles invalid date gracefully', () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: {
          ...mockInspiration,
          created_at: 'invalid-date'
        }
      }
    })

    expect(wrapper.text()).toContain('Invalid date')
  })

  it('handles missing tags gracefully', () => {
    const wrapper = mount(InspirationCard, {
      props: {
        inspiration: {
          ...mockInspiration,
          tags: []
        }
      }
    })

    // Should render without errors
    expect(wrapper.exists()).toBe(true)
  })
})
