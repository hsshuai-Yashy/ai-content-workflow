# 阿里云千问大模型使用指南

本指南介绍如何在AI内容创作工作流系统中使用阿里云千问大模型。

## 简介

千问是阿里云推出的大语言模型，支持多种模型规格：
- **qwen-plus**: 平衡性能和成本
- **qwen-turbo**: 快速响应
- **qwen-max**: 最强性能
- **qwen3-coder-plus**: 代码专用模型

系统通过OpenAI兼容接口调用千问，配置简单，使用方便。

## 获取API密钥

1. 访问阿里云百炼平台：https://help.aliyun.com/zh/model-studio/get-api-key
2. 登录阿里云账号
3. 创建API Key
4. 复制API Key（格式：sk-xxx）

## 配置方法

### 方法1: 使用环境变量

```bash
# 设置环境变量
export AI_PROVIDER=qwen
export DASHSCOPE_API_KEY=sk-your-api-key-here
export QWEN_MODEL=qwen-plus  # 可选，默认qwen-plus

# 如果使用新加坡地域
export QWEN_BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1
```

### 方法2: 使用.env文件

创建或编辑 `.env` 文件：

```bash
# AI Provider配置
AI_PROVIDER=qwen

# 千问API配置
DASHSCOPE_API_KEY=sk-your-api-key-here
QWEN_MODEL=qwen-plus

# 地域配置（可选）
# 北京地域（默认）
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
# 新加坡地域
# QWEN_BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1

# 数据存储目录
DATA_DIR=./data
```

## 模型选择

根据需求选择合适的模型：

### qwen-plus（推荐）
- **特点**: 性能和成本平衡
- **适用**: 日常内容创作
- **配置**: `QWEN_MODEL=qwen-plus`

### qwen-turbo
- **特点**: 响应速度快
- **适用**: 快速生成草稿
- **配置**: `QWEN_MODEL=qwen-turbo`

### qwen-max
- **特点**: 最强性能
- **适用**: 高质量内容创作
- **配置**: `QWEN_MODEL=qwen-max`

### qwen3-coder-plus
- **特点**: 代码生成专用
- **适用**: 技术文档、代码教程
- **配置**: `QWEN_MODEL=qwen3-coder-plus`

## 使用示例

### 示例1: 基础使用

```bash
# 1. 配置千问
export AI_PROVIDER=qwen
export DASHSCOPE_API_KEY=sk-your-key

# 2. 添加灵感
python -m src.cli add-inspiration "写一篇关于Python异步编程的文章" -t Python

# 3. 生成大纲（使用千问）
python -m src.cli generate-outline <inspiration-id> "Python异步编程指南"

# 4. 生成内容（使用千问）
python -m src.cli generate-content <article-id>

# 5. 优化内容（使用千问）
python -m src.cli optimize <article-id>
```

### 示例2: 使用不同模型

```bash
# 使用qwen-turbo快速生成
export QWEN_MODEL=qwen-turbo
python -m src.cli generate-content <article-id>

# 使用qwen-max生成高质量内容
export QWEN_MODEL=qwen-max
python -m src.cli generate-content <article-id>

# 使用代码专用模型
export QWEN_MODEL=qwen3-coder-plus
python -m src.cli generate-content <article-id>
```

### 示例3: Python API使用

```python
from src.workflow import WorkflowManager
from src.storage import JSONStorage
from src.ai_provider import QwenProvider
import os

# 初始化千问Provider
api_key = os.getenv("DASHSCOPE_API_KEY")
ai_provider = QwenProvider(
    api_key=api_key,
    model="qwen-plus",  # 或 qwen-turbo, qwen-max
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

# 初始化工作流管理器
storage = JSONStorage("./data")
manager = WorkflowManager(storage, ai_provider)

# 创建灵感
inspiration = manager.create_inspiration(
    "写一篇关于Docker的文章",
    ["Docker", "容器化"]
)

# 生成大纲（使用千问）
article = manager.generate_outline(
    inspiration.id,
    "Docker容器化实战"
)

# 生成内容（使用千问）
article = manager.generate_content(article.id)

# 优化内容（使用千问）
article = manager.optimize_content(article.id, "general")

print(f"文章已完成: {article.title}")
```

### 示例4: 切换不同Provider

```python
from src.ai_provider import QwenProvider, ClaudeProvider, OpenAIProvider

# 使用千问
qwen_provider = QwenProvider(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    model="qwen-plus"
)

# 使用Claude
claude_provider = ClaudeProvider(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

# 使用OpenAI
openai_provider = OpenAIProvider(
    api_key=os.getenv("OPENAI_API_KEY")
)

# 可以根据需要切换
manager = WorkflowManager(storage, qwen_provider)
```

## 地域选择

### 北京地域（默认）
```bash
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
```
- **优点**: 国内访问速度快
- **适用**: 中国大陆用户

### 新加坡地域
```bash
QWEN_BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1
```
- **优点**: 国际访问
- **适用**: 海外用户

## 成本优化建议

1. **选择合适的模型**
   - 日常使用：qwen-plus
   - 快速草稿：qwen-turbo
   - 重要内容：qwen-max

2. **分阶段生成**
   ```bash
   # 先用turbo生成草稿
   export QWEN_MODEL=qwen-turbo
   python -m src.cli generate-content <id>
   
   # 再用max优化
   export QWEN_MODEL=qwen-max
   python -m src.cli optimize <id>
   ```

3. **使用Mock Provider测试**
   ```bash
   # 开发测试时使用Mock
   export AI_PROVIDER=mock
   python -m src.cli generate-content <id>
   
   # 正式使用时切换到千问
   export AI_PROVIDER=qwen
   ```

## 常见问题

### Q1: API调用失败

**问题**: 提示API Key错误

**解决**:
```bash
# 检查API Key是否正确
echo $DASHSCOPE_API_KEY

# 确认AI_PROVIDER设置
echo $AI_PROVIDER

# 重新设置
export AI_PROVIDER=qwen
export DASHSCOPE_API_KEY=sk-your-correct-key
```

### Q2: 地域访问问题

**问题**: 连接超时

**解决**:
```bash
# 国内用户使用北京地域
export QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

# 海外用户使用新加坡地域
export QWEN_BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1
```

### Q3: 模型不存在

**问题**: 提示模型名称错误

**解决**:
```bash
# 检查模型名称
echo $QWEN_MODEL

# 使用正确的模型名称
export QWEN_MODEL=qwen-plus  # 或 qwen-turbo, qwen-max
```

### Q4: 如何查看API使用情况

访问阿里云控制台查看：
- API调用次数
- Token使用量
- 费用统计

## 性能对比

| 模型 | 响应速度 | 内容质量 | 成本 | 推荐场景 |
|------|---------|---------|------|---------|
| qwen-turbo | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 💰 | 快速草稿 |
| qwen-plus | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 💰💰 | 日常创作 |
| qwen-max | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 💰💰💰 | 高质量内容 |
| qwen3-coder-plus | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 💰💰 | 代码文档 |

## 最佳实践

1. **开发阶段**: 使用Mock Provider测试
2. **草稿阶段**: 使用qwen-turbo快速生成
3. **优化阶段**: 使用qwen-plus或qwen-max优化
4. **代码文档**: 使用qwen3-coder-plus

## 技术支持

- 阿里云文档：https://help.aliyun.com/zh/model-studio/
- API参考：https://help.aliyun.com/zh/model-studio/developer-reference/
- 问题反馈：提交Issue到项目仓库

## 更多资源

- [README.md](README.md) - 项目介绍
- [QUICKSTART.md](QUICKSTART.md) - 快速开始
- [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) - 使用示例

---

**祝你使用愉快！** 🎉
