import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import CreateInspirationForm from '../CreateInspirationForm.vue'

describe('CreateInspirationForm', () => {
  it('renders form fields', () => {
    const wrapper = mount(CreateInspirationForm)

    expect(wrapper.find('textarea#content').exists()).toBe(true)
    expect(wrapper.find('input#tags-input').exists()).toBe(true)
    expect(wrapper.find('button[type="submit"]').exists()).toBe(true)
  })

  it('validates required content field', async () => {
    const wrapper = mount(CreateInspirationForm)
    const form = wrapper.find('form')

    await form.trigger('submit.prevent')

    // Should not emit submit with empty content
    expect(wrapper.emitted('submit')).toBeFalsy()
  })

  it('emits submit event with valid data', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const content = 'Test inspiration content'
    await wrapper.find('textarea#content').setValue(content)
    
    const form = wrapper.find('form')
    await form.trigger('submit.prevent')

    expect(wrapper.emitted('submit')).toBeTruthy()
    expect(wrapper.emitted('submit')[0][0]).toEqual({
      content: content,
      tags: []
    })
  })

  it('adds tags correctly', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const tagInput = wrapper.find('input#tags-input')
    await tagInput.setValue('test-tag')
    
    const addButton = wrapper.findAll('button').find(btn => 
      btn.text() === 'Add Tag'
    )
    await addButton.trigger('click')

    expect(wrapper.text()).toContain('test-tag')
  })

  it('adds tag on Enter key', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const tagInput = wrapper.find('input#tags-input')
    await tagInput.setValue('enter-tag')
    await tagInput.trigger('keydown.enter')

    expect(wrapper.text()).toContain('enter-tag')
  })

  it('adds tag on comma key', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const tagInput = wrapper.find('input#tags-input')
    await tagInput.setValue('comma-tag')
    await tagInput.trigger('keydown.comma')

    expect(wrapper.text()).toContain('comma-tag')
  })

  it('removes tags correctly', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    // Add a tag
    const tagInput = wrapper.find('input#tags-input')
    await tagInput.setValue('removable-tag')
    await tagInput.trigger('keydown.enter')

    expect(wrapper.text()).toContain('removable-tag')

    // Remove the tag
    const removeButton = wrapper.find('button[aria-label="Remove tag"]')
    await removeButton.trigger('click')

    expect(wrapper.text()).not.toContain('removable-tag')
  })

  it('prevents duplicate tags', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const tagInput = wrapper.find('input#tags-input')
    
    // Add tag first time
    await tagInput.setValue('duplicate')
    await tagInput.trigger('keydown.enter')
    
    // Try to add same tag again
    await tagInput.setValue('duplicate')
    await tagInput.trigger('keydown.enter')

    // Should only appear once
    const tags = wrapper.findAll('span').filter(el => 
      el.text().includes('duplicate')
    )
    expect(tags.length).toBe(1)
  })

  it('normalizes tags to lowercase', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const tagInput = wrapper.find('input#tags-input')
    await tagInput.setValue('UPPERCASE')
    await tagInput.trigger('keydown.enter')

    expect(wrapper.text()).toContain('uppercase')
    expect(wrapper.text()).not.toContain('UPPERCASE')
  })

  it('shows character count', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const content = 'Test content'
    await wrapper.find('textarea#content').setValue(content)

    expect(wrapper.text()).toContain(`${content.length} / 5000`)
  })

  it('disables submit button when loading', () => {
    const wrapper = mount(CreateInspirationForm, {
      props: {
        loading: true
      }
    })

    const submitButton = wrapper.find('button[type="submit"]')
    expect(submitButton.attributes('disabled')).toBeDefined()
  })

  it('shows cancel button when showCancel is true', () => {
    const wrapper = mount(CreateInspirationForm, {
      props: {
        showCancel: true
      }
    })

    const cancelButton = wrapper.findAll('button').find(btn => 
      btn.text() === 'Cancel'
    )
    expect(cancelButton).toBeTruthy()
  })

  it('emits cancel event when cancel button is clicked', async () => {
    const wrapper = mount(CreateInspirationForm, {
      props: {
        showCancel: true
      }
    })

    const cancelButton = wrapper.findAll('button').find(btn => 
      btn.text() === 'Cancel'
    )
    await cancelButton.trigger('click')

    expect(wrapper.emitted('cancel')).toBeTruthy()
  })

  it('resets form when reset method is called', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    // Fill form
    await wrapper.find('textarea#content').setValue('Test content')
    const tagInput = wrapper.find('input#tags-input')
    await tagInput.setValue('test-tag')
    await tagInput.trigger('keydown.enter')

    // Reset
    wrapper.vm.reset()
    await wrapper.vm.$nextTick()

    // Check form is cleared
    expect(wrapper.find('textarea#content').element.value).toBe('')
    expect(wrapper.text()).not.toContain('test-tag')
  })

  it('validates content length', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    // Create content longer than 5000 characters
    const longContent = 'a'.repeat(5001)
    await wrapper.find('textarea#content').setValue(longContent)
    
    const form = wrapper.find('form')
    await form.trigger('submit.prevent')

    // Should show error
    expect(wrapper.text()).toContain('5000 characters or less')
  })

  it('trims whitespace from content', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const content = '  Test content with spaces  '
    await wrapper.find('textarea#content').setValue(content)
    
    const form = wrapper.find('form')
    await form.trigger('submit.prevent')

    expect(wrapper.emitted('submit')).toBeTruthy()
    expect(wrapper.emitted('submit')[0][0].content).toBe('Test content with spaces')
  })

  it('ignores empty tags', async () => {
    const wrapper = mount(CreateInspirationForm)
    
    const tagInput = wrapper.find('input#tags-input')
    await tagInput.setValue('   ')
    await tagInput.trigger('keydown.enter')

    // Should not add empty tag
    const tags = wrapper.findAll('span').filter(el => 
      el.classes().includes('bg-primary-100')
    )
    expect(tags.length).toBe(0)
  })
})
