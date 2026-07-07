"""RAG 问答：检索 top-K 作 context，调 LLM 流式生成。"""
from typing import Iterator, Tuple

from .config import RAG_SCORE_THRESHOLD, RAG_TOP_K
from .kb_registry import get_llm
from .search import search as do_search

NO_CONTEXT_REPLY = "知识库中没有相关资料"


def ask(kb_name: str, question: str) -> Tuple[list[dict], Iterator[str]]:
    """返回 (sources, stream_generator)。

    sources: 检索到的 top-K 文档片段，含 title/section/path/text
    stream_generator: LLM 流式输出的文本块迭代器；若无相关结果则输出固定回复
    """
    results = do_search(kb_name, question, top_k=RAG_TOP_K)
    filtered = [r for r in results if r.get("score", 0.0) >= RAG_SCORE_THRESHOLD]

    if not filtered:
        return [], iter([NO_CONTEXT_REPLY])

    sources = [
        {
            "title": r["title"],
            "section": r["section"],
            "path": r["path"],
            "text": r["text"],
        }
        for r in filtered
    ]
    llm = get_llm(kb_name)
    context = [
        {"title": s["title"], "section": s["section"], "text": s["text"]}
        for s in sources
    ]
    return sources, llm.stream(question, context)
