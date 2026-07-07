# 问答无检索结果固定回复实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 当 RAG 问答检索结果的相关性分数低于阈值时，直接返回固定文本，不再调用 LLM。

**Architecture:** 在 `src/config.py` 新增可配置阈值 `RAG_SCORE_THRESHOLD`；在 `src/rag.py` 的 `ask()` 中过滤检索结果，无结果时返回空 sources 和固定回复生成器。

**Tech Stack：** Python 3.11+

## Global Constraints

- 默认阈值 0.5，可通过环境变量 `MINDOS_RAG_SCORE_THRESHOLD` 覆盖。
- 固定回复文本：`"知识库中没有相关资料"`。
- 仅影响问答接口 `/api/{kb}/ask`，搜索接口保持原样。
- 保持现有 SSE 流式响应格式不变。

---

### Task 1: 添加可配置分数阈值

**Files:**
- Modify: `src/config.py:23-24` 附近

**Interfaces:**
- Consumes: 无。
- Produces: `RAG_SCORE_THRESHOLD: float`，被 `src/rag.py` 引用。

- [ ] **Step 1: 在 config.py 添加阈值配置**

```python
RAG_SCORE_THRESHOLD = float(os.environ.get("MINDOS_RAG_SCORE_THRESHOLD", "0.5"))
```

放在 `RAG_TOP_K` 附近：

```python
RAG_TOP_K = int(os.environ.get("MINDOS_RAG_TOP_K", "5"))
RAG_SCORE_THRESHOLD = float(os.environ.get("MINDOS_RAG_SCORE_THRESHOLD", "0.5"))
```

- [ ] **Step 2: 语法检查**

```bash
python -m py_compile src/config.py
```

Expected: 无错误。

- [ ] **Step 3: 提交**

```bash
git add src/config.py
git commit -m "config: add RAG_SCORE_THRESHOLD env var"
```

---

### Task 2: 无结果时返回固定回复

**Files:**
- Modify: `src/rag.py:1-31`

**Interfaces:**
- Consumes: `RAG_SCORE_THRESHOLD` from `src.config`；`do_search` 返回的 results 含 `score` 字段。
- Produces: `ask()` 返回值类型不变，仍为 `(list[dict], Iterator[str])`。

- [ ] **Step 1: 修改 ask() 过滤结果并处理无结果情况**

```python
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
```

- [ ] **Step 2: 语法检查**

```bash
python -m py_compile src/rag.py
```

Expected: 无错误。

- [ ] **Step 3: 提交**

```bash
git add src/rag.py src/config.py
git commit -m "feat: return fixed reply when RAG retrieves no relevant chunks"
```

---

## Self-Review

**1. Spec coverage:**
- 可配置阈值：Task 1
- 过滤检索结果：Task 2 Step 1
- 无结果固定回复：Task 2 Step 1
- 保持 SSE 格式：Task 2 Step 1（sources 为空列表，生成器输出固定文本）

**2. Placeholder scan：**
- 无 TBD/TODO。
- 代码块完整。

**3. Type 一致性：**
- `ask()` 返回类型不变，仍为 `Tuple[list[dict], Iterator[str]]`。
- `NO_CONTEXT_REPLY` 为字符串，`iter([NO_CONTEXT_REPLY])` 为 `Iterator[str]`，符合返回类型。
