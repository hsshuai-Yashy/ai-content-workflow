#!/usr/bin/env python
"""阿里云千问使用示例"""

import os
import sys
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import WorkflowManager
from src.storage import JSONStorage
from src.ai_provider import QwenProvider


def main():
    """千问使用示例"""
    
    print("=" * 60)
    print("  阿里云千问 - 内容创作示例")
    print("=" * 60)
    
    # 检查API密钥
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("\n❌ 错误: 未设置DASHSCOPE_API_KEY环境变量")
        print("\n使用方法:")
        print("  export DASHSCOPE_API_KEY=your_api_key")
        print("  python examples/qwen_example.py")
        print("\n获取API密钥: https://help.aliyun.com/zh/model-studio/get-api-key")
        sys.exit(1)
    
    print(f"\n✓ API密钥已配置")
    
    # 初始化千问Provider
    model = os.getenv("QWEN_MODEL", "qwen-plus")
    print(f"✓ 使用模型: {model}")
    
    ai_provider = QwenProvider(
        api_key=api_key,
        model=model
    )
    
    # 初始化存储和工作流管理器
    storage = JSONStorage("./examples_data")
    manager = WorkflowManager(storage, ai_provider)
    
    print("\n" + "=" * 60)
    print("  步骤1: 创建灵感")
    print("=" * 60)
    
    # 创建灵感
    inspiration = manager.create_inspiration(
        content="写一篇关于Python装饰器的深度技术文章，包括基础概念、高级用法和实践案例",
        tags=["Python", "装饰器", "高级特性"]
    )
    
    print(f"\n✓ 灵感已创建")
    print(f"  ID: {inspiration.id}")
    print(f"  内容: {inspiration.content}")
    print(f"  标签: {', '.join(inspiration.tags)}")
    
    print("\n" + "=" * 60)
    print("  步骤2: 生成文章大纲（使用千问）")
    print("=" * 60)
    print("\n正在调用千问API生成大纲...")
    
    # 生成大纲
    article = manager.generate_outline(
        inspiration_id=inspiration.id,
        title="Python装饰器完全指南"
    )
    
    print(f"\n✓ 大纲已生成")
    print(f"  文章ID: {article.id}")
    print(f"  标题: {article.title}")
    print(f"\n大纲内容:")
    print(article.outline.to_markdown())
    
    print("\n" + "=" * 60)
    print("  步骤3: 生成第一个章节（使用千问）")
    print("=" * 60)
    
    first_section = article.outline.sections[0].title
    print(f"\n正在生成章节: {first_section}")
    print("正在调用千问API...")
    
    # 生成第一个章节
    article = manager.generate_content(
        article.id,
        section_titles=[first_section]
    )
    
    print(f"\n✓ 章节已生成")
    print(f"\n内容预览（前300字）:")
    content_preview = article.content.sections[first_section]
    print(content_preview[:300] + "..." if len(content_preview) > 300 else content_preview)
    
    print("\n" + "=" * 60)
    print("  步骤4: 优化内容（使用千问）")
    print("=" * 60)
    print("\n正在调用千问API优化内容...")
    
    # 优化内容
    article = manager.optimize_content(article.id, "general")
    
    print(f"\n✓ 内容已优化")
    print(f"  历史版本数: {len(article.content_versions)}")
    
    print("\n" + "=" * 60)
    print("  步骤5: 导出文章")
    print("=" * 60)
    
    # 导出文章
    output_path = "./examples_data/python-decorator-guide.md"
    manager.export_article_markdown(article.id, output_path)
    
    print(f"\n✓ 文章已导出")
    print(f"  输出路径: {output_path}")
    
    # 显示文件内容
    exported_content = Path(output_path).read_text(encoding='utf-8')
    print(f"  文件大小: {len(exported_content)} 字符")
    
    print("\n" + "=" * 60)
    print("  ✓ 示例完成！")
    print("=" * 60)
    
    print("\n使用千问成功创建了一篇技术文章！")
    print(f"\n你可以:")
    print(f"  1. 查看导出的文章: {output_path}")
    print(f"  2. 查看数据文件: ./examples_data/")
    print(f"  3. 继续生成其他章节")
    print(f"  4. 尝试不同的模型: export QWEN_MODEL=qwen-max")
    
    print("\n模型选择:")
    print("  - qwen-turbo: 快速响应")
    print("  - qwen-plus: 平衡性能（推荐）")
    print("  - qwen-max: 最强性能")
    print("  - qwen3-coder-plus: 代码专用")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n操作已取消")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
