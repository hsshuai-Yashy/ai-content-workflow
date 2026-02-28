"""数据模型单元测试"""

import pytest
from datetime import datetime
from src.models import (
    Inspiration, OutlineSection, Outline, Content, Article, ArticleStatus
)


class TestInspiration:
    """Inspiration模型测试"""
    
    def test_to_dict_from_dict_roundtrip(self):
        """测试to_dict和from_dict的往返转换"""
        inspiration = Inspiration(
            id="test-123",
            content="测试灵感内容",
            tags=["Python", "AI"],
            created_at=datetime(2024, 1, 1, 12, 0, 0)
        )
        
        data = inspiration.to_dict()
        restored = Inspiration.from_dict(data)
        
        assert restored.id == inspiration.id
        assert restored.content == inspiration.content
        assert restored.tags == inspiration.tags
        assert restored.created_at == inspiration.created_at
    
    def test_empty_tags(self):
        """测试空标签列表"""
        inspiration = Inspiration(
            id="test-456",
            content="无标签灵感",
            tags=[],
            created_at=datetime.now()
        )
        
        data = inspiration.to_dict()
        restored = Inspiration.from_dict(data)
        
        assert restored.tags == []


class TestOutlineSection:
    """OutlineSection模型测试"""
    
    def test_to_dict_from_dict_roundtrip(self):
        """测试to_dict和from_dict的往返转换"""
        section = OutlineSection(
            title="引言",
            subsections=["背景介绍", "目标读者"]
        )
        
        data = section.to_dict()
        restored = OutlineSection.from_dict(data)
        
        assert restored.title == section.title
        assert restored.subsections == section.subsections
    
    def test_empty_subsections(self):
        """测试空子章节"""
        section = OutlineSection(title="结论")
        
        data = section.to_dict()
        restored = OutlineSection.from_dict(data)
        
        assert restored.subsections == []


class TestOutline:
    """Outline模型测试"""
    
    def test_to_markdown(self):
        """测试Markdown格式转换"""
        outline = Outline(sections=[
            OutlineSection(title="引言", subsections=["背景", "目标"]),
            OutlineSection(title="正文", subsections=[])
        ])
        
        md = outline.to_markdown()
        
        assert "## 1. 引言" in md
        assert "- 背景" in md
        assert "- 目标" in md
        assert "## 2. 正文" in md
    
    def test_from_markdown(self):
        """测试从Markdown解析"""
        md = """
## 1. 引言
- 背景介绍
- 目标读者

## 2. 核心内容
- 概念解释
- 代码示例

## 3. 总结
"""
        outline = Outline.from_markdown(md)
        
        assert len(outline.sections) == 3
        assert outline.sections[0].title == "引言"
        assert len(outline.sections[0].subsections) == 2
        assert outline.sections[1].title == "核心内容"
        assert outline.sections[2].title == "总结"
    
    def test_markdown_roundtrip(self):
        """测试Markdown往返转换"""
        original = Outline(sections=[
            OutlineSection(title="第一章", subsections=["1.1", "1.2"]),
            OutlineSection(title="第二章", subsections=[])
        ])
        
        md = original.to_markdown()
        restored = Outline.from_markdown(md)
        
        assert len(restored.sections) == len(original.sections)
        assert restored.sections[0].title == original.sections[0].title
        assert restored.sections[0].subsections == original.sections[0].subsections
    
    def test_to_dict_from_dict_roundtrip(self):
        """测试to_dict和from_dict的往返转换"""
        outline = Outline(sections=[
            OutlineSection(title="章节1", subsections=["小节1", "小节2"])
        ])
        
        data = outline.to_dict()
        restored = Outline.from_dict(data)
        
        assert len(restored.sections) == 1
        assert restored.sections[0].title == "章节1"
        assert restored.sections[0].subsections == ["小节1", "小节2"]


class TestContent:
    """Content模型测试"""
    
    def test_to_markdown(self):
        """测试Markdown格式转换"""
        content = Content(sections={
            "引言": "这是引言内容",
            "正文": "这是正文内容"
        })
        
        md = content.to_markdown()
        
        assert "## 引言" in md
        assert "这是引言内容" in md
        assert "## 正文" in md
        assert "这是正文内容" in md
    
    def test_get_full_text(self):
        """测试获取完整文本"""
        content = Content(sections={
            "第一部分": "内容1",
            "第二部分": "内容2"
        })
        
        full_text = content.get_full_text()
        
        assert "内容1" in full_text
        assert "内容2" in full_text
    
    def test_to_dict_from_dict_roundtrip(self):
        """测试to_dict和from_dict的往返转换"""
        content = Content(
            sections={"章节1": "内容1", "章节2": "内容2"},
            format="markdown"
        )
        
        data = content.to_dict()
        restored = Content.from_dict(data)
        
        assert restored.sections == content.sections
        assert restored.format == content.format


class TestArticle:
    """Article模型测试"""
    
    def test_to_dict_from_dict_roundtrip(self):
        """测试to_dict和from_dict的往返转换"""
        outline = Outline(sections=[
            OutlineSection(title="引言", subsections=[])
        ])
        content = Content(sections={"引言": "引言内容"})
        
        article = Article(
            id="article-123",
            title="测试文章",
            inspiration_id="insp-456",
            outline=outline,
            content=content,
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime(2024, 1, 1, 12, 0, 0),
            published_at=None
        )
        
        data = article.to_dict()
        restored = Article.from_dict(data)
        
        assert restored.id == article.id
        assert restored.title == article.title
        assert restored.inspiration_id == article.inspiration_id
        assert restored.status == article.status
        assert restored.created_at == article.created_at
        assert restored.published_at == article.published_at
        assert len(restored.outline.sections) == 1
        assert restored.content.sections == content.sections
    
    def test_article_without_outline_and_content(self):
        """测试没有大纲和内容的文章"""
        article = Article(
            id="article-789",
            title="空文章",
            inspiration_id="insp-123",
            outline=None,
            content=None,
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now()
        )
        
        data = article.to_dict()
        restored = Article.from_dict(data)
        
        assert restored.outline is None
        assert restored.content is None
        assert restored.content_versions == []
    
    def test_article_with_published_status(self):
        """测试已发布状态的文章"""
        article = Article(
            id="article-pub",
            title="已发布文章",
            inspiration_id="insp-pub",
            outline=None,
            content=None,
            content_versions=[],
            status=ArticleStatus.PUBLISHED,
            created_at=datetime(2024, 1, 1),
            published_at=datetime(2024, 1, 15)
        )
        
        data = article.to_dict()
        restored = Article.from_dict(data)
        
        assert restored.status == ArticleStatus.PUBLISHED
        assert restored.published_at is not None
    
    def test_article_with_content_versions(self):
        """测试包含内容版本历史的文章"""
        v1 = Content(sections={"章节1": "版本1内容"})
        v2 = Content(sections={"章节1": "版本2内容"})
        current = Content(sections={"章节1": "当前版本内容"})
        
        article = Article(
            id="article-versions",
            title="多版本文章",
            inspiration_id="insp-v",
            outline=None,
            content=current,
            content_versions=[v1, v2],
            status=ArticleStatus.REVIEW,
            created_at=datetime.now()
        )
        
        data = article.to_dict()
        restored = Article.from_dict(data)
        
        assert len(restored.content_versions) == 2
        assert restored.content_versions[0].sections == v1.sections
        assert restored.content_versions[1].sections == v2.sections
        assert restored.content.sections == current.sections


class TestArticleStatus:
    """ArticleStatus枚举测试"""
    
    def test_status_values(self):
        """测试状态值"""
        assert ArticleStatus.DRAFT.value == "draft"
        assert ArticleStatus.REVIEW.value == "review"
        assert ArticleStatus.PUBLISHED.value == "published"
    
    def test_status_from_string(self):
        """测试从字符串创建状态"""
        status = ArticleStatus("draft")
        assert status == ArticleStatus.DRAFT
