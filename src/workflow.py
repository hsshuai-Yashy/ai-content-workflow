"""工作流管理器"""

import uuid
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from src.models import (
    Inspiration, Article, Outline, Content,
    ArticleStatus, OutlineSection
)
from src.storage import StorageInterface
from src.ai_provider import AIProviderInterface
from src.exceptions import ValidationError, NotFoundError


class WorkflowManager:
    """工作流管理器 - 协调所有业务逻辑"""
    
    def __init__(
        self,
        storage: StorageInterface,
        ai_provider: AIProviderInterface
    ):
        """初始化工作流管理器
        
        Args:
            storage: 存储接口实例
            ai_provider: AI Provider接口实例
        """
        self.storage = storage
        self.ai_provider = ai_provider
    
    # ========== 灵感管理 ==========
    
    def create_inspiration(
        self,
        content: str,
        tags: List[str]
    ) -> Inspiration:
        """创建新灵感
        
        Args:
            content: 灵感内容
            tags: 标签列表
            
        Returns:
            创建的Inspiration对象
        """
        if not content or not content.strip():
            raise ValidationError("Invalid content: Content cannot be empty")
        
        inspiration = Inspiration(
            id=str(uuid.uuid4()),
            content=content.strip(),
            tags=tags,
            created_at=datetime.now()
        )
        
        self.storage.save_inspiration(inspiration)
        return inspiration
    
    def list_inspirations(
        self,
        tags: Optional[List[str]] = None
    ) -> List[Inspiration]:
        """列出灵感，支持标签筛选，按时间倒序
        
        Args:
            tags: 标签列表（可选）
            
        Returns:
            Inspiration列表
        """
        inspirations = self.storage.list_inspirations(tags)
        return sorted(inspirations, key=lambda x: x.created_at, reverse=True)
    
    # ========== 大纲生成 ==========
    
    def generate_outline(
        self,
        inspiration_id: str,
        title: str
    ) -> Article:
        """基于灵感生成大纲并创建文章
        
        Args:
            inspiration_id: 灵感ID
            title: 文章标题
            
        Returns:
            创建的Article对象
        """
        # 验证灵感存在
        inspiration = self.storage.load_inspiration(inspiration_id)
        if not inspiration:
            raise NotFoundError(f"Inspiration {inspiration_id} not found")
        
        # 调用AI生成大纲
        outline_md = self.ai_provider.generate_outline(inspiration.content)
        outline = Outline.from_markdown(outline_md)
        
        # 创建文章对象
        article = Article(
            id=str(uuid.uuid4()),
            title=title,
            inspiration_id=inspiration_id,
            outline=outline,
            content=None,
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        self.storage.save_article(article)
        return article
    
    # ========== 内容生成 ==========
    
    def generate_content(
        self,
        article_id: str,
        section_titles: Optional[List[str]] = None
    ) -> Article:
        """生成文章内容，支持指定章节
        
        Args:
            article_id: 文章ID
            section_titles: 要生成的章节标题列表（可选，默认生成所有）
            
        Returns:
            更新后的Article对象
        """
        # 加载文章
        article = self.storage.load_article(article_id)
        if not article:
            raise NotFoundError(f"Article {article_id} not found")
        
        if not article.outline:
            raise ValidationError(f"Invalid outline: Article {article_id} has no outline")
        
        # 确定要生成的章节
        sections_to_generate = section_titles or [
            s.title for s in article.outline.sections
        ]
        
        # 初始化或获取现有内容
        if article.content is None:
            article.content = Content(sections={})
        
        # 按顺序生成每个章节
        previous_content = ""
        for section in article.outline.sections:
            if section.title in sections_to_generate:
                # 生成章节内容
                section_content = self.ai_provider.generate_section_content(
                    section_title=section.title,
                    outline=article.outline,
                    previous_content=previous_content
                )
                
                article.content.sections[section.title] = section_content
                previous_content += f"\n\n## {section.title}\n\n{section_content}"
        
        # 保存更新后的文章
        self.storage.save_article(article)
        return article
    
    # ========== 内容优化 ==========
    
    def optimize_content(
        self,
        article_id: str,
        optimization_type: str = "general"
    ) -> Article:
        """优化文章内容，保留历史版本
        
        Args:
            article_id: 文章ID
            optimization_type: 优化类型
            
        Returns:
            更新后的Article对象
        """
        # 加载文章
        article = self.storage.load_article(article_id)
        if not article:
            raise NotFoundError(f"Article {article_id} not found")
        
        if not article.content:
            raise ValidationError(f"Invalid content: Article {article_id} has no content to optimize")
        
        # 保存当前版本到历史
        article.content_versions.append(article.content)
        
        # 优化每个章节
        optimized_sections = {}
        for title, content in article.content.sections.items():
            optimized = self.ai_provider.optimize_content(
                content,
                optimization_type
            )
            optimized_sections[title] = optimized
        
        # 创建新的优化版本
        article.content = Content(sections=optimized_sections)
        
        # 保存更新后的文章
        self.storage.save_article(article)
        return article
    
    # ========== 状态管理 ==========
    
    def update_article_status(
        self,
        article_id: str,
        new_status: ArticleStatus
    ) -> Article:
        """更新文章状态，验证状态转换
        
        Args:
            article_id: 文章ID
            new_status: 新状态
            
        Returns:
            更新后的Article对象
        """
        # 加载文章
        article = self.storage.load_article(article_id)
        if not article:
            raise NotFoundError(f"Article {article_id} not found")
        
        # 验证状态转换
        valid_transitions = {
            ArticleStatus.DRAFT: [ArticleStatus.REVIEW],
            ArticleStatus.REVIEW: [ArticleStatus.PUBLISHED, ArticleStatus.DRAFT],
            ArticleStatus.PUBLISHED: []  # 不允许从published转换
        }
        
        if new_status not in valid_transitions.get(article.status, []):
            raise ValidationError(
                f"Invalid status: Cannot transition from {article.status.value} to {new_status.value}"
            )
        
        # 更新状态
        article.status = new_status
        if new_status == ArticleStatus.PUBLISHED:
            article.published_at = datetime.now()
        
        # 保存更新后的文章
        self.storage.save_article(article)
        return article
    
    def list_articles(
        self,
        status: Optional[ArticleStatus] = None
    ) -> List[Article]:
        """列出文章，支持状态筛选
        
        Args:
            status: 文章状态（可选）
            
        Returns:
            Article列表
        """
        return self.storage.list_articles(status)
    
    # ========== 导出功能 ==========
    
    def export_article_markdown(
        self,
        article_id: str,
        output_path: str
    ) -> None:
        """导出文章为Markdown文件
        
        Args:
            article_id: 文章ID
            output_path: 输出文件路径
        """
        # 加载文章
        article = self.storage.load_article(article_id)
        if not article:
            raise NotFoundError(f"Article {article_id} not found")
        
        # 构建完整Markdown内容
        md_content = f"# {article.title}\n\n"
        
        if article.outline:
            md_content += "## 大纲\n\n"
            md_content += article.outline.to_markdown() + "\n\n"
        
        if article.content:
            md_content += "## 正文\n\n"
            md_content += article.content.to_markdown()
        
        # 写入文件
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(md_content, encoding='utf-8')
