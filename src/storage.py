"""存储层实现"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional
import json
import tempfile
import shutil
import time

from src.models import Inspiration, Article, ArticleStatus
from src.exceptions import StorageError
from src.resilience import retry_on_transient_error
from src.logging_config import get_logger

logger = get_logger(__name__)


class StorageInterface(ABC):
    """存储接口抽象类"""
    
    @abstractmethod
    def save_inspiration(self, inspiration: Inspiration) -> None:
        """保存灵感"""
        pass
    
    @abstractmethod
    def load_inspiration(self, inspiration_id: str) -> Optional[Inspiration]:
        """加载灵感"""
        pass
    
    @abstractmethod
    def list_inspirations(self, tags: Optional[List[str]] = None) -> List[Inspiration]:
        """列出灵感，支持标签筛选"""
        pass
    
    @abstractmethod
    def save_article(self, article: Article) -> None:
        """保存文章"""
        pass
    
    @abstractmethod
    def load_article(self, article_id: str) -> Optional[Article]:
        """加载文章"""
        pass
    
    @abstractmethod
    def list_articles(self, status: Optional[ArticleStatus] = None) -> List[Article]:
        """列出文章，支持状态筛选"""
        pass


class JSONStorage(StorageInterface):
    """JSON文件存储实现"""
    
    def __init__(self, data_dir: str):
        """初始化存储
        
        Args:
            data_dir: 数据目录路径
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.inspirations_file = self.data_dir / "inspirations.json"
        self.articles_file = self.data_dir / "articles.json"
        
        # 初始化文件
        self._init_file(self.inspirations_file)
        self._init_file(self.articles_file)
    
    def _init_file(self, file_path: Path) -> None:
        """初始化JSON文件"""
        if not file_path.exists():
            self._atomic_write(file_path, [])
    
    def _atomic_write(self, file_path: Path, data: list) -> None:
        """原子写入文件（使用临时文件+重命名）
        
        Args:
            file_path: 目标文件路径
            data: 要写入的数据
        """
        start_time = time.time()
        try:
            # 写入临时文件
            with tempfile.NamedTemporaryFile(
                mode='w',
                encoding='utf-8',
                delete=False,
                dir=file_path.parent,
                suffix='.tmp'
            ) as tmp_file:
                json.dump(data, tmp_file, ensure_ascii=False, indent=2)
                tmp_path = tmp_file.name
            
            # 原子重命名
            shutil.move(tmp_path, file_path)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "storage_write_success",
                operation="atomic_write",
                file=str(file_path),
                duration_ms=round(duration_ms, 2)
            )
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "storage_write_failed",
                operation="atomic_write",
                file=str(file_path),
                duration_ms=round(duration_ms, 2),
                error=str(e),
                exc_info=True
            )
            # 清理临时文件
            if 'tmp_path' in locals():
                Path(tmp_path).unlink(missing_ok=True)
            raise StorageError(f"Failed to write file {file_path}: {e}")
    
    def _read_file(self, file_path: Path) -> list:
        """读取JSON文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            解析后的数据列表
        """
        start_time = time.time()
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "storage_read_success",
                operation="read_file",
                file=str(file_path),
                duration_ms=round(duration_ms, 2),
                items_count=len(data)
            )
            return data
        except json.JSONDecodeError as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "storage_read_failed",
                operation="read_file",
                file=str(file_path),
                duration_ms=round(duration_ms, 2),
                error=f"Invalid JSON: {e}",
                exc_info=True
            )
            raise StorageError(f"Invalid JSON in {file_path}: {e}")
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "storage_read_failed",
                operation="read_file",
                file=str(file_path),
                duration_ms=round(duration_ms, 2),
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to read file {file_path}: {e}")
    
    @retry_on_transient_error
    def save_inspiration(self, inspiration: Inspiration) -> None:
        """保存灵感"""
        start_time = time.time()
        try:
            inspirations_data = self._read_file(self.inspirations_file)
            
            # 查找是否已存在
            existing_index = None
            for i, data in enumerate(inspirations_data):
                if data.get('id') == inspiration.id:
                    existing_index = i
                    break
            
            # 更新或添加
            inspiration_dict = inspiration.to_dict()
            if existing_index is not None:
                inspirations_data[existing_index] = inspiration_dict
            else:
                inspirations_data.append(inspiration_dict)
            
            self._atomic_write(self.inspirations_file, inspirations_data)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "inspiration_saved",
                operation="save_inspiration",
                inspiration_id=inspiration.id,
                duration_ms=round(duration_ms, 2),
                is_update=existing_index is not None
            )
        except StorageError:
            # Re-raise StorageError as-is (already logged)
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "inspiration_save_failed",
                operation="save_inspiration",
                inspiration_id=inspiration.id,
                duration_ms=round(duration_ms, 2),
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to save inspiration {inspiration.id}: {e}")
    
    @retry_on_transient_error
    def load_inspiration(self, inspiration_id: str) -> Optional[Inspiration]:
        """加载灵感"""
        start_time = time.time()
        try:
            inspirations_data = self._read_file(self.inspirations_file)
            
            for data in inspirations_data:
                if data.get('id') == inspiration_id:
                    inspiration = Inspiration.from_dict(data)
                    duration_ms = (time.time() - start_time) * 1000
                    logger.info(
                        "inspiration_loaded",
                        operation="load_inspiration",
                        inspiration_id=inspiration_id,
                        duration_ms=round(duration_ms, 2),
                        found=True
                    )
                    return inspiration
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "inspiration_loaded",
                operation="load_inspiration",
                inspiration_id=inspiration_id,
                duration_ms=round(duration_ms, 2),
                found=False
            )
            return None
        except StorageError:
            # Re-raise StorageError as-is (already logged)
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "inspiration_load_failed",
                operation="load_inspiration",
                inspiration_id=inspiration_id,
                duration_ms=round(duration_ms, 2),
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to load inspiration {inspiration_id}: {e}")
    
    @retry_on_transient_error
    def list_inspirations(self, tags: Optional[List[str]] = None) -> List[Inspiration]:
        """列出灵感，支持标签筛选，按时间倒序"""
        start_time = time.time()
        try:
            inspirations_data = self._read_file(self.inspirations_file)
            inspirations = [Inspiration.from_dict(data) for data in inspirations_data]
            
            # 标签筛选
            if tags:
                inspirations = [
                    insp for insp in inspirations
                    if any(tag in insp.tags for tag in tags)
                ]
            
            # 按创建时间倒序排列
            inspirations.sort(key=lambda x: x.created_at, reverse=True)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "inspirations_listed",
                operation="list_inspirations",
                duration_ms=round(duration_ms, 2),
                total_count=len(inspirations),
                filter_tags=tags
            )
            return inspirations
        except StorageError:
            # Re-raise StorageError as-is (already logged)
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "inspirations_list_failed",
                operation="list_inspirations",
                duration_ms=round(duration_ms, 2),
                filter_tags=tags,
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to list inspirations: {e}")
    
    @retry_on_transient_error
    def save_article(self, article: Article) -> None:
        """保存文章"""
        start_time = time.time()
        try:
            articles_data = self._read_file(self.articles_file)
            
            # 查找是否已存在
            existing_index = None
            for i, data in enumerate(articles_data):
                if data.get('id') == article.id:
                    existing_index = i
                    break
            
            # 更新或添加
            article_dict = article.to_dict()
            if existing_index is not None:
                articles_data[existing_index] = article_dict
            else:
                articles_data.append(article_dict)
            
            self._atomic_write(self.articles_file, articles_data)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "article_saved",
                operation="save_article",
                article_id=article.id,
                duration_ms=round(duration_ms, 2),
                is_update=existing_index is not None
            )
        except StorageError:
            # Re-raise StorageError as-is (already logged)
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "article_save_failed",
                operation="save_article",
                article_id=article.id,
                duration_ms=round(duration_ms, 2),
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to save article {article.id}: {e}")
    
    @retry_on_transient_error
    def load_article(self, article_id: str) -> Optional[Article]:
        """加载文章"""
        start_time = time.time()
        try:
            articles_data = self._read_file(self.articles_file)
            
            for data in articles_data:
                if data.get('id') == article_id:
                    article = Article.from_dict(data)
                    duration_ms = (time.time() - start_time) * 1000
                    logger.info(
                        "article_loaded",
                        operation="load_article",
                        article_id=article_id,
                        duration_ms=round(duration_ms, 2),
                        found=True
                    )
                    return article
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "article_loaded",
                operation="load_article",
                article_id=article_id,
                duration_ms=round(duration_ms, 2),
                found=False
            )
            return None
        except StorageError:
            # Re-raise StorageError as-is (already logged)
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "article_load_failed",
                operation="load_article",
                article_id=article_id,
                duration_ms=round(duration_ms, 2),
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to load article {article_id}: {e}")
    
    @retry_on_transient_error
    def list_articles(self, status: Optional[ArticleStatus] = None) -> List[Article]:
        """列出文章，支持状态筛选"""
        start_time = time.time()
        try:
            articles_data = self._read_file(self.articles_file)
            articles = [Article.from_dict(data) for data in articles_data]
            
            # 状态筛选
            if status:
                articles = [art for art in articles if art.status == status]
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "articles_listed",
                operation="list_articles",
                duration_ms=round(duration_ms, 2),
                total_count=len(articles),
                filter_status=status.value if status else None
            )
            return articles
        except StorageError:
            # Re-raise StorageError as-is (already logged)
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "articles_list_failed",
                operation="list_articles",
                duration_ms=round(duration_ms, 2),
                filter_status=status.value if status else None,
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to list articles: {e}")


    @retry_on_transient_error
    def delete_inspiration(self, inspiration_id: str) -> None:
        """删除灵感
        
        Args:
            inspiration_id: 灵感ID
            
        Raises:
            NotFoundError: 如果灵感不存在
            StorageError: 如果删除失败
        """
        start_time = time.time()
        
        try:
            # 读取所有灵感
            inspirations = self._read_file(self.inspirations_file)
            
            # 查找要删除的灵感
            found = False
            filtered_inspirations = []
            for insp_data in inspirations:
                if insp_data.get('id') == inspiration_id:
                    found = True
                else:
                    filtered_inspirations.append(insp_data)
            
            if not found:
                raise NotFoundError(f"Inspiration not found: {inspiration_id}")
            
            # 保存更新后的列表
            self._atomic_write(self.inspirations_file, filtered_inspirations)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "storage_operation",
                operation="delete_inspiration",
                inspiration_id=inspiration_id,
                duration_ms=round(duration_ms, 2)
            )
            
        except NotFoundError:
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "storage_error",
                operation="delete_inspiration",
                inspiration_id=inspiration_id,
                error=str(e),
                duration_ms=round(duration_ms, 2),
                exc_info=True
            )
            raise StorageError(f"Failed to delete inspiration: {e}")

    @retry_on_transient_error
    def delete_article(self, article_id: str) -> None:
        """删除文章
        
        Args:
            article_id: 文章ID
            
        Raises:
            NotFoundError: 如果文章不存在
            StorageError: 如果删除失败
        """
        start_time = time.time()
        
        try:
            # 读取所有文章
            articles = self._read_file(self.articles_file)
            
            # 查找要删除的文章
            found = False
            filtered_articles = []
            for art_data in articles:
                if art_data.get('id') == article_id:
                    found = True
                else:
                    filtered_articles.append(art_data)
            
            if not found:
                raise NotFoundError(f"Article not found: {article_id}")
            
            # 保存更新后的列表
            self._atomic_write(self.articles_file, filtered_articles)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "storage_operation",
                operation="delete_article",
                article_id=article_id,
                duration_ms=round(duration_ms, 2)
            )
            
        except NotFoundError:
            raise
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(
                "storage_error",
                operation="delete_article",
                article_id=article_id,
                error=str(e),
                duration_ms=round(duration_ms, 2),
                exc_info=True
            )
            raise StorageError(f"Failed to delete article: {e}")

    def get_inspiration(self, inspiration_id: str) -> Inspiration:
        """获取灵感（用于检查是否存在）
        
        Args:
            inspiration_id: 灵感ID
            
        Returns:
            Inspiration对象
            
        Raises:
            NotFoundError: 如果灵感不存在
        """
        inspiration = self.load_inspiration(inspiration_id)
        if inspiration is None:
            raise NotFoundError(f"Inspiration not found: {inspiration_id}")
        return inspiration

    def get_article(self, article_id: str) -> Article:
        """获取文章（用于检查是否存在）
        
        Args:
            article_id: 文章ID
            
        Returns:
            Article对象
            
        Raises:
            NotFoundError: 如果文章不存在
        """
        article = self.load_article(article_id)
        if article is None:
            raise NotFoundError(f"Article not found: {article_id}")
        return article
