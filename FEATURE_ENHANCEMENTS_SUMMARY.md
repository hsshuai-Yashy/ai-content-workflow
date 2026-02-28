# 功能增强总结

## 已完成的工作

### 1. 删除功能

#### 后端 API
- ✅ 添加 `DELETE /api/inspirations/{id}` 端点
- ✅ 添加 `DELETE /api/articles/{id}` 端点
- ✅ 在 `storage.py` 中实现 `delete_inspiration()` 和 `delete_article()` 方法
- ✅ 添加 `get_inspiration()` 和 `get_article()` 辅助方法用于检查存在性

#### 前端 API 客户端
- ✅ 在 `api.js` 中添加 `deleteInspiration()` 方法
- ✅ 在 `api.js` 中添加 `deleteArticle()` 方法

#### 前端 Store
- ✅ 在 `inspirations.js` store 中添加 `deleteInspiration()` action
- ✅ 在 `articles.js` store 中添加 `deleteArticle()` action

#### 前端 UI
- ✅ 在 `InspirationCard.vue` 中添加删除按钮
- ✅ 添加 `delete` 事件发射器

### 2. 编辑大纲功能

#### 后端 API
- ✅ 添加 `PUT /api/articles/{id}/outline` 端点
- ✅ 支持更新文章大纲的章节和子章节

#### 前端 API 客户端
- ✅ 在 `api.js` 中添加 `updateArticleOutline()` 方法

#### 前端 Store
- ✅ 在 `articles.js` store 中添加 `updateOutline()` action

### 3. 品牌名称更新
- ✅ 更新 `index.html` 标题为"波派AI的内容工作流"
- ✅ 更新中文翻译 (`zh.json`) 中的品牌名称
- ✅ 更新英文翻译 (`en.json`) 中的品牌名称

## 需要完成的工作

### 1. UI 组件更新

#### InspirationsView.vue
需要添加删除确认对话框和处理删除事件：

```vue
<template>
  <!-- 在 InspirationCard 上添加 @delete 事件处理 -->
  <InspirationCard
    v-for="inspiration in filteredInspirations"
    :key="inspiration.id"
    :inspiration="inspiration"
    @delete="handleDelete"
    @create-article="handleCreateArticle"
  />
  
  <!-- 添加确认对话框 -->
  <ConfirmDialog
    v-if="showDeleteConfirm"
    :title="$t('inspirations.deleteConfirm')"
    @confirm="confirmDelete"
    @cancel="cancelDelete"
  />
</template>

<script setup>
import { ref } from 'vue'
import { useInspirationStore } from '@/stores/inspirations'

const inspirationStore = useInspirationStore()
const showDeleteConfirm = ref(false)
const inspirationToDelete = ref(null)

function handleDelete(inspiration) {
  inspirationToDelete.value = inspiration
  showDeleteConfirm.value = true
}

async function confirmDelete() {
  try {
    await inspirationStore.deleteInspiration(inspirationToDelete.value.id)
    showDeleteConfirm.value = false
    inspirationToDelete.value = null
    // 显示成功消息
  } catch (error) {
    // 显示错误消息
  }
}

function cancelDelete() {
  showDeleteConfirm.value = false
  inspirationToDelete.value = null
}
</script>
```

#### ArticleCard.vue
需要添加删除按钮（类似 InspirationCard）：

```vue
<template>
  <div class="article-card">
    <!-- 现有内容 -->
    
    <!-- 在操作按钮区域添加删除按钮 -->
    <button
      @click.stop="$emit('delete', article)"
      class="text-red-600 hover:text-red-800"
    >
      {{ $t('common.delete') }}
    </button>
  </div>
</template>

<script setup>
const emit = defineEmits(['click', 'delete', /* 其他事件 */])
</script>
```

#### ArticlesView.vue
需要添加删除确认对话框和处理删除事件（类似 InspirationsView）

#### OutlineView.vue 或 ArticleDetailView.vue
需要添加编辑大纲的功能：

```vue
<template>
  <div class="outline-editor">
    <h3>{{ $t('articles.outline') }}</h3>
    
    <!-- 显示/编辑模式切换 -->
    <button @click="toggleEditMode">
      {{ isEditing ? $t('common.save') : $t('common.edit') }}
    </button>
    
    <!-- 编辑模式 -->
    <div v-if="isEditing">
      <div v-for="(section, index) in editableOutline.sections" :key="index">
        <input v-model="section.title" :placeholder="$t('articles.sectionTitle')" />
        <div v-for="(subsection, subIndex) in section.subsections" :key="subIndex">
          <input v-model="section.subsections[subIndex]" />
        </div>
        <button @click="addSubsection(index)">添加子章节</button>
        <button @click="removeSection(index)">删除章节</button>
      </div>
      <button @click="addSection">添加章节</button>
    </div>
    
    <!-- 显示模式 -->
    <div v-else>
      <!-- 现有的大纲显示代码 -->
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useArticleStore } from '@/stores/articles'

const articleStore = useArticleStore()
const isEditing = ref(false)
const editableOutline = ref(null)

function toggleEditMode() {
  if (isEditing.value) {
    // 保存
    saveOutline()
  } else {
    // 进入编辑模式
    editableOutline.value = JSON.parse(JSON.stringify(articleStore.currentArticle.outline))
  }
  isEditing.value = !isEditing.value
}

async function saveOutline() {
  try {
    await articleStore.updateOutline(
      articleStore.currentArticle.id,
      editableOutline.value
    )
    // 显示成功消息
  } catch (error) {
    // 显示错误消息
  }
}

function addSection() {
  editableOutline.value.sections.push({
    title: '',
    subsections: []
  })
}

function removeSection(index) {
  editableOutline.value.sections.splice(index, 1)
}

function addSubsection(sectionIndex) {
  editableOutline.value.sections[sectionIndex].subsections.push('')
}
</script>
```

### 2. 创建确认对话框组件

创建 `src/web/frontend/src/components/ConfirmDialog.vue`：

```vue
<template>
  <div class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white rounded-lg p-6 max-w-md w-full mx-4">
      <h3 class="text-lg font-semibold mb-4">{{ title }}</h3>
      <p v-if="message" class="text-gray-600 mb-6">{{ message }}</p>
      
      <div class="flex justify-end space-x-3">
        <button
          @click="$emit('cancel')"
          class="px-4 py-2 text-gray-700 bg-gray-100 rounded hover:bg-gray-200"
        >
          {{ $t('common.cancel') }}
        </button>
        <button
          @click="$emit('confirm')"
          class="px-4 py-2 text-white bg-red-600 rounded hover:bg-red-700"
        >
          {{ $t('common.confirm') }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    required: true
  },
  message: {
    type: String,
    default: ''
  }
})

defineEmits(['confirm', 'cancel'])
</script>
```

### 3. 构建前端

完成上述UI更新后，需要重新构建前端：

```bash
cd ai-content-workflow/src/web/frontend
npm run build
cd ../../..
```

或使用快速构建脚本：

```bash
cd ai-content-workflow
quick-rebuild.bat
```

### 4. 测试

1. 启动服务器：
   ```bash
   python -m src.web.server
   ```

2. 测试删除功能：
   - 删除灵感
   - 删除文章
   - 确认删除后数据从列表中移除

3. 测试编辑大纲功能：
   - 打开文章详情页
   - 点击编辑大纲
   - 添加/删除/修改章节
   - 保存并验证更改

## 文件清单

### 已修改的文件

#### 后端
- `src/web/routers/inspirations.py` - 添加删除端点
- `src/web/routers/articles.py` - 添加删除和更新大纲端点
- `src/storage.py` - 添加删除方法

#### 前端
- `src/web/frontend/index.html` - 更新标题
- `src/web/frontend/src/utils/api.js` - 添加API方法
- `src/web/frontend/src/stores/inspirations.js` - 添加删除action
- `src/web/frontend/src/stores/articles.js` - 添加删除和更新大纲action
- `src/web/frontend/src/components/InspirationCard.vue` - 添加删除按钮
- `src/web/frontend/src/i18n/locales/zh.json` - 更新品牌名称
- `src/web/frontend/src/i18n/locales/en.json` - 更新品牌名称

### 需要创建的文件
- `src/web/frontend/src/components/ConfirmDialog.vue` - 确认对话框组件

### 需要修改的文件
- `src/web/frontend/src/views/InspirationsView.vue` - 添加删除处理
- `src/web/frontend/src/components/ArticleCard.vue` - 添加删除按钮
- `src/web/frontend/src/views/ArticlesView.vue` - 添加删除处理
- `src/web/frontend/src/views/ArticleDetailView.vue` 或创建新的 `OutlineEditor.vue` - 添加编辑大纲功能

## 注意事项

1. **删除确认**：删除操作应该有确认对话框，防止误删
2. **错误处理**：所有API调用都应该有适当的错误处理和用户提示
3. **加载状态**：删除和更新操作时应显示加载状态
4. **数据同步**：删除后应从本地状态中移除数据，避免需要重新加载
5. **大纲验证**：编辑大纲时应验证章节标题不为空

## 下一步

1. 完成上述UI组件的更新
2. 创建ConfirmDialog组件
3. 测试所有新功能
4. 重新构建前端
5. 部署并验证

所有后端API已经就绪，只需要完成前端UI的连接即可！
