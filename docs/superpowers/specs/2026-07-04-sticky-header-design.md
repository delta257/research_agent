# 固定标题栏 + 左右对齐 — 设计规格

> 日期：2026-07-04  
> 状态：已批准

## 目标

左栏标题栏（行研智能体 + 设置按钮）及设置面板固定不滚动；仅对话区滚动。分栏时右侧报告标题栏与左栏标题栏等高对齐。

## 方案

左栏 flex 三区：`column-top`（固定）+ `chat-scroll`（滚动）+ `InputBar`（固定）。共用 CSS 变量 `--app-header-height: 72px`。

## 改动

- `App.vue` — column-top / chat-scroll 结构
- `ReportPanel.vue` — header 对齐、标题单行省略
- `style.css` — --app-header-height
