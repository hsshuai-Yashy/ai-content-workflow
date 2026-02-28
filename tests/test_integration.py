"""集成测试 - 完整工作流"""

import pytest
import tempfile
import shutil
from pathlib import Path

from src.workflow import WorkflowManager
from src.storage import JSONStorage
from src.ai_provider import MockAIProvider
from src.models import ArticleStatus


@pytest.fixture
def workflow_manager():
    """创建测试用的WorkflowManager"""
    temp_dir = tempfile.mkdtemp()
    storage = JSONStorage(temp_dir)
    ai_provider = MockAIProvider()
    manager = WorkflowManager(storage, ai_provider)
    
    yield manager
    
    # 清理
    shutil.rmtree(temp_dir)


class TestCompleteWorkflow:
    """完整工作流集成测试"""
    
    def test_complete_workflow(self, workflow_manager):
        """测试完整的创作工作流：灵感→大纲→内容→优化→发布→导出"""
        
        # 1. 创建灵感
        inspiration = workflow_manager.create_inspiration(
            content="写一篇关于Python异步编程的技术文章",
            tags=["Python", "异步编程", "技术"]
        )
        assert inspiration.id is not None
        assert len(inspiration.tags) == 3
        
        # 2. 列出灵感
        inspirations = workflow_manager.list_inspirations()
        assert len(inspirations) == 1
        assert inspirations[0].id == inspiration.id
        
        # 3. 生成大纲
        article = workflow_manager.generate_outline(
            inspiration_id=inspiration.id,
            title="Python异步编程完全指南"
        )
        assert article.id is not None
        assert article.title == "Python异步编程完全指南"
        assert article.status == ArticleStatus.DRAFT
        assert article.outline is not None
        assert len(article.outline.sections) > 0
        
        # 4. 生成内容
        article = workflow_manager.generate_content(article.id)
        assert article.content is not None
        assert len(article.content.sections) > 0
        
        # 5. 优化内容
        article = workflow_manager.optimize_content(article.id, "general")
        assert len(article.content_versions) == 1  # 保留了原始版本
        
        # 6. 更新状态：draft → review
        article = workflow_manager.update_article_status(
            article.id,
            ArticleStatus.REVIEW
        )
        assert article.status == ArticleStatus.REVIEW
        
        # 7. 更新状态：review → published
        article = workflow_manager.update_article_status(
            article.id,
            ArticleStatus.PUBLISHED
        )
        assert article.status == ArticleStatus.PUBLISHED
        assert article.published_at is not None
        
        # 8. 列出已发布文章
        published_articles = workflow_manager.list_articles(
            status=ArticleStatus.PUBLISHED
        )
        assert len(published_articles) == 1
        assert published_articles[0].id == article.id
        
        # 9. 导出文章
        temp_dir = tempfile.mkdtemp()
        output_path = Path(temp_dir) / "article.md"
        workflow_manager.export_article_markdown(article.id, str(output_path))
        
        assert output_path.exists()
        content = output_path.read_text(encoding='utf-8')
        assert article.title in content
        assert "大纲" in content
        assert "正文" in content
        
        # 清理
        shutil.rmtree(temp_dir)
    
    def test_partial_content_generation(self, workflow_manager):
        """测试部分章节生成"""
        # 创建灵感和大纲
        inspiration = workflow_manager.create_inspiration(
            "测试文章", ["test"]
        )
        article = workflow_manager.generate_outline(
            inspiration.id, "测试标题"
        )
        
        # 只生成第一个章节
        first_section = article.outline.sections[0].title
        article = workflow_manager.generate_content(
            article.id,
            section_titles=[first_section]
        )
        
        assert len(article.content.sections) == 1
        assert first_section in article.content.sections
    
    def test_tag_filtering(self, workflow_manager):
        """测试标签筛选功能"""
        # 创建多个灵感
        workflow_manager.create_inspiration("Python文章", ["Python", "编程"])
        workflow_manager.create_inspiration("AI文章", ["AI", "机器学习"])
        workflow_manager.create_inspiration("Python AI文章", ["Python", "AI"])
        
        # 筛选Python标签
        python_inspirations = workflow_manager.list_inspirations(tags=["Python"])
        assert len(python_inspirations) == 2
        
        # 筛选AI标签
        ai_inspirations = workflow_manager.list_inspirations(tags=["AI"])
        assert len(ai_inspirations) == 2
    
    def test_status_transition_validation(self, workflow_manager):
        """测试状态转换验证"""
        from src.exceptions import ValidationError
        
        # 创建文章
        inspiration = workflow_manager.create_inspiration("测试", ["test"])
        article = workflow_manager.generate_outline(inspiration.id, "测试")
        
        # 尝试从draft直接到published（应该失败）
        with pytest.raises(ValidationError):
            workflow_manager.update_article_status(
                article.id,
                ArticleStatus.PUBLISHED
            )
        
        # 正确的转换：draft → review → published
        article = workflow_manager.update_article_status(
            article.id,
            ArticleStatus.REVIEW
        )
        assert article.status == ArticleStatus.REVIEW
        
        article = workflow_manager.update_article_status(
            article.id,
            ArticleStatus.PUBLISHED
        )
        assert article.status == ArticleStatus.PUBLISHED
        
        # 尝试从published转回draft（应该失败）
        with pytest.raises(ValidationError):
            workflow_manager.update_article_status(
                article.id,
                ArticleStatus.DRAFT
            )
    
    def test_content_version_history(self, workflow_manager):
        """测试内容版本历史"""
        # 创建文章并生成内容
        inspiration = workflow_manager.create_inspiration("测试", ["test"])
        article = workflow_manager.generate_outline(inspiration.id, "测试")
        article = workflow_manager.generate_content(article.id)
        
        # 第一次优化
        article = workflow_manager.optimize_content(article.id, "general")
        assert len(article.content_versions) == 1
        
        # 第二次优化
        article = workflow_manager.optimize_content(article.id, "grammar")
        assert len(article.content_versions) == 2
        
        # 第三次优化
        article = workflow_manager.optimize_content(article.id, "style")
        assert len(article.content_versions) == 3
