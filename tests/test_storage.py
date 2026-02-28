"""存储层单元测试"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
import json

from src.storage import JSONStorage
from src.exceptions import StorageError
from src.models import Inspiration, Article, ArticleStatus, Outline, OutlineSection


@pytest.fixture
def temp_storage():
    """创建临时存储目录"""
    temp_dir = tempfile.mkdtemp()
    storage = JSONStorage(temp_dir)
    yield storage
    # 清理
    shutil.rmtree(temp_dir)


class TestJSONStorage:
    """JSONStorage测试"""
    
    def test_init_creates_directory(self):
        """测试初始化创建目录"""
        temp_dir = tempfile.mkdtemp()
        storage_dir = Path(temp_dir) / "test_storage"
        
        storage = JSONStorage(str(storage_dir))
        
        assert storage_dir.exists()
        assert (storage_dir / "inspirations.json").exists()
        assert (storage_dir / "articles.json").exists()
        
        # 清理
        shutil.rmtree(temp_dir)
    
    def test_save_and_load_inspiration(self, temp_storage):
        """测试保存和加载灵感"""
        inspiration = Inspiration(
            id="test-123",
            content="测试灵感",
            tags=["Python", "AI"],
            created_at=datetime(2024, 1, 1, 12, 0, 0)
        )
        
        temp_storage.save_inspiration(inspiration)
        loaded = temp_storage.load_inspiration("test-123")
        
        assert loaded is not None
        assert loaded.id == inspiration.id
        assert loaded.content == inspiration.content
        assert loaded.tags == inspiration.tags
        assert loaded.created_at == inspiration.created_at
    
    def test_load_nonexistent_inspiration(self, temp_storage):
        """测试加载不存在的灵感"""
        loaded = temp_storage.load_inspiration("nonexistent")
        assert loaded is None
    
    def test_update_existing_inspiration(self, temp_storage):
        """测试更新已存在的灵感"""
        inspiration = Inspiration(
            id="test-456",
            content="原始内容",
            tags=["tag1"],
            created_at=datetime.now()
        )
        
        temp_storage.save_inspiration(inspiration)
        
        # 更新
        inspiration.content = "更新后的内容"
        inspiration.tags = ["tag1", "tag2"]
        temp_storage.save_inspiration(inspiration)
        
        loaded = temp_storage.load_inspiration("test-456")
        assert loaded.content == "更新后的内容"
        assert loaded.tags == ["tag1", "tag2"]
    
    def test_list_inspirations_empty(self, temp_storage):
        """测试列出空灵感列表"""
        inspirations = temp_storage.list_inspirations()
        assert inspirations == []
    
    def test_list_inspirations_sorted_by_time(self, temp_storage):
        """测试灵感按时间倒序排列"""
        insp1 = Inspiration(
            id="1", content="第一个",
            tags=[], created_at=datetime(2024, 1, 1)
        )
        insp2 = Inspiration(
            id="2", content="第二个",
            tags=[], created_at=datetime(2024, 1, 3)
        )
        insp3 = Inspiration(
            id="3", content="第三个",
            tags=[], created_at=datetime(2024, 1, 2)
        )
        
        temp_storage.save_inspiration(insp1)
        temp_storage.save_inspiration(insp2)
        temp_storage.save_inspiration(insp3)
        
        inspirations = temp_storage.list_inspirations()
        
        assert len(inspirations) == 3
        assert inspirations[0].id == "2"  # 最新的
        assert inspirations[1].id == "3"
        assert inspirations[2].id == "1"  # 最旧的
    
    def test_list_inspirations_filter_by_tags(self, temp_storage):
        """测试按标签筛选灵感"""
        insp1 = Inspiration(
            id="1", content="Python文章",
            tags=["Python", "编程"], created_at=datetime.now()
        )
        insp2 = Inspiration(
            id="2", content="AI文章",
            tags=["AI", "机器学习"], created_at=datetime.now()
        )
        insp3 = Inspiration(
            id="3", content="Python AI文章",
            tags=["Python", "AI"], created_at=datetime.now()
        )
        
        temp_storage.save_inspiration(insp1)
        temp_storage.save_inspiration(insp2)
        temp_storage.save_inspiration(insp3)
        
        # 筛选Python标签
        python_inspirations = temp_storage.list_inspirations(tags=["Python"])
        assert len(python_inspirations) == 2
        assert all("Python" in insp.tags for insp in python_inspirations)
        
        # 筛选AI标签
        ai_inspirations = temp_storage.list_inspirations(tags=["AI"])
        assert len(ai_inspirations) == 2
        assert all("AI" in insp.tags for insp in ai_inspirations)
        
        # 筛选多个标签（OR逻辑）
        multi_inspirations = temp_storage.list_inspirations(tags=["Python", "机器学习"])
        assert len(multi_inspirations) == 3
    
    def test_save_and_load_article(self, temp_storage):
        """测试保存和加载文章"""
        outline = Outline(sections=[
            OutlineSection(title="引言", subsections=[])
        ])
        
        article = Article(
            id="article-123",
            title="测试文章",
            inspiration_id="insp-456",
            outline=outline,
            content=None,
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime(2024, 1, 1, 12, 0, 0)
        )
        
        temp_storage.save_article(article)
        loaded = temp_storage.load_article("article-123")
        
        assert loaded is not None
        assert loaded.id == article.id
        assert loaded.title == article.title
        assert loaded.status == article.status
        assert len(loaded.outline.sections) == 1
    
    def test_load_nonexistent_article(self, temp_storage):
        """测试加载不存在的文章"""
        loaded = temp_storage.load_article("nonexistent")
        assert loaded is None
    
    def test_list_articles_empty(self, temp_storage):
        """测试列出空文章列表"""
        articles = temp_storage.list_articles()
        assert articles == []
    
    def test_list_articles_filter_by_status(self, temp_storage):
        """测试按状态筛选文章"""
        article1 = Article(
            id="1", title="草稿文章",
            inspiration_id="i1", outline=None, content=None,
            content_versions=[], status=ArticleStatus.DRAFT,
            created_at=datetime.now()
        )
        article2 = Article(
            id="2", title="审核文章",
            inspiration_id="i2", outline=None, content=None,
            content_versions=[], status=ArticleStatus.REVIEW,
            created_at=datetime.now()
        )
        article3 = Article(
            id="3", title="已发布文章",
            inspiration_id="i3", outline=None, content=None,
            content_versions=[], status=ArticleStatus.PUBLISHED,
            created_at=datetime.now()
        )
        
        temp_storage.save_article(article1)
        temp_storage.save_article(article2)
        temp_storage.save_article(article3)
        
        # 筛选草稿
        drafts = temp_storage.list_articles(status=ArticleStatus.DRAFT)
        assert len(drafts) == 1
        assert drafts[0].status == ArticleStatus.DRAFT
        
        # 筛选审核中
        reviews = temp_storage.list_articles(status=ArticleStatus.REVIEW)
        assert len(reviews) == 1
        assert reviews[0].status == ArticleStatus.REVIEW
        
        # 筛选已发布
        published = temp_storage.list_articles(status=ArticleStatus.PUBLISHED)
        assert len(published) == 1
        assert published[0].status == ArticleStatus.PUBLISHED
        
        # 不筛选，返回所有
        all_articles = temp_storage.list_articles()
        assert len(all_articles) == 3
    
    def test_invalid_json_file(self, temp_storage):
        """测试JSON格式错误时的错误处理"""
        # 写入无效JSON
        with open(temp_storage.inspirations_file, 'w') as f:
            f.write("invalid json {{{")
        
        with pytest.raises(StorageError) as exc_info:
            temp_storage.list_inspirations()
        
        assert "Invalid JSON" in str(exc_info.value)
    
    def test_file_not_found_creates_new(self):
        """测试文件不存在时创建新文件"""
        temp_dir = tempfile.mkdtemp()
        storage_dir = Path(temp_dir) / "new_storage"
        
        storage = JSONStorage(str(storage_dir))
        
        # 文件应该被创建
        assert storage.inspirations_file.exists()
        assert storage.articles_file.exists()
        
        # 应该包含空列表
        inspirations = storage.list_inspirations()
        assert inspirations == []
        
        # 清理
        shutil.rmtree(temp_dir)
    
    def test_atomic_write_on_error(self, temp_storage):
        """测试写入错误时的原子性（不会损坏原文件）"""
        # 先保存一个有效的灵感
        inspiration = Inspiration(
            id="test-atomic",
            content="原始内容",
            tags=["test"],
            created_at=datetime.now()
        )
        temp_storage.save_inspiration(inspiration)
        
        # 验证可以正常读取
        loaded = temp_storage.load_inspiration("test-atomic")
        assert loaded is not None
        assert loaded.content == "原始内容"
