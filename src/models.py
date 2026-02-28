"""数据模型定义"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional
import json


class ArticleStatus(Enum):
    """文章状态枚举"""
    DRAFT = "draft"
    REVIEW = "review"
    PUBLISHED = "published"


@dataclass
class Inspiration:
    """灵感数据模型"""
    id: str
    content: str
    tags: List[str]
    created_at: datetime
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "content": self.content,
            "tags": self.tags,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Inspiration':
        """从字典创建对象"""
        return cls(
            id=data["id"],
            content=data["content"],
            tags=data["tags"],
            created_at=datetime.fromisoformat(data["created_at"])
        )


@dataclass
class OutlineSection:
    """大纲章节"""
    title: str
    subsections: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "title": self.title,
            "subsections": self.subsections
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'OutlineSection':
        """从字典创建对象"""
        return cls(
            title=data["title"],
            subsections=data.get("subsections", [])
        )


@dataclass
class Outline:
    """文章大纲"""
    sections: List[OutlineSection]
    
    def to_markdown(self) -> str:
        """转换为Markdown格式"""
        lines = []
        for i, section in enumerate(self.sections, 1):
            lines.append(f"## {i}. {section.title}")
            for subsection in section.subsections:
                lines.append(f"- {subsection}")
            lines.append("")
        return "\n".join(lines)
    
    @classmethod
    def from_markdown(cls, md: str) -> 'Outline':
        """从Markdown解析大纲"""
        sections = []
        current_section = None
        
        for line in md.strip().split("\n"):
            line = line.strip()
            if not line:
                continue
            
            # 解析章节标题 (## 1. Title 或 ## Title)
            if line.startswith("##"):
                title = line.lstrip("#").strip()
                # 移除编号前缀 (如 "1. ")
                if ". " in title:
                    title = title.split(". ", 1)[1]
                
                if current_section:
                    sections.append(current_section)
                current_section = OutlineSection(title=title, subsections=[])
            
            # 解析子章节 (- Subsection)
            elif line.startswith("-") and current_section:
                subsection = line.lstrip("-").strip()
                current_section.subsections.append(subsection)
        
        if current_section:
            sections.append(current_section)
        
        return cls(sections=sections)
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "sections": [s.to_dict() for s in self.sections]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Outline':
        """从字典创建对象"""
        return cls(
            sections=[OutlineSection.from_dict(s) for s in data["sections"]]
        )


@dataclass
class Content:
    """文章内容"""
    sections: Dict[str, str]
    format: str = "markdown"
    
    def to_markdown(self) -> str:
        """转换为Markdown格式"""
        lines = []
        for title, content in self.sections.items():
            lines.append(f"## {title}\n")
            lines.append(content)
            lines.append("")
        return "\n".join(lines)
    
    def get_full_text(self) -> str:
        """获取完整文本"""
        return "\n\n".join(self.sections.values())
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "sections": self.sections,
            "format": self.format
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Content':
        """从字典创建对象"""
        return cls(
            sections=data["sections"],
            format=data.get("format", "markdown")
        )


@dataclass
class Article:
    """文章数据模型"""
    id: str
    title: str
    inspiration_id: str
    outline: Optional[Outline]
    content: Optional[Content]
    content_versions: List[Content]
    status: ArticleStatus
    created_at: datetime
    published_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "title": self.title,
            "inspiration_id": self.inspiration_id,
            "outline": self.outline.to_dict() if self.outline else None,
            "content": self.content.to_dict() if self.content else None,
            "content_versions": [v.to_dict() for v in self.content_versions],
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "published_at": self.published_at.isoformat() if self.published_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Article':
        """从字典创建对象"""
        return cls(
            id=data["id"],
            title=data["title"],
            inspiration_id=data["inspiration_id"],
            outline=Outline.from_dict(data["outline"]) if data.get("outline") else None,
            content=Content.from_dict(data["content"]) if data.get("content") else None,
            content_versions=[Content.from_dict(v) for v in data.get("content_versions", [])],
            status=ArticleStatus(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            published_at=datetime.fromisoformat(data["published_at"]) if data.get("published_at") else None
        )
