"""PaperQA2 本地文献查询工具。

用法:
    python scripts/query_papers.py add <pdf_or_dir>       # 索引文献
    python scripts/query_papers.py ask "<你的问题>"        # 查询文献
    python scripts/query_papers.py list                   # 列出已索引文献
    python scripts/query_papers.py clear                  # 清空索引
"""

import asyncio
import sys
import os
import json
import pickle
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = PROJECT_ROOT / "workspace" / ".paperqa_index"
PAPERS_DIR = PROJECT_ROOT / "references" / "papers"


def get_docs():
    """加载或创建 Docs 实例。"""
    from paperqa import Docs

    if INDEX_PATH.exists():
        with open(INDEX_PATH, "rb") as f:
            docs = pickle.load(f)
        print(f"已加载索引: {len(docs.docs)} 篇文献")
    else:
        docs = Docs()
    return docs


def save_docs(docs):
    """持久化 Docs 实例到磁盘。"""
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(INDEX_PATH, "wb") as f:
        pickle.dump(docs, f)


async def cmd_add(path_str):
    """添加 PDF 文件或目录到索引。"""
    from paperqa import Docs

    target = Path(path_str)
    if not target.exists():
        print(f"错误: 路径不存在 — {target}")
        sys.exit(1)

    pdf_files = []
    if target.is_dir():
        pdf_files = list(target.glob("**/*.pdf"))
        pdf_files += list(target.glob("**/*.docx"))
        pdf_files += list(target.glob("**/*.txt"))
        pdf_files += list(target.glob("**/*.md"))
        print(f"发现 {len(pdf_files)} 个文件")
    else:
        pdf_files = [target]

    docs = get_docs() if INDEX_PATH.exists() else Docs()

    for i, f in enumerate(pdf_files, 1):
        try:
            print(f"[{i}/{len(pdf_files)}] 索引: {f.name}")
            await docs.aadd_file(str(f))
        except Exception as e:
            print(f"  警告: 跳过 {f.name} — {e}")

    save_docs(docs)
    print(f"完成。共索引 {len(docs.docs)} 篇文献。")


async def cmd_ask(question):
    """向已索引的文献提问。"""
    if not INDEX_PATH.exists():
        print("错误: 还没有索引任何文献。请先运行 add 命令。")
        sys.exit(1)

    docs = get_docs()

    print(f"正在查询 {len(docs.docs)} 篇文献...")
    response = await docs.aquery(question)

    print()
    print("=" * 70)
    print(f"问题: {question}")
    print("=" * 70)
    print()
    print(response.answer)
    print()
    print("--- 引用来源 ---")
    if hasattr(response, 'contexts'):
        for ctx in response.contexts:
            if hasattr(ctx, 'text') and hasattr(ctx, 'citation'):
                snippet = ctx.text.text[:120] if hasattr(ctx.text, 'text') else str(ctx.text)[:120]
                print(f"  [{ctx.citation}] {snippet}...")
    print()


async def cmd_list():
    """列出已索引的文献。"""
    if not INDEX_PATH.exists():
        print("还没有索引任何文献。")
        return

    docs = get_docs()
    print(f"已索引 {len(docs.docs)} 篇文献:")
    for name in docs.docs:
        print(f"  - {name}")


async def cmd_clear():
    """清空索引。"""
    if INDEX_PATH.exists():
        INDEX_PATH.unlink()
        print("索引已清空。")
    else:
        print("没有索引需要清空。")


async def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "add":
        if len(sys.argv) < 3:
            print("用法: python scripts/query_papers.py add <pdf_or_dir>")
            sys.exit(1)
        await cmd_add(sys.argv[2])

    elif cmd == "ask":
        if len(sys.argv) < 3:
            print("用法: python scripts/query_papers.py ask \"<你的问题>\"")
            sys.exit(1)
        await cmd_ask(sys.argv[2])

    elif cmd == "list":
        await cmd_list()

    elif cmd == "clear":
        await cmd_clear()

    else:
        print(f"未知命令: {cmd}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
