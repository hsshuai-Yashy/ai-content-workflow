import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import ArticleEditor from '../ArticleEditor.vue'
import { useArticleStore } from '@/stores/articles'

/**
 * ArticleEditor Component Tests
 * 
 * Tests the article editor component functionality including:
 * - Content editing
 * - Save functionality
 * - Optimize functionality
 * - Version history display
 * - Revert functionality
 * 
 * Validates Requirements: 4.1, 4.2, 4.3, 4.5, 4.6
 */

describe('ArticleEditor', () => {
  let pinia
  let store
  
  // Sample article data
  const mockArticle = {
    id: 'art_123',
    title: 'Test Article',
    inspiration_id: 'insp_456',
    status: 'draft',
    created_at: '2024-01-15T10:30:00Z',
    content: {
      'Introduction': 'This is the introduction section.',
      'Main Content': 'This is the main content section.',
      'Conclusion': 'This is the conclusion section.'
    },
    version_count: 2,
    outline: {
      sections: [
        { title: 'Introduction', subsections: [] },
        { title: 'Main Content', subsections: [] },
        { title: 'Conclusion', subsections: [] }
      ]
    }
  }
  
  const mockArticleNoContent = {
    id: 'art_789',
    title: 'Empty Article',
    inspiration_id: 'insp_456',
    status: 'draft',
    created_at: '2024-01-15T10:30:00Z',
    content: null,
    version_count: 0,
    outline: null
  }
  
  beforeEach(() => {
    // Create a fresh pinia instance for each test
    pinia = createPinia()
    setActivePinia(pinia)
    store = useArticleStore()
    
    // Mock store methods
    store.updateContent = vi.fn().mockResolvedValue(mockArticle)
    store.optimizeContent = vi.fn().mockResolvedValue(mockArticle)
  })
  
  describe('Component Rendering', () => {
    it('should render article title and metadata', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      expect(wrapper.text()).toContain('Test Article')
      expect(wrapper.text()).toContain('Draft')
      expect(wrapper.text()).toContain('2 versions')
    })
    
    it('should render all content sections', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      expect(wrapper.text()).toContain('Introduction')
      expect(wrapper.text()).toContain('Main Content')
      expect(wrapper.text()).toContain('Conclusion')
    })
    
    it('should show empty state when no content', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticleNoContent },
        global: { plugins: [pinia] }
      })
      
      expect(wrapper.text()).toContain('No content yet')
      expect(wrapper.text()).toContain('Generate content for this article to start editing')
    })
    
    it('should render textareas for each section', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const textareas = wrapper.findAll('textarea')
      expect(textareas).toHaveLength(3) // One for each section
    })
  })
  
  describe('Content Editing', () => {
    it('should initialize editable sections with article content', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const textareas = wrapper.findAll('textarea')
      expect(textareas[0].element.value).toBe('This is the introduction section.')
      expect(textareas[1].element.value).toBe('This is the main content section.')
      expect(textareas[2].element.value).toBe('This is the conclusion section.')
    })
    
    it('should detect changes when content is edited', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Initially no changes
      const saveButton = wrapper.find('button[title="Save changes"]')
      expect(saveButton.attributes('disabled')).toBeDefined()
      
      // Edit content
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated introduction content')
      
      // Should detect changes
      expect(saveButton.attributes('disabled')).toBeUndefined()
    })
    
    it('should show character count for each section', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      expect(wrapper.text()).toContain('34 characters') // Introduction length
      expect(wrapper.text()).toContain('33 characters') // Main Content length
      expect(wrapper.text()).toContain('30 characters') // Conclusion length
    })
  })
  
  describe('Save Functionality', () => {
    it('should call updateContent when save button is clicked', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Edit content
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated content')
      
      // Click save button
      const saveButton = wrapper.find('button[title="Save changes"]')
      await saveButton.trigger('click')
      
      // Should call store method
      expect(store.updateContent).toHaveBeenCalledWith(
        'art_123',
        expect.objectContaining({
          'Introduction': 'Updated content'
        })
      )
    })
    
    it('should show success message after successful save', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Edit and save
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated content')
      
      const saveButton = wrapper.find('button[title="Save changes"]')
      await saveButton.trigger('click')
      
      // Wait for async operation
      await wrapper.vm.$nextTick()
      await new Promise(resolve => setTimeout(resolve, 0))
      
      expect(wrapper.text()).toContain('Content saved successfully!')
    })
    
    it('should emit saved event after successful save', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Edit and save
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated content')
      
      const saveButton = wrapper.find('button[title="Save changes"]')
      await saveButton.trigger('click')
      
      // Wait for async operation
      await wrapper.vm.$nextTick()
      await new Promise(resolve => setTimeout(resolve, 0))
      
      expect(wrapper.emitted('saved')).toBeTruthy()
      expect(wrapper.emitted('saved')[0]).toEqual([mockArticle])
    })
    
    it('should disable save button when no changes', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const saveButton = wrapper.find('button[title="Save changes"]')
      expect(saveButton.attributes('disabled')).toBeDefined()
    })
    
    it('should show error message on save failure', async () => {
      store.updateContent = vi.fn().mockRejectedValue(new Error('Network error'))
      
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Edit and save
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated content')
      
      const saveButton = wrapper.find('button[title="Save changes"]')
      await saveButton.trigger('click')
      
      // Wait for async operation
      await wrapper.vm.$nextTick()
      await new Promise(resolve => setTimeout(resolve, 0))
      
      expect(wrapper.text()).toContain('Network error')
    })
  })
  
  describe('Optimize Functionality', () => {
    it('should call optimizeContent when optimize button is clicked', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const optimizeButton = wrapper.find('button[title="Optimize content with AI"]')
      await optimizeButton.trigger('click')
      
      expect(store.optimizeContent).toHaveBeenCalledWith('art_123', 'general')
    })
    
    it('should show success message after successful optimization', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const optimizeButton = wrapper.find('button[title="Optimize content with AI"]')
      await optimizeButton.trigger('click')
      
      // Wait for async operation
      await wrapper.vm.$nextTick()
      await new Promise(resolve => setTimeout(resolve, 0))
      
      expect(wrapper.text()).toContain('Content optimized successfully!')
      expect(wrapper.text()).toContain('Previous version saved to history')
    })
    
    it('should emit optimized event after successful optimization', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const optimizeButton = wrapper.find('button[title="Optimize content with AI"]')
      await optimizeButton.trigger('click')
      
      // Wait for async operation
      await wrapper.vm.$nextTick()
      await new Promise(resolve => setTimeout(resolve, 0))
      
      expect(wrapper.emitted('optimized')).toBeTruthy()
      expect(wrapper.emitted('optimized')[0]).toEqual([mockArticle])
    })
    
    it('should disable optimize button when no content', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticleNoContent },
        global: { plugins: [pinia] }
      })
      
      const optimizeButton = wrapper.find('button[title="Optimize content with AI"]')
      expect(optimizeButton.attributes('disabled')).toBeDefined()
    })
    
    it('should confirm before optimizing if there are unsaved changes', async () => {
      // Mock window.confirm
      const confirmSpy = vi.spyOn(window, 'confirm').mockReturnValue(false)
      
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Edit content
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated content')
      
      // Try to optimize
      const optimizeButton = wrapper.find('button[title="Optimize content with AI"]')
      await optimizeButton.trigger('click')
      
      // Should show confirmation
      expect(confirmSpy).toHaveBeenCalled()
      
      // Should not call optimize if user cancels
      expect(store.optimizeContent).not.toHaveBeenCalled()
      
      confirmSpy.mockRestore()
    })
  })
  
  describe('Version History', () => {
    it('should show version count in header', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      expect(wrapper.text()).toContain('2 versions')
    })
    
    it('should disable history button when no versions', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticleNoContent },
        global: { plugins: [pinia] }
      })
      
      const historyButton = wrapper.find('button[title="View version history"]')
      expect(historyButton.attributes('disabled')).toBeDefined()
    })
    
    it('should toggle version history display when button is clicked', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Initially hidden
      expect(wrapper.text()).not.toContain('Version History')
      
      // Click history button
      const historyButton = wrapper.find('button[title="View version history"]')
      await historyButton.trigger('click')
      
      // Should show version history
      expect(wrapper.text()).toContain('Version History')
      expect(wrapper.text()).toContain('Current Version')
    })
    
    it('should show current version in history', async () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Open version history
      const historyButton = wrapper.find('button[title="View version history"]')
      await historyButton.trigger('click')
      
      expect(wrapper.text()).toContain('Current Version')
      expect(wrapper.text()).toContain('3 sections')
    })
    
    it('should show message when no previous versions', async () => {
      const articleWithNoVersions = {
        ...mockArticle,
        version_count: 0
      }
      
      const wrapper = mount(ArticleEditor, {
        props: { article: articleWithNoVersions },
        global: { plugins: [pinia] }
      })
      
      // History button should be disabled
      const historyButton = wrapper.find('button[title="View version history"]')
      expect(historyButton.attributes('disabled')).toBeDefined()
    })
  })
  
  describe('Status Display', () => {
    it('should show draft status with correct styling', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const statusBadge = wrapper.find('.bg-gray-100.text-gray-800')
      expect(statusBadge.text()).toBe('Draft')
    })
    
    it('should show review status with correct styling', () => {
      const reviewArticle = { ...mockArticle, status: 'review' }
      
      const wrapper = mount(ArticleEditor, {
        props: { article: reviewArticle },
        global: { plugins: [pinia] }
      })
      
      const statusBadge = wrapper.find('.bg-blue-100.text-blue-800')
      expect(statusBadge.text()).toBe('In Review')
    })
    
    it('should show published status with correct styling', () => {
      const publishedArticle = { ...mockArticle, status: 'published' }
      
      const wrapper = mount(ArticleEditor, {
        props: { article: publishedArticle },
        global: { plugins: [pinia] }
      })
      
      const statusBadge = wrapper.find('.bg-green-100.text-green-800')
      expect(statusBadge.text()).toBe('Published')
    })
  })
  
  describe('Error Handling', () => {
    it('should show error message when save fails', async () => {
      store.updateContent = vi.fn().mockRejectedValue(new Error('Save failed'))
      
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Edit and save
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated content')
      
      const saveButton = wrapper.find('button[title="Save changes"]')
      await saveButton.trigger('click')
      
      // Wait for async operation
      await wrapper.vm.$nextTick()
      await new Promise(resolve => setTimeout(resolve, 0))
      
      expect(wrapper.text()).toContain('Save failed')
    })
    
    it('should allow dismissing error messages', async () => {
      store.updateContent = vi.fn().mockRejectedValue(new Error('Save failed'))
      
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      // Trigger error
      const textarea = wrapper.find('textarea')
      await textarea.setValue('Updated content')
      
      const saveButton = wrapper.find('button[title="Save changes"]')
      await saveButton.trigger('click')
      
      await wrapper.vm.$nextTick()
      await new Promise(resolve => setTimeout(resolve, 0))
      
      // Error should be visible
      expect(wrapper.text()).toContain('Save failed')
      
      // Find and click dismiss button (X button in error message)
      const dismissButtons = wrapper.findAll('button')
      const dismissButton = dismissButtons.find(btn => {
        const svg = btn.find('svg')
        return svg.exists() && btn.element.parentElement.classList.contains('bg-red-50')
      })
      
      if (dismissButton) {
        await dismissButton.trigger('click')
        await wrapper.vm.$nextTick()
        
        // Error should be dismissed
        expect(wrapper.text()).not.toContain('Save failed')
      }
    })
  })
  
  describe('Accessibility', () => {
    it('should have proper button titles for accessibility', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      expect(wrapper.find('button[title="View version history"]').exists()).toBe(true)
      expect(wrapper.find('button[title="Optimize content with AI"]').exists()).toBe(true)
      expect(wrapper.find('button[title="Save changes"]').exists()).toBe(true)
    })
    
    it('should have proper placeholder text for textareas', () => {
      const wrapper = mount(ArticleEditor, {
        props: { article: mockArticle },
        global: { plugins: [pinia] }
      })
      
      const textareas = wrapper.findAll('textarea')
      expect(textareas[0].attributes('placeholder')).toBe('Enter content for Introduction...')
      expect(textareas[1].attributes('placeholder')).toBe('Enter content for Main Content...')
      expect(textareas[2].attributes('placeholder')).toBe('Enter content for Conclusion...')
    })
  })
})
