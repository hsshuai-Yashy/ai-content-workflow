/**
 * Validation script for Article Management Components
 * 
 * This script validates that the article components are properly structured
 * and follow the same patterns as the inspiration components.
 */

import { readFileSync, existsSync } from 'fs'
import { fileURLToPath } from 'url'
import { dirname, join } from 'path'

const __filename = fileURLToPath(import.meta.url)
const __dirname = dirname(__filename)

const REQUIRED_FILES = [
  'src/components/ArticleCard.vue',
  'src/components/ArticleList.vue',
  'src/components/__tests__/ArticleCard.test.js',
  'src/components/__tests__/ArticleList.test.js',
  'src/views/ArticlesView.vue'
]

const REQUIRED_PATTERNS = {
  'ArticleCard.vue': [
    'article',
    'status',
    'clickable',
    'showActions',
    '@click',
    'status-update'
  ],
  'ArticleList.vue': [
    'ArticleCard',
    'useArticleStore',
    'selectedStatus',
    'filteredArticles',
    'fetchArticles'
  ],
  'ArticlesView.vue': [
    'ArticleList',
    'handleArticleClick'
  ]
}

console.log('🔍 Validating Article Management Components...\n')

let allValid = true

// Check if all required files exist
console.log('📁 Checking required files...')
for (const file of REQUIRED_FILES) {
  const filePath = join(__dirname, file)
  const exists = existsSync(filePath)
  
  if (exists) {
    console.log(`  ✅ ${file}`)
  } else {
    console.log(`  ❌ ${file} - NOT FOUND`)
    allValid = false
  }
}

console.log()

// Check if files contain required patterns
console.log('🔎 Checking component patterns...')
for (const [fileName, patterns] of Object.entries(REQUIRED_PATTERNS)) {
  const filePath = join(__dirname, 'src/components', fileName)
  
  if (!existsSync(filePath)) {
    // Try views directory
    const viewPath = join(__dirname, 'src/views', fileName)
    if (!existsSync(viewPath)) {
      console.log(`  ⚠️  ${fileName} - File not found, skipping pattern check`)
      continue
    }
  }
  
  const content = readFileSync(
    existsSync(filePath) ? filePath : join(__dirname, 'src/views', fileName),
    'utf-8'
  )
  
  console.log(`  📄 ${fileName}:`)
  
  for (const pattern of patterns) {
    const found = content.includes(pattern)
    
    if (found) {
      console.log(`    ✅ Contains "${pattern}"`)
    } else {
      console.log(`    ❌ Missing "${pattern}"`)
      allValid = false
    }
  }
  
  console.log()
}

// Check component structure
console.log('🏗️  Checking component structure...')

const articleCardPath = join(__dirname, 'src/components/ArticleCard.vue')
if (existsSync(articleCardPath)) {
  const content = readFileSync(articleCardPath, 'utf-8')
  
  const hasTemplate = content.includes('<template>')
  const hasScript = content.includes('<script setup>')
  const hasStyle = content.includes('<style')
  const hasProps = content.includes('defineProps')
  const hasEmits = content.includes('defineEmits') || content.includes('emit')
  
  console.log('  ArticleCard.vue:')
  console.log(`    ${hasTemplate ? '✅' : '❌'} Has <template> section`)
  console.log(`    ${hasScript ? '✅' : '❌'} Has <script setup> section`)
  console.log(`    ${hasStyle ? '✅' : '❌'} Has <style> section`)
  console.log(`    ${hasProps ? '✅' : '❌'} Defines props`)
  console.log(`    ${hasEmits ? '✅' : '❌'} Defines emits`)
  
  if (!hasTemplate || !hasScript || !hasProps || !hasEmits) {
    allValid = false
  }
}

console.log()

const articleListPath = join(__dirname, 'src/components/ArticleList.vue')
if (existsSync(articleListPath)) {
  const content = readFileSync(articleListPath, 'utf-8')
  
  const hasTemplate = content.includes('<template>')
  const hasScript = content.includes('<script setup>')
  const hasImports = content.includes('import')
  const hasStore = content.includes('useArticleStore')
  const hasComputed = content.includes('computed')
  const hasOnMounted = content.includes('onMounted')
  
  console.log('  ArticleList.vue:')
  console.log(`    ${hasTemplate ? '✅' : '❌'} Has <template> section`)
  console.log(`    ${hasScript ? '✅' : '❌'} Has <script setup> section`)
  console.log(`    ${hasImports ? '✅' : '❌'} Has imports`)
  console.log(`    ${hasStore ? '✅' : '❌'} Uses article store`)
  console.log(`    ${hasComputed ? '✅' : '❌'} Uses computed properties`)
  console.log(`    ${hasOnMounted ? '✅' : '❌'} Has onMounted hook`)
  
  if (!hasTemplate || !hasScript || !hasStore || !hasOnMounted) {
    allValid = false
  }
}

console.log()

// Check test files
console.log('🧪 Checking test files...')

const articleCardTestPath = join(__dirname, 'src/components/__tests__/ArticleCard.test.js')
if (existsSync(articleCardTestPath)) {
  const content = readFileSync(articleCardTestPath, 'utf-8')
  
  const hasDescribe = content.includes('describe(')
  const hasIt = content.includes('it(')
  const hasExpect = content.includes('expect(')
  const hasMount = content.includes('mount(')
  const testCount = (content.match(/it\(/g) || []).length
  
  console.log('  ArticleCard.test.js:')
  console.log(`    ${hasDescribe ? '✅' : '❌'} Has describe blocks`)
  console.log(`    ${hasIt ? '✅' : '❌'} Has test cases`)
  console.log(`    ${hasExpect ? '✅' : '❌'} Has assertions`)
  console.log(`    ${hasMount ? '✅' : '❌'} Mounts components`)
  console.log(`    ℹ️  Test count: ${testCount}`)
  
  if (!hasDescribe || !hasIt || !hasExpect || testCount < 10) {
    allValid = false
  }
}

console.log()

const articleListTestPath = join(__dirname, 'src/components/__tests__/ArticleList.test.js')
if (existsSync(articleListTestPath)) {
  const content = readFileSync(articleListTestPath, 'utf-8')
  
  const hasDescribe = content.includes('describe(')
  const hasIt = content.includes('it(')
  const hasExpect = content.includes('expect(')
  const hasPinia = content.includes('createPinia')
  const testCount = (content.match(/it\(/g) || []).length
  
  console.log('  ArticleList.test.js:')
  console.log(`    ${hasDescribe ? '✅' : '❌'} Has describe blocks`)
  console.log(`    ${hasIt ? '✅' : '❌'} Has test cases`)
  console.log(`    ${hasExpect ? '✅' : '❌'} Has assertions`)
  console.log(`    ${hasPinia ? '✅' : '❌'} Uses Pinia`)
  console.log(`    ℹ️  Test count: ${testCount}`)
  
  if (!hasDescribe || !hasIt || !hasExpect || !hasPinia || testCount < 10) {
    allValid = false
  }
}

console.log()

// Summary
console.log('=' .repeat(60))
if (allValid) {
  console.log('✅ All validations passed!')
  console.log('\nThe article management components are properly structured.')
  console.log('You can now run the tests with: npm test')
} else {
  console.log('❌ Some validations failed!')
  console.log('\nPlease review the errors above and fix the issues.')
  process.exit(1)
}
