# 知识库选择持久化实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 页面刷新后自动恢复上次选中的知识库。

**Architecture:** 纯前端实现，仅修改 `src/templates/index.html`。使用 `localStorage` 保存和恢复 `currentKb`，在 `loadKbs` 初始化及下拉框切换时同步。

**Tech Stack：** HTML、原生 JavaScript

## Global Constraints

- 仅修改 `src/templates/index.html`，后端无改动。
- 使用 localStorage 键 `mindos.currentKb`。
- 若存储的知识库已不存在，回退到第一个可用知识库。

---

### Task 1: 使用 localStorage 持久化当前知识库

**Files:**
- Modify: `src/templates/index.html:205-227` 附近

**Interfaces:**
- Consumes: `localStorage.getItem` / `localStorage.setItem`。
- Produces: `loadKbs()` 初始化时读取并恢复 `currentKb`；`sel.onchange` 切换时写入。

- [ ] **Step 1: 修改 loadKbs 初始化逻辑**

在 `loadKbs()` 获取可用知识库列表后、设置 `currentKb` 前，先读取 localStorage：

```javascript
async function loadKbs() {
  const res = await fetch('/api/kbs');
  const data = await res.json();
  const sel = document.getElementById('kb-select');
  sel.innerHTML = '';
  if (!data.kbs.length) {
    sel.innerHTML = '<option value="">无知识库</option>';
    document.getElementById('kb-status').textContent = '请先创建知识库';
    return;
  }
  data.kbs.forEach(kb => {
    const opt = document.createElement('option');
    opt.value = kb.kb_name;
    opt.textContent = kb.display_name || kb.kb_name;
    sel.appendChild(opt);
  });

  const saved = localStorage.getItem('mindos.currentKb');
  if (saved && data.kbs.find(k => k.kb_name === saved)) {
    currentKb = saved;
  } else if (!currentKb || !data.kbs.find(k => k.kb_name === currentKb)) {
    currentKb = data.kbs[0].kb_name;
  }

  sel.value = currentKb;
  localStorage.setItem('mindos.currentKb', currentKb);
  sel.onchange = () => {
    currentKb = sel.value;
    localStorage.setItem('mindos.currentKb', currentKb);
    clearStaleState();
    loadTree();
  };
  document.getElementById('kb-status').textContent = '';
}
```

- [ ] **Step 2: 手动测试**

启动服务后用浏览器验证：
1. 打开页面，默认选中第一个知识库。
2. 切换到 KB A，刷新页面，确认恢复为 KB A。
3. 删除 KB A 后刷新页面，确认回退第一个可用知识库。

- [ ] **Step 3: 提交**

```bash
git add src/templates/index.html
git commit -m "feat: persist selected knowledge base in localStorage"
```

---

## Self-Review

**1. Spec coverage:**
- localStorage 键 `mindos.currentKb`：Step 1
- 切换时保存：Step 1（sel.onchange）
- 初始化时恢复：Step 1（loadKbs）
- 失效回退：Step 1（else if 分支）

**2. Placeholder scan：**
- 无 TBD/TODO。
- 代码块完整。

**3. Type 一致性：**
- 不涉及跨任务类型。
