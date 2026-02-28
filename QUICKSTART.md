# 快速开始指南

本指南将帮助你快速上手AI内容工作流系统，包括Web界面和命令行两种使用方式。

## 目录

- [安装](#安装)
- [配置](#配置)
- [使用Web界面（推荐）](#使用web界面推荐)
- [使用命令行](#使用命令行)
- [API文档](#api文档)
- [WebSocket协议](#websocket协议)
- [故障排除](#故障排除)

## 安装

```bash
# 1. 进入项目目录
cd ai-content-workflow

# 2. 安装依赖
pip install -r requirements.txt

# 或使用开发模式安装
pip install -e .
```

## 配置

创建 `.env` 文件配置API密钥和Web服务器：

```bash
# 复制示例配置
cp .env.example .env

# 编辑 .env 文件
# 选择AI Provider: mock, claude, openai, 或 qwen
AI_PROVIDER=mock

# 如果使用Claude
ANTHROPIC_API_KEY=your_api_key_here

# 如果使用OpenAI
OPENAI_API_KEY=your_api_key_here

# 如果使用阿里云千问
DASHSCOPE_API_KEY=your_api_key_here
QWEN_MODEL=qwen-plus

# 数据存储目录
DATA_DIR=./data

# Web服务器配置
WEB_HOST=0.0.0.0
WEB_PORT=8000

# CORS配置
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]

# 日志配置
LOG_LEVEL=INFO
LOG_FORMAT=json
```

查看 `.env.example` 文件获取所有可用配置选项的详细说明。

## 使用Web界面（推荐）

Web界面提供了最佳的用户体验，支持实时内容预览和进度更新。

### 1. 启动Web服务器

```bash
# 启动服务器
python -m src.web.server

# 服务器将在以下地址启动：
# - Web界面: http://localhost:8000
# - API文档: http://localhost:8000/api/docs
# - 健康检查: http://localhost:8000/api/health
```

### 2. 访问Web界面

打开浏览器访问 `http://localhost:8000`

### 3. 使用Web界面创作内容

#### 3.1 添加灵感

1. 点击"添加灵感"按钮
2. 输入灵感内容（例如："写一篇关于Python异步编程的文章"）
3. 添加标签（例如："Python", "异步编程"）
4. 点击"保存"

#### 3.2 生成大纲

1. 在灵感列表中找到你的灵感
2. 点击"生成大纲"按钮
3. 输入文章标题（例如："Python异步编程完全指南"）
4. 等待AI生成大纲
5. 查看生成的大纲结构

#### 3.3 生成内容（实时预览）

1. 在文章列表中找到你的文章
2. 点击"生成内容"按钮
3. 选择要生成的章节（或选择全部）
4. 点击"开始生成"
5. **实时查看内容生成进度**：
   - 进度条显示当前进度
   - 实时显示正在生成的章节
   - 内容逐段显示在编辑器中
6. 生成完成后可以编辑内容

#### 3.4 优化内容

1. 在文章编辑页面点击"优化内容"
2. 选择优化类型：
   - `general`: 通用优化
   - `grammar`: 语法优化
   - `style`: 风格优化
   - `readability`: 可读性优化
3. 等待AI优化内容
4. 查看优化后的内容
5. 可以查看历史版本

#### 3.5 管理文章状态

1. 在文章列表中选择文章
2. 更新状态：
   - `draft`: 草稿
   - `review`: 审核中
   - `published`: 已发布
3. 按状态筛选文章

#### 3.6 导出文章

1. 打开文章详情页
2. 点击"导出"按钮
3. 文章将以Markdown格式下载

### Web界面特性

- ✅ **实时预览**: WebSocket实时推送内容生成进度
- ✅ **响应式设计**: 适配桌面和移动设备
- ✅ **状态持久化**: 自动保存工作状态
- ✅ **错误处理**: 优雅降级，网络断开时继续工作
- ✅ **版本历史**: 查看和恢复历史版本
- ✅ **标签筛选**: 按标签快速查找灵感
- ✅ **状态筛选**: 按状态查看文章

## 使用命令行

## 快速演示

运行演示脚本查看完整工作流：

```bash
python demo.py
```

这将展示：
- ✓ 创建灵感
- ✓ 生成大纲
- ✓ 生成内容
- ✓ 优化内容
- ✓ 状态管理
- ✓ 导出文章

## API文档

### 访问交互式API文档

启动Web服务器后，访问以下地址查看完整的API文档：

- **Swagger UI**: `http://localhost:8000/api/docs`
- **ReDoc**: `http://localhost:8000/api/redoc`

### 主要API端点

#### 灵感管理

```bash
# 列出所有灵感
GET /api/inspirations
Query参数: tags (可选，按标签筛选)

# 创建新灵感
POST /api/inspirations
Body: {
  "content": "灵感内容",
  "tags": ["标签1", "标签2"]
}
```

#### 文章管理

```bash
# 列出所有文章
GET /api/articles
Query参数: status (可选，按状态筛选: draft, review, published)

# 获取文章详情
GET /api/articles/{article_id}

# 更新文章内容
PUT /api/articles/{article_id}/content
Body: {
  "sections": {
    "章节标题": "章节内容"
  }
}

# 更新文章状态
PUT /api/articles/{article_id}/status
Body: {
  "status": "draft" | "review" | "published"
}

# 导出文章
GET /api/articles/{article_id}/export
返回: Markdown格式文本
```

#### 内容生成（支持WebSocket）

```bash
# 生成大纲
POST /api/articles/{article_id}/generate-outline
Query参数: client_id (可选，WebSocket客户端ID)

# 生成内容
POST /api/articles/{article_id}/generate-content
Query参数: client_id (可选，WebSocket客户端ID)
Body: {
  "section_titles": ["章节1", "章节2"]  # 可选，不指定则生成所有章节
}

# 优化内容
POST /api/articles/{article_id}/optimize
Query参数: client_id (可选，WebSocket客户端ID)
Body: {
  "optimization_type": "general" | "grammar" | "style" | "readability"
}
```

### 使用curl调用API

```bash
# 创建灵感
curl -X POST http://localhost:8000/api/inspirations \
  -H "Content-Type: application/json" \
  -d '{"content":"写一篇关于Docker的文章","tags":["Docker","容器化"]}'

# 列出文章
curl http://localhost:8000/api/articles

# 获取文章详情
curl http://localhost:8000/api/articles/{article_id}

# 导出文章
curl http://localhost:8000/api/articles/{article_id}/export -o article.md
```

## WebSocket协议

WebSocket用于实时推送内容生成进度和结果。

### 连接WebSocket

```javascript
// 生成唯一客户端ID
const clientId = `client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

// 连接WebSocket
const ws = new WebSocket(`ws://localhost:8000/api/ws/${clientId}`);

// 监听消息
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log('收到消息:', message);
};
```

### 消息类型

WebSocket支持以下消息类型：

#### 1. 进度更新 (PROGRESS)

```json
{
  "type": "progress",
  "data": {
    "stage": "正在生成第1章节...",
    "percentage": 33.3,
    "estimated_remaining": 120.5
  }
}
```

#### 2. 内容更新 (CONTENT)

```json
{
  "type": "content",
  "data": {
    "section_title": "引言",
    "content": "这是生成的内容..."
  }
}
```

#### 3. 错误消息 (ERROR)

```json
{
  "type": "error",
  "data": {
    "error_type": "AIProviderError",
    "message": "AI服务暂时不可用",
    "suggestion": "请稍后重试"
  }
}
```

#### 4. 完成通知 (COMPLETE)

```json
{
  "type": "complete",
  "data": {}
}
```

#### 5. 心跳检测 (PING/PONG)

```json
// 服务器发送PING
{
  "type": "ping",
  "data": {}
}

// 客户端响应PONG
{
  "type": "pong",
  "data": {}
}
```

### WebSocket使用示例

```javascript
// 完整的WebSocket客户端示例
class ContentWorkflowClient {
  constructor() {
    this.clientId = `client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    this.ws = null;
  }

  connect() {
    this.ws = new WebSocket(`ws://localhost:8000/api/ws/${this.clientId}`);
    
    this.ws.onopen = () => {
      console.log('WebSocket已连接');
    };
    
    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.handleMessage(message);
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket错误:', error);
    };
    
    this.ws.onclose = () => {
      console.log('WebSocket已断开');
    };
  }

  handleMessage(message) {
    switch (message.type) {
      case 'progress':
        console.log(`进度: ${message.data.stage} - ${message.data.percentage}%`);
        break;
      case 'content':
        console.log(`新内容: ${message.data.section_title}`);
        console.log(message.data.content);
        break;
      case 'error':
        console.error(`错误: ${message.data.message}`);
        break;
      case 'complete':
        console.log('生成完成！');
        break;
      case 'ping':
        // 响应心跳
        this.ws.send(JSON.stringify({ type: 'pong', data: {} }));
        break;
    }
  }

  async generateContent(articleId) {
    // 发起生成内容请求，带上client_id
    const response = await fetch(
      `http://localhost:8000/api/articles/${articleId}/generate-content?client_id=${this.clientId}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ section_titles: null })
      }
    );
    return response.json();
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
    }
  }
}

// 使用示例
const client = new ContentWorkflowClient();
client.connect();

// 等待连接建立后生成内容
setTimeout(() => {
  client.generateContent('your-article-id');
}, 1000);
```

### WebSocket特性

- ✅ **自动重连**: 连接断开时自动尝试重连
- ✅ **心跳检测**: 每30秒发送心跳保持连接
- ✅ **优雅降级**: WebSocket失败时API仍可正常工作
- ✅ **多客户端支持**: 每个客户端独立的消息通道

## 使用CLI命令

### 1. 添加灵感

```bash
python -m src.cli add-inspiration "写一篇关于Python异步编程的文章" -t Python -t 异步编程
```

### 2. 列出灵感

```bash
# 列出所有灵感
python -m src.cli list-inspirations

# 按标签筛选
python -m src.cli list-inspirations -t Python
```

### 3. 生成大纲

```bash
python -m src.cli generate-outline <inspiration-id> "Python异步编程完全指南"
```

### 4. 生成内容

```bash
# 生成所有章节
python -m src.cli generate-content <article-id>

# 生成指定章节
python -m src.cli generate-content <article-id> -s "引言" -s "核心概念"
```

### 5. 优化内容

```bash
# 通用优化
python -m src.cli optimize <article-id>

# 指定优化类型
python -m src.cli optimize <article-id> -t grammar
python -m src.cli optimize <article-id> -t style
python -m src.cli optimize <article-id> -t readability
```

### 6. 管理状态

```bash
# 更新状态
python -m src.cli update-status <article-id> review
python -m src.cli update-status <article-id> published

# 列出文章
python -m src.cli list-articles
python -m src.cli list-articles -s draft
```

### 7. 导出文章

```bash
python -m src.cli export <article-id> output.md
```

## 完整工作流示例

```bash
# 1. 添加灵感
python -m src.cli add-inspiration "写一篇关于Docker容器化的文章" -t Docker -t 容器化
# 输出: Inspiration ID: abc-123

# 2. 生成大纲
python -m src.cli generate-outline abc-123 "Docker容器化实战指南"
# 输出: Article ID: xyz-456

# 3. 生成内容
python -m src.cli generate-content xyz-456

# 4. 优化内容
python -m src.cli optimize xyz-456

# 5. 更新状态
python -m src.cli update-status xyz-456 review
python -m src.cli update-status xyz-456 published

# 6. 导出文章
python -m src.cli export xyz-456 docker-guide.md
```

## 运行测试

```bash
# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试
python -m pytest tests/test_models.py -v
python -m pytest tests/test_storage.py -v
python -m pytest tests/test_integration.py -v

# 生成覆盖率报告
python -m pytest --cov=src --cov-report=html
```

## 使用真实AI Provider

### 使用Claude

1. 获取API密钥：https://console.anthropic.com/
2. 配置 `.env`:
   ```
   AI_PROVIDER=claude
   ANTHROPIC_API_KEY=your_key_here
   ```
3. 重启Web服务器或运行CLI命令

### 使用OpenAI

1. 获取API密钥：https://platform.openai.com/
2. 配置 `.env`:
   ```
   AI_PROVIDER=openai
   OPENAI_API_KEY=your_key_here
   ```
3. 重启Web服务器或运行CLI命令

### 使用阿里云千问

1. 获取API密钥：https://help.aliyun.com/zh/model-studio/get-api-key
2. 配置 `.env`:
   ```
   AI_PROVIDER=qwen
   DASHSCOPE_API_KEY=your_key_here
   QWEN_MODEL=qwen-plus
   ```
3. 重启Web服务器或运行CLI命令
4. 查看详细文档：[QWEN_GUIDE.md](QWEN_GUIDE.md)

## 故障排除

### Web服务器无法启动

**问题**: `ModuleNotFoundError: No module named 'uvicorn'`

**解决方案**:
```bash
pip install uvicorn
# 或安装完整依赖
pip install -r requirements.txt
```

**问题**: `Address already in use`

**解决方案**:
```bash
# 更改端口号
# 在 .env 文件中设置:
WEB_PORT=8001
```

### WebSocket连接失败

**问题**: WebSocket无法连接

**解决方案**:
1. 检查CORS配置是否包含你的前端地址
2. 确认防火墙没有阻止WebSocket连接
3. 查看浏览器控制台的错误信息
4. 系统会自动降级到轮询模式，功能仍可正常使用

### API调用失败

**问题**: API返回500错误

**解决方案**:
1. 检查 `.env` 文件中的API密钥是否正确
2. 确认AI_PROVIDER设置正确
3. 查看服务器日志: `LOG_LEVEL=DEBUG python -m src.web.server`
4. 检查网络连接和API配额

### 数据文件损坏

**问题**: 无法加载文章或灵感

**解决方案**:
```bash
# 备份数据
cp -r data data_backup

# 检查JSON文件格式
python -c "import json; json.load(open('data/articles.json'))"

# 如果文件损坏，从备份恢复
cp -r data_backup/* data/
```

### 找不到模块

**问题**: `ModuleNotFoundError`

**解决方案**:
```bash
# 确保在项目根目录
cd ai-content-workflow

# 重新安装依赖
pip install -r requirements.txt

# 或使用开发模式安装
pip install -e ".[dev]"
```

## 下一步

- 查看 [README.md](README.md) 了解更多功能
- 访问 `http://localhost:8000/api/docs` 查看完整API文档
- 查看 [设计文档](.kiro/specs/web-ui-enhancements/design.md) 了解Web界面架构
- 查看 [需求文档](.kiro/specs/web-ui-enhancements/requirements.md) 了解详细需求
- 贡献代码或报告问题

## 数据存储

所有数据存储在 `DATA_DIR` 指定的目录中：

```
data/
├── inspirations.json  # 所有灵感
└── articles.json      # 所有文章
```

数据格式为JSON，可以直接查看和编辑。Web界面和CLI共享相同的数据存储。

## 支持

如有问题，请：
1. 查看本文档和API文档
2. 检查服务器日志（设置 `LOG_LEVEL=DEBUG`）
3. 运行测试确认系统正常: `pytest tests/ -v`
4. 提交Issue

祝你创作愉快！🎉
