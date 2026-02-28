"""命令行界面"""

import click
import os
from pathlib import Path

from src.workflow import WorkflowManager
from src.storage import JSONStorage
from src.ai_provider import ClaudeProvider, OpenAIProvider, MockAIProvider, QwenProvider
from src.models import ArticleStatus
from src.exceptions import WorkflowError


def get_workflow_manager() -> WorkflowManager:
    """初始化并返回WorkflowManager实例"""
    # 获取配置
    data_dir = os.getenv("DATA_DIR", "./data")
    ai_provider_type = os.getenv("AI_PROVIDER", "mock").lower()
    
    # 初始化存储
    storage = JSONStorage(data_dir)
    
    # 初始化AI Provider
    if ai_provider_type == "claude":
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            click.echo("Error: ANTHROPIC_API_KEY not set", err=True)
            raise click.Abort()
        ai_provider = ClaudeProvider(api_key)
    elif ai_provider_type == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            click.echo("Error: OPENAI_API_KEY not set", err=True)
            raise click.Abort()
        ai_provider = OpenAIProvider(api_key)
    elif ai_provider_type == "qwen":
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            click.echo("Error: DASHSCOPE_API_KEY not set", err=True)
            raise click.Abort()
        model = os.getenv("QWEN_MODEL", "qwen-plus")
        base_url = os.getenv("QWEN_BASE_URL")
        ai_provider = QwenProvider(api_key, model, base_url)
    else:
        # 默认使用Mock Provider（用于测试）
        ai_provider = MockAIProvider()
    
    return WorkflowManager(storage, ai_provider)


@click.group()
def cli():
    """AI Content Workflow System - AI辅助内容创作工作流系统"""
    pass


# ========== 灵感管理命令 ==========

@cli.command()
@click.argument('content')
@click.option('--tags', '-t', multiple=True, help='Tags for the inspiration')
def add_inspiration(content: str, tags: tuple):
    """添加新灵感
    
    示例：
        ai-content add-inspiration "写一篇关于Python异步编程的文章" -t Python -t 异步编程
    """
    try:
        manager = get_workflow_manager()
        inspiration = manager.create_inspiration(content, list(tags))
        
        click.echo(f"✓ Inspiration created successfully!")
        click.echo(f"  ID: {inspiration.id}")
        click.echo(f"  Content: {inspiration.content}")
        click.echo(f"  Tags: {', '.join(inspiration.tags)}")
        click.echo(f"  Created: {inspiration.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--tags', '-t', multiple=True, help='Filter by tags')
def list_inspirations(tags: tuple):
    """列出所有灵感
    
    示例：
        ai-content list-inspirations
        ai-content list-inspirations -t Python
    """
    try:
        manager = get_workflow_manager()
        inspirations = manager.list_inspirations(list(tags) if tags else None)
        
        if not inspirations:
            click.echo("No inspirations found.")
            return
        
        click.echo(f"\nFound {len(inspirations)} inspiration(s):\n")
        for insp in inspirations:
            click.echo(f"ID: {insp.id}")
            click.echo(f"Content: {insp.content[:100]}...")
            click.echo(f"Tags: {', '.join(insp.tags)}")
            click.echo(f"Created: {insp.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            click.echo("-" * 60)
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


# ========== 大纲和内容生成命令 ==========

@cli.command()
@click.argument('inspiration_id')
@click.argument('title')
def generate_outline(inspiration_id: str, title: str):
    """基于灵感生成文章大纲
    
    示例：
        ai-content generate-outline <inspiration-id> "Python异步编程完全指南"
    """
    try:
        manager = get_workflow_manager()
        
        click.echo("Generating outline...")
        article = manager.generate_outline(inspiration_id, title)
        
        click.echo(f"\n✓ Outline generated successfully!")
        click.echo(f"  Article ID: {article.id}")
        click.echo(f"  Title: {article.title}")
        click.echo(f"  Status: {article.status.value}")
        click.echo(f"\nOutline:\n")
        click.echo(article.outline.to_markdown())
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.argument('article_id')
@click.option('--sections', '-s', multiple=True, help='Specific sections to generate')
def generate_content(article_id: str, sections: tuple):
    """生成文章内容
    
    示例：
        ai-content generate-content <article-id>
        ai-content generate-content <article-id> -s "引言" -s "核心概念"
    """
    try:
        manager = get_workflow_manager()
        
        click.echo("Generating content...")
        article = manager.generate_content(
            article_id,
            list(sections) if sections else None
        )
        
        click.echo(f"\n✓ Content generated successfully!")
        click.echo(f"  Article ID: {article.id}")
        click.echo(f"  Sections generated: {len(article.content.sections)}")
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


# ========== 优化和状态管理命令 ==========

@cli.command()
@click.argument('article_id')
@click.option('--type', '-t', default='general', 
              type=click.Choice(['general', 'grammar', 'style', 'readability']),
              help='Optimization type')
def optimize(article_id: str, type: str):
    """优化文章内容
    
    示例：
        ai-content optimize <article-id>
        ai-content optimize <article-id> -t grammar
    """
    try:
        manager = get_workflow_manager()
        
        click.echo(f"Optimizing content ({type})...")
        article = manager.optimize_content(article_id, type)
        
        click.echo(f"\n✓ Content optimized successfully!")
        click.echo(f"  Article ID: {article.id}")
        click.echo(f"  Version history: {len(article.content_versions)} previous version(s)")
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.argument('article_id')
@click.argument('status', type=click.Choice(['draft', 'review', 'published']))
def update_status(article_id: str, status: str):
    """更新文章状态
    
    示例：
        ai-content update-status <article-id> review
        ai-content update-status <article-id> published
    """
    try:
        manager = get_workflow_manager()
        
        new_status = ArticleStatus(status)
        article = manager.update_article_status(article_id, new_status)
        
        click.echo(f"✓ Status updated successfully!")
        click.echo(f"  Article ID: {article.id}")
        click.echo(f"  New status: {article.status.value}")
        if article.published_at:
            click.echo(f"  Published at: {article.published_at.strftime('%Y-%m-%d %H:%M:%S')}")
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--status', '-s', help='Filter by status (draft/review/published)')
def list_articles(status: str):
    """列出所有文章
    
    示例：
        ai-content list-articles
        ai-content list-articles -s draft
    """
    try:
        manager = get_workflow_manager()
        
        filter_status = ArticleStatus(status) if status else None
        articles = manager.list_articles(filter_status)
        
        if not articles:
            click.echo("No articles found.")
            return
        
        click.echo(f"\nFound {len(articles)} article(s):\n")
        for article in articles:
            click.echo(f"ID: {article.id}")
            click.echo(f"Title: {article.title}")
            click.echo(f"Status: {article.status.value}")
            click.echo(f"Created: {article.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            if article.published_at:
                click.echo(f"Published: {article.published_at.strftime('%Y-%m-%d %H:%M:%S')}")
            click.echo("-" * 60)
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


# ========== 导出命令 ==========

@cli.command()
@click.argument('article_id')
@click.argument('output_path')
def export(article_id: str, output_path: str):
    """导出文章为Markdown文件
    
    示例：
        ai-content export <article-id> output.md
        ai-content export <article-id> articles/my-article.md
    """
    try:
        manager = get_workflow_manager()
        
        manager.export_article_markdown(article_id, output_path)
        
        click.echo(f"✓ Article exported successfully!")
        click.echo(f"  Output: {output_path}")
    except WorkflowError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


if __name__ == '__main__':
    cli()
