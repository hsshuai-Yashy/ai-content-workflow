import { createRouter, createWebHistory } from 'vue-router'

/**
 * Vue Router Configuration
 * 
 * Defines application routes and navigation guards
 * 
 * Routes:
 * - / (home): Landing page
 * - /inspirations: List of all inspirations
 * - /articles: List of all articles
 * - /articles/:id: Article detail and edit view
 * 
 * Validates Requirements: 1.2
 */

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue'),
      meta: {
        title: 'Home - AI Content Workflow'
      }
    },
    {
      path: '/inspirations',
      name: 'inspirations',
      component: () => import('../views/InspirationsView.vue'),
      meta: {
        title: 'Inspirations - AI Content Workflow'
      }
    },
    {
      path: '/articles',
      name: 'articles',
      component: () => import('../views/ArticlesView.vue'),
      meta: {
        title: 'Articles - AI Content Workflow'
      }
    },
    {
      path: '/articles/:id',
      name: 'article-detail',
      component: () => import('../views/ArticleDetailView.vue'),
      meta: {
        title: 'Article Detail - AI Content Workflow',
        requiresArticle: true
      },
      // Validate that article ID is provided
      beforeEnter: (to, from, next) => {
        if (!to.params.id) {
          console.warn('[Router] Article ID is required')
          next({ name: 'articles' })
        } else {
          next()
        }
      }
    },
    {
      // Catch-all route for 404
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('../views/HomeView.vue'),
      meta: {
        title: 'Page Not Found - AI Content Workflow'
      }
    }
  ],
  // Scroll to top on route change
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

/**
 * Global navigation guard - Before each route
 * 
 * Handles:
 * - Page title updates
 * - Route validation
 * - Loading state management
 */
router.beforeEach((to, from, next) => {
  // Update page title
  if (to.meta.title) {
    document.title = to.meta.title
  }
  
  // Log navigation in development
  if (import.meta.env.DEV) {
    console.log('[Router] Navigating from', from.path, 'to', to.path)
  }
  
  next()
})

/**
 * Global navigation guard - After each route
 * 
 * Handles:
 * - Analytics tracking (if implemented)
 * - Error logging
 */
router.afterEach((to, from) => {
  // Log successful navigation in development
  if (import.meta.env.DEV) {
    console.log('[Router] Navigation complete:', to.path)
  }
  
  // Could add analytics tracking here
  // Example: trackPageView(to.path)
})

/**
 * Global error handler
 * 
 * Catches navigation errors and handles them gracefully
 */
router.onError((error) => {
  console.error('[Router] Navigation error:', error)
  
  // Could show error notification to user
  // Example: showNotification('Navigation failed', 'error')
})

export default router

