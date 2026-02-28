# AI Content Workflow System

AI辅助内容创作工作流系统 - 从灵感到发布的完整创作流程

## 🎯 核心功能

这个系统帮你用AI完成内容创作的完整流程：

**灵感捕捉** → **生成大纲** → **生成内容** → **优化润色** → **发布导出**

### 功能特性

- � **灵感捕捉**: 快速记录创作灵感，支持标签分类
- � **智能大纲**: AI自动生成文R章结构大纲
- ✍️ **内容生成**: 分段生成高质量文章内容
- 🔧 **内容优化**: AI辅助润色和改进
- 📊 **状态管理**: 完整的草稿-审核-发布流程
- 🤖 **多AI支持**: 支持Claude、OpenAI、阿里云千问
- 🌐 **Web界面**: 现代化Vue.js前端，实时进度更新
- 🔌 **REST API**: 完整的RESTful API接口
- ⚡ **WebSocket**: 实时内容生成预览

## 🚀 快速开始

### 第一步：安装和配置

```bash
# 1. 进入项目目录
cd ai-content-workflow

# 2. 安装Python依赖
pip install -r requirements.txt

# 3. 配置API密钥（编辑 .env 文件）
cp .env.example .env

# 选择一个AI提供商：
AI_PROVIDER=mock          # 测试用（不需要API key）
# AI_PROVIDER=claude      # 使用Claude（需要ANTHROPIC_API_KEY）
# AI_PROVIDER=openai      # 使用OpenAI（需要OPENAI_API_KEY）
# AI_PROVIDER=qwen        # 使用阿里云千问（需要DASHSCOPE_API_KEY）

# 4. 构建前端（首次使用需要）
cd src/web/frontend
npm install
npm run build
cd ../../..

# 5. 启动Web服务器
python -m src.web.server

# 6. 打开浏览器访问
# http://localhost:8000
```

> **注意**：如果跳过步骤4（前端构建），访问 `http://localhost:8000/` 会返回404。
> 你仍然可以使用API文档：`http://localhost:8000/api/docs`
> 
> 详细说明请查看 [FRONTEND_SETUP.md](FRONTEND_SETUP.md)

### 第二步：创作流程（Web界面）

#### 1. 添加灵感 💡
- 点击"添加灵感"按钮
- 输入你的想法，比如："写一篇关于Python异步编程的文章"
- 添加标签：Python、异步编程
- 保存

#### 2. 生成大纲 📝
- 在灵感列表找到刚才的灵感
- 点击"生成大纲"
- 输入文章标题："Python异步编程完全指南"
- AI会自动生成文章结构（章节和小节）

#### 3. 生成内容 ✍️（最酷的部分！）

有两种方式生成文章内容：

**方式一：从灵感直接生成（推荐）**
- 在灵感列表找到你的灵感
- 点击"Create Article"按钮
- **自动完成整个流程**：
  - 创建文章
  - 生成大纲
  - 生成所有章节内容
- **实时看到内容逐段生成**：
  - 进度条显示当前进度（0-100%）
  - 实时显示正在生成哪个章节
  - 内容一段段出现在编辑器中
  - 完成后自动跳转到文章详情页

**方式二：手动分步生成**
- 在文章列表找到你的文章
- 点击"生成内容"
- 选择要生成的章节（或全选）
- 点击"开始生成"
- 同样支持实时进度显示

#### 4. 编辑和优化 🔧
- 手动编辑任何内容
- 点击"优化内容"选择优化类型：
  - 通用优化
  - 语法优化
  - 风格优化
  - 可读性优化
- 查看历史版本，可以回退

#### 5. 管理和导出 📊
- 更新文章状态：草稿 → 审核 → 已发布
- 点击"导出"下载Markdown文件
- 按状态筛选文章

### 使用命令行（适合自动化）

```bash
# 1. 添加灵感
python -m src.cli add-inspiration "写一篇关于Docker的文章" -t Docker -t 容器化

# 2. 生成大纲
python -m src.cli generate-outline <灵感ID> "Docker容器化实战指南"

# 3. 生成内容
python -m src.cli generate-content <文章ID>

# 4. 优化内容
python -m src.cli optimize <文章ID> -t grammar

# 5. 更新状态
python -m src.cli update-status <文章ID> published

# 6. 导出
python -m src.cli export <文章ID> output.md
```

## 🎨 Web界面特色功能

### 一键生成文章（最新功能！）
- **从灵感到成品，一键完成**：点击"Create Article"按钮，自动完成创建文章、生成大纲、生成内容的全流程
- **实时进度可视化**：进度条显示百分比，实时消息告诉你正在做什么
- **WebSocket 实时通信**：内容一段段实时出现，不用刷新页面
- **自动跳转**：生成完成后自动跳转到文章详情页，立即查看成果
- **智能错误恢复**：如果生成失败，可以一键重试，WebSocket 断开会自动重连（最多3次）

### 实时进度显示
- WebSocket实时推送生成进度
- 看到"正在生成第2章节，共5章节"
- 进度百分比（0-100%）和当前操作状态
- 响应式设计，支持手机、平板、桌面

### 智能错误提示
- 如果API key没配置：提示"API key未配置，请在设置中添加"
- 如果网络断开：提示"连接失败，请检查网络"
- 如果输入有误：明确告诉你哪个字段有问题
- 生成失败时显示友好的错误消息和重试按钮

### 标签和筛选
- 给灵感打标签，方便分类
- 按标签筛选灵感
- 按状态筛选文章（草稿/审核/已发布）

### 版本历史
- 每次优化都保存历史版本
- 可以查看和恢复任何历史版本
- 不用担心改坏了

## 🤖 AI提供商配置

### Mock模式（测试用）
```bash
AI_PROVIDER=mock
# 不需要API key，返回模拟内容，适合测试
```

### Claude（推荐）
```bash
AI_PROVIDER=claude
ANTHROPIC_API_KEY=your_key_here
# 获取key: https://console.anthropic.com/
```

### OpenAI
```bash
AI_PROVIDER=openai
OPENAI_API_KEY=your_key_here
# 获取key: https://platform.openai.com/
```

### 阿里云千问
```bash
AI_PROVIDER=qwen
DASHSCOPE_API_KEY=your_key_here
QWEN_MODEL=qwen-plus
# 获取key: https://help.aliyun.com/zh/model-studio/get-api-key
# 详细文档: QWEN_GUIDE.md
```

## 🎬 快速演示

想看完整流程？运行演示脚本：

```bash
python demo.py
```

这会自动演示：
- ✓ 创建灵感
- ✓ 生成大纲
- ✓ 生成内容
- ✓ 优化内容
- ✓ 状态管理
- ✓ 导出文章

## 🔍 实际使用场景

### 场景1：技术博客作者（推荐使用Web界面）
1. 灵感："写一篇关于Kubernetes部署的文章"
2. **点击"Create Article"按钮**
3. **自动完成**：创建文章 → 生成大纲 → 生成所有章节内容
4. **实时观看**：进度条显示进度，内容逐段出现
5. 手动调整：添加自己的经验和代码示例
6. 优化：语法检查和可读性优化
7. 导出：发布到博客平台

**时间节省**：从30分钟手动操作减少到5分钟一键生成！

### 场景2：内容团队协作
1. 编辑添加灵感和标签
2. 作者生成大纲和初稿（状态：草稿）
3. 编辑审核和优化（状态：审核）
4. 最终发布（状态：已发布）
5. 按状态筛选查看进度

### 场景3：批量内容生成
1. 用命令行批量添加灵感
2. 脚本自动生成大纲和内容
3. 人工审核和调整
4. 批量导出

## 📚 API文档

启动服务器后，访问：
- **交互式API文档**: http://localhost:8000/api/docs
- **API参考文档**: http://localhost:8000/api/redoc
- **健康检查**: http://localhost:8000/api/health

可以直接在浏览器里测试所有API接口！

### 主要API端点

- `GET /api/inspirations` - 列出灵感
- `POST /api/inspirations` - 创建灵感
- `GET /api/articles` - 列出文章
- `POST /api/articles` - 创建文章（从灵感创建）
- `GET /api/articles/{id}` - 获取文章详情
- `POST /api/articles/{id}/generate-outline` - 生成大纲
- `POST /api/articles/{id}/generate-content` - 生成内容（支持WebSocket）
- `POST /api/articles/{id}/optimize` - 优化内容
- `PUT /api/articles/{id}/status` - 更新状态
- `GET /api/articles/{id}/export` - 导出文章
- `WS /api/ws/{client_id}` - WebSocket连接（实时进度更新）

详细文档请查看 [API_DOCUMENTATION.md](API_DOCUMENTATION.md) 和 [WEBSOCKET_PROTOCOL.md](WEBSOCKET_PROTOCOL.md)

## 🛠️ 故障排除

### 问题：访问 http://localhost:8000/ 返回404

**原因**：前端还没有构建

**解决方案**：
```bash
# 构建前端
cd src/web/frontend
npm install
npm run build
cd ../../..

# 重启服务器
python -m src.web.server
```

或者直接使用API文档：`http://localhost:8000/api/docs`

### 问题：服务器启动失败
```bash
# 安装Python依赖
pip install -r requirements.txt
```

### 问题：npm install 失败

**原因**：未安装Node.js

**解决方案**：
- 访问 https://nodejs.org/ 下载安装Node.js (推荐v16或更高版本)
- 检查版本：`node --version`

### 问题：WebSocket连接失败或断开
- **自动重连**：系统会自动尝试重连（最多3次，指数退避）
- **优雅降级**：如果WebSocket完全失败，功能仍可用，只是没有实时更新
- 检查CORS配置（.env中的CORS_ORIGINS）
- 查看浏览器控制台的WebSocket连接日志

### 问题：API调用超时

**原因**：AI生成操作需要较长时间（60-120秒）

**解决方案**：
- 系统已配置5分钟超时，足够完成生成
- 如需调整，修改 `.env` 文件：
  ```bash
  VITE_API_TIMEOUT_DEFAULT=30000    # 默认超时（30秒）
  VITE_API_TIMEOUT_AI=300000        # AI生成超时（5分钟）
  ```
- 修改后需要重新构建前端：`npm run build`

### 问题：API调用失败
- 检查API key是否正确
- 确认AI_PROVIDER设置正确（mock/claude/openai/qwen）
- 查看日志：`LOG_LEVEL=DEBUG python -m src.web.server`

### 问题：数据文件损坏

**解决方案**:
```bash
# 备份数据
cp -r data data_backup

# 检查JSON文件格式
python -c "import json; json.load(open('data/articles.json'))"

# 如果文件损坏，从备份恢复
cp -r data_backup/* data/
```

更多故障排除信息请查看 [QUICKSTART.md](QUICKSTART.md)

## 💡 小贴士

1. **先用mock模式测试**：不需要API key，快速了解功能
2. **一键生成最方便**：在灵感列表直接点"Create Article"，自动完成全流程
3. **实时预览很酷**：生成内容时看着文字一段段出现，进度条实时更新
4. **善用标签**：给灵感打标签，方便后续查找
5. **保存历史版本**：优化前的版本都会保存，放心改
6. **查看API文档**：http://localhost:8000/api/docs 可以直接测试
7. **WebSocket自动重连**：网络断开会自动重连（最多3次），不用担心

## 🧪 开发和测试

```bash
# 运行测试
pytest tests/

# 运行属性测试
pytest tests/ --hypothesis-iterations=1000

# 代码覆盖率
pytest --cov=src --cov-report=html

# 代码格式化
black src/ tests/

# 类型检查
mypy src/
```

## 🏗️ 架构

系统采用分层架构，支持CLI和Web两种访问方式：

```
Web UI (Vue.js) ←→ REST API + WebSocket
         ↓              ↓
    CLI Layer    FastAPI Layer
         ↓              ↓
    Application Layer (业务逻辑)
         ↓
    AI Provider Layer | Storage Layer
    (AI集成)          | (数据持久化)
```

### Web界面技术栈
- **前端**: Vue.js 3 + Vite + Pinia + Tailwind CSS
- **后端**: FastAPI + WebSocket
- **实时通信**: WebSocket实时推送进度和内容
- **状态管理**: Pinia状态管理，数据持久化
- **错误处理**: 优雅降级，自动重连（最多3次）

### 核心特性
- **一键生成**: 从灵感到成品文章，一键完成全流程
- **实时预览**: WebSocket实时推送内容生成进度（0-100%）
- **响应式设计**: 适配桌面和移动设备
- **结构化日志**: structlog JSON格式日志
- **重试机制**: tenacity指数退避重试
- **优雅降级**: WebSocket失败时自动降级，功能仍可用

## 📖 更多文档

- **[QUICKSTART.md](QUICKSTART.md)** - 详细的快速开始指南
- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - 完整的API参考
- **[WEBSOCKET_PROTOCOL.md](WEBSOCKET_PROTOCOL.md)** - WebSocket协议文档
- **[QWEN_GUIDE.md](QWEN_GUIDE.md)** - 阿里云千问使用指南

## 📄 许可证

MIT License

## 🌍 国际化支持

系统支持中英文双语界面！

### 特性

- ✅ 自动检测浏览器语言
- ✅ 右上角语言切换按钮
- ✅ 语言偏好自动保存
- ✅ 完整的中英文翻译

### 使用方法

1. 访问 `http://localhost:8000/`
2. 点击右上角的语言切换按钮（中文/English）
3. 界面立即切换语言，偏好自动保存

翻译文件位置：
- 英文：`src/web/frontend/src/i18n/locales/en.json`
- 中文：`src/web/frontend/src/i18n/locales/zh.json`
