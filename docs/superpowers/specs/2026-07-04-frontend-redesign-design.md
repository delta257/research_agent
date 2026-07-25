# 前端样式优化 — 设计规格

> 日期：2026-07-04  
> 状态：已批准

## 1. 目标

将行研智能体前端从脚手架默认风格升级为「研报编辑室」视觉，并重做检索时间线为可读轮次卡片（去除 raw JSON）。

## 2. 视觉方向

- **气质**：研报编辑室 — 浅色、专业、信息密度适中
- **标题字体**：Noto Serif SC（Google Fonts）
- **正文字体**：Source Sans 3（Google Fonts）
- **主色**：暖纸底 `#f7f5f0`，暗金强调 `#b8860b`

## 3. CSS 变量

```css
--bg-page: #f7f5f0;
--bg-card: #ffffff;
--bg-user: #e8eef4;
--border: #d4cfc4;
--text-primary: #1a1a1a;
--text-secondary: #5c5c5c;
--accent: #b8860b;
--accent-search: #2c5282;
--accent-fetch: #276749;
--accent-error: #c53030;
```

## 4. 后端 tool_result 结构化

搜索成功：`{ action, success, items: [{title, link, snippet}] }`  
搜索失败：`{ action, success: false, error }`  
抓取成功：`{ action, success, url, title, contentLength }`  
抓取失败：`{ action, success: false, url, error }`

## 5. 前端轮次卡片

`useChat.js` 按轮合并 round_start / action / tool_result 为 round 对象数组。

## 6. 改动文件

- `backend/agent/loop.py`
- `frontend/index.html`
- `frontend/src/style.css`
- `frontend/src/App.vue`
- `frontend/src/composables/useChat.js`
- `frontend/src/components/ResearchSteps.vue`
- `frontend/src/components/MessageBubble.vue`
- `frontend/src/components/InputBar.vue`
- `frontend/src/components/ChatPanel.vue`

## 7. 不在范围

Markdown 渲染、暗色模式、UI 库引入。
