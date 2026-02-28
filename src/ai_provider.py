"""AI Provider层实现"""

from abc import ABC, abstractmethod
from typing import Optional
import time

from src.models import Outline
from src.exceptions import AIProviderError, NetworkError
from src.resilience import retry_on_transient_error
from src.logging_config import get_logger

logger = get_logger(__name__)


class AIProviderInterface(ABC):
    """AI Provider接口抽象类"""
    
    @abstractmethod
    def generate_outline(self, inspiration: str) -> str:
        """生成文章大纲（Markdown格式）
        
        Args:
            inspiration: 灵感内容
            
        Returns:
            Markdown格式的大纲
        """
        pass
    
    @abstractmethod
    def generate_section_content(
        self,
        section_title: str,
        outline: Outline,
        previous_content: str = ""
    ) -> str:
        """生成章节内容
        
        Args:
            section_title: 章节标题
            outline: 完整大纲
            previous_content: 之前已生成的内容（用于保持连贯性）
            
        Returns:
            章节内容
        """
        pass
    
    @abstractmethod
    def optimize_content(
        self,
        content: str,
        optimization_type: str = "general"
    ) -> str:
        """优化内容
        
        Args:
            content: 原始内容
            optimization_type: 优化类型（general, grammar, style, readability）
            
        Returns:
            优化后的内容
        """
        pass


class ClaudeProvider(AIProviderInterface):
    """Claude AI Provider实现"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        """初始化Claude Provider
        
        Args:
            api_key: Anthropic API密钥
            model: 模型名称
        """
        self.api_key = api_key
        self.model = model
        
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
        except ImportError:
            raise AIProviderError(
                "anthropic package not installed. Install with: pip install anthropic"
            )
        except Exception as e:
            raise AIProviderError(f"Failed to initialize Claude client: {e}", e)
    
    @retry_on_transient_error
    def _call_api(self, prompt: str, max_retries: int = 3) -> str:
        """调用Claude API（带重试逻辑）
        
        Args:
            prompt: 提示词
            max_retries: 最大重试次数（已弃用，使用retry_on_transient_error装饰器）
            
        Returns:
            API响应内容
        """
        start_time = time.time()
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            result = response.content[0].text
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "ai_provider_call_success",
                operation="claude_api_call",
                model=self.model,
                duration_ms=round(duration_ms, 2),
                prompt_length=len(prompt),
                response_length=len(result)
            )
            return result
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "ai_provider_call_failed",
                operation="claude_api_call",
                model=self.model,
                duration_ms=round(duration_ms, 2),
                prompt_length=len(prompt),
                error=str(e),
                exc_info=True
            )
            # Wrap network-related errors as NetworkError for retry
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                raise NetworkError(f"Claude API network error: {e}")
            raise AIProviderError(f"Claude API call failed: {e}", e)
    
    def generate_outline(self, inspiration: str) -> str:
        """生成文章大纲"""
        prompt = f"""基于以下灵感，生成一篇技术文章的详细大纲。

灵感内容：
{inspiration}

要求：
1. 大纲要结构清晰，层次分明
2. 使用Markdown格式，章节用 ## 标记
3. 每个章节下可以有子要点，用 - 标记
4. 大纲应该包含3-5个主要章节
5. 适合技术内容创作

请直接输出Markdown格式的大纲，不要有其他说明文字。"""
        
        return self._call_api(prompt)
    
    def generate_section_content(
        self,
        section_title: str,
        outline: Outline,
        previous_content: str = ""
    ) -> str:
        """生成章节内容"""
        outline_md = outline.to_markdown()
        
        context_info = ""
        if previous_content:
            context_info = f"""

已生成的前文内容（用于保持连贯性）：
{previous_content[:1000]}...  # 只传递前1000字符作为上下文
"""
        
        prompt = f"""你正在撰写一篇技术文章，完整大纲如下：

{outline_md}

现在请撰写「{section_title}」这一章节的完整内容。{context_info}

要求：
1. 内容要充实、专业，有具体例子
2. 如果涉及代码，请提供完整可运行的代码示例
3. 保持技术准确性，但要易于理解
4. 使用Markdown格式
5. 内容应该与前文自然衔接，保持连贯性
6. 字数在500-1000字之间

请直接输出章节内容，不要包含章节标题（标题会自动添加）。"""
        
        return self._call_api(prompt)
    
    def optimize_content(
        self,
        content: str,
        optimization_type: str = "general"
    ) -> str:
        """优化内容"""
        optimization_instructions = {
            "general": "全面优化内容，提高可读性和专业性",
            "grammar": "修正语法错误和拼写错误",
            "style": "改进写作风格，使其更加流畅自然",
            "readability": "增强可读性，简化复杂表达"
        }
        
        instruction = optimization_instructions.get(
            optimization_type,
            optimization_instructions["general"]
        )
        
        prompt = f"""请对以下内容进行优化。

优化目标：{instruction}

原始内容：
{content}

要求：
1. 保持原有的技术准确性和核心观点
2. 保持Markdown格式
3. 不要改变内容的整体结构
4. 优化后的内容应该更加专业、流畅
5. 如果有代码，保持代码不变

请直接输出优化后的内容。"""
        
        return self._call_api(prompt)


class OpenAIProvider(AIProviderInterface):
    """OpenAI Provider实现"""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        """初始化OpenAI Provider
        
        Args:
            api_key: OpenAI API密钥
            model: 模型名称
        """
        self.api_key = api_key
        self.model = model
        
        try:
            import openai
            self.client = openai.OpenAI(api_key=api_key)
        except ImportError:
            raise AIProviderError(
                "openai package not installed. Install with: pip install openai"
            )
        except Exception as e:
            raise AIProviderError(f"Failed to initialize OpenAI client: {e}", e)
    
    @retry_on_transient_error
    def _call_api(self, prompt: str, max_retries: int = 3) -> str:
        """调用OpenAI API（带重试逻辑）
        
        Args:
            prompt: 提示词
            max_retries: 最大重试次数（已弃用，使用retry_on_transient_error装饰器）
            
        Returns:
            API响应内容
        """
        start_time = time.time()
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4096
            )
            result = response.choices[0].message.content
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "ai_provider_call_success",
                operation="openai_api_call",
                model=self.model,
                duration_ms=round(duration_ms, 2),
                prompt_length=len(prompt),
                response_length=len(result)
            )
            return result
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "ai_provider_call_failed",
                operation="openai_api_call",
                model=self.model,
                duration_ms=round(duration_ms, 2),
                prompt_length=len(prompt),
                error=str(e),
                exc_info=True
            )
            # Wrap network-related errors as NetworkError for retry
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                raise NetworkError(f"OpenAI API network error: {e}")
            raise AIProviderError(f"OpenAI API call failed: {e}", e)
    
    def generate_outline(self, inspiration: str) -> str:
        """生成文章大纲"""
        prompt = f"""基于以下灵感，生成一篇技术文章的详细大纲。

灵感内容：
{inspiration}

要求：
1. 大纲要结构清晰，层次分明
2. 使用Markdown格式，章节用 ## 标记
3. 每个章节下可以有子要点，用 - 标记
4. 大纲应该包含3-5个主要章节
5. 适合技术内容创作

请直接输出Markdown格式的大纲，不要有其他说明文字。"""
        
        return self._call_api(prompt)
    
    def generate_section_content(
        self,
        section_title: str,
        outline: Outline,
        previous_content: str = ""
    ) -> str:
        """生成章节内容"""
        outline_md = outline.to_markdown()
        
        context_info = ""
        if previous_content:
            context_info = f"""

已生成的前文内容（用于保持连贯性）：
{previous_content[:1000]}...
"""
        
        prompt = f"""你正在撰写一篇技术文章，完整大纲如下：

{outline_md}

现在请撰写「{section_title}」这一章节的完整内容。{context_info}

要求：
1. 内容要充实、专业，有具体例子
2. 如果涉及代码，请提供完整可运行的代码示例
3. 保持技术准确性，但要易于理解
4. 使用Markdown格式
5. 内容应该与前文自然衔接，保持连贯性
6. 字数在500-1000字之间

请直接输出章节内容，不要包含章节标题（标题会自动添加）。"""
        
        return self._call_api(prompt)
    
    def optimize_content(
        self,
        content: str,
        optimization_type: str = "general"
    ) -> str:
        """优化内容"""
        optimization_instructions = {
            "general": "全面优化内容，提高可读性和专业性",
            "grammar": "修正语法错误和拼写错误",
            "style": "改进写作风格，使其更加流畅自然",
            "readability": "增强可读性，简化复杂表达"
        }
        
        instruction = optimization_instructions.get(
            optimization_type,
            optimization_instructions["general"]
        )
        
        prompt = f"""请对以下内容进行优化。

优化目标：{instruction}

原始内容：
{content}

要求：
1. 保持原有的技术准确性和核心观点
2. 保持Markdown格式
3. 不要改变内容的整体结构
4. 优化后的内容应该更加专业、流畅
5. 如果有代码，保持代码不变

请直接输出优化后的内容。"""
        
        return self._call_api(prompt)


class QwenProvider(AIProviderInterface):
    """阿里云千问 AI Provider实现（兼容OpenAI API）"""
    
    def __init__(self, api_key: str, model: str = "qwen-plus", base_url: str = None):
        """初始化千问 Provider
        
        Args:
            api_key: 阿里云百炼API密钥
            model: 模型名称（qwen-plus, qwen-turbo, qwen-max等）
            base_url: API地址（默认北京地域）
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url or "https://dashscope.aliyuncs.com/compatible-mode/v1"
        
        try:
            import openai
            self.client = openai.OpenAI(
                api_key=api_key,
                base_url=self.base_url
            )
        except ImportError:
            raise AIProviderError(
                "openai package not installed. Install with: pip install openai"
            )
        except Exception as e:
            raise AIProviderError(f"Failed to initialize Qwen client: {e}", e)
    
    @retry_on_transient_error
    def _call_api(self, prompt: str, max_retries: int = 3) -> str:
        """调用千问API（带重试逻辑）
        
        Args:
            prompt: 提示词
            max_retries: 最大重试次数（已弃用，使用retry_on_transient_error装饰器）
            
        Returns:
            API响应内容
        """
        start_time = time.time()
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的技术内容创作助手。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4096
            )
            result = response.choices[0].message.content
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "ai_provider_call_success",
                operation="qwen_api_call",
                model=self.model,
                duration_ms=round(duration_ms, 2),
                prompt_length=len(prompt),
                response_length=len(result)
            )
            return result
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "ai_provider_call_failed",
                operation="qwen_api_call",
                model=self.model,
                duration_ms=round(duration_ms, 2),
                prompt_length=len(prompt),
                error=str(e),
                exc_info=True
            )
            # Wrap network-related errors as NetworkError for retry
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                raise NetworkError(f"Qwen API network error: {e}")
            raise AIProviderError(f"Qwen API call failed: {e}", e)
    
    def generate_outline(self, inspiration: str) -> str:
        """生成文章大纲"""
        prompt = f"""基于以下灵感，生成一篇技术文章的详细大纲。

灵感内容：
{inspiration}

要求：
1. 大纲要结构清晰，层次分明
2. 使用Markdown格式，章节用 ## 标记
3. 每个章节下可以有子要点，用 - 标记
4. 大纲应该包含3-5个主要章节
5. 适合技术内容创作

请直接输出Markdown格式的大纲，不要有其他说明文字。"""
        
        return self._call_api(prompt)
    
    def generate_section_content(
        self,
        section_title: str,
        outline: Outline,
        previous_content: str = ""
    ) -> str:
        """生成章节内容"""
        outline_md = outline.to_markdown()
        
        context_info = ""
        if previous_content:
            context_info = f"""

已生成的前文内容（用于保持连贯性）：
{previous_content[:1000]}...
"""
        
        prompt = f"""你正在撰写一篇技术文章，完整大纲如下：

{outline_md}

现在请撰写「{section_title}」这一章节的完整内容。{context_info}

要求：
1. 内容要充实、专业，有具体例子
2. 如果涉及代码，请提供完整可运行的代码示例
3. 保持技术准确性，但要易于理解
4. 使用Markdown格式
5. 内容应该与前文自然衔接，保持连贯性
6. 字数在500-1000字之间

请直接输出章节内容，不要包含章节标题（标题会自动添加）。"""
        
        return self._call_api(prompt)
    
    def optimize_content(
        self,
        content: str,
        optimization_type: str = "general"
    ) -> str:
        """优化内容"""
        optimization_instructions = {
            "general": "全面优化内容，提高可读性和专业性",
            "grammar": "修正语法错误和拼写错误",
            "style": "改进写作风格，使其更加流畅自然",
            "readability": "增强可读性，简化复杂表达"
        }
        
        instruction = optimization_instructions.get(
            optimization_type,
            optimization_instructions["general"]
        )
        
        prompt = f"""请对以下内容进行优化。

优化目标：{instruction}

原始内容：
{content}

要求：
1. 保持原有的技术准确性和核心观点
2. 保持Markdown格式
3. 不要改变内容的整体结构
4. 优化后的内容应该更加专业、流畅
5. 如果有代码，保持代码不变

请直接输出优化后的内容。"""
        
        return self._call_api(prompt)


class MockAIProvider(AIProviderInterface):
    """Mock AI Provider用于测试"""
    
    def generate_outline(self, inspiration: str) -> str:
        """生成测试大纲"""
        return """## 引言
- 背景介绍
- 目标读者

## 核心概念
- 概念解释
- 应用场景

## 实践示例
- 代码示例
- 最佳实践

## 总结
- 要点回顾
- 延伸阅读"""
    
    def generate_section_content(
        self,
        section_title: str,
        outline: Outline,
        previous_content: str = ""
    ) -> str:
        """生成测试内容"""
        return f"这是「{section_title}」章节的测试内容。\n\n包含详细的说明和示例代码。"
    
    def optimize_content(
        self,
        content: str,
        optimization_type: str = "general"
    ) -> str:
        """优化测试内容"""
        return f"{content}\n\n[已优化 - {optimization_type}]"
