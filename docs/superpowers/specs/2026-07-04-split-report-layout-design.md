# 左右分栏 + HTML 报告 — 设计规格

> 日期：2026-07-04  
> 状态：已批准

## 1. 目标

初始单列聊天；报告完成后左侧显示标题卡片；点击卡片左右分栏，右侧展示 HTML 报告；可关闭回到单列。

## 2. 交互

- 左栏：对话 + 检索过程 + 报告卡片（完成后）
- 右栏：HTML 报告 + 关闭按钮
- 多报告：点击不同卡片切换右侧内容
- 关闭：回到单列，卡片仍可再打开

## 3. 数据模型

助手消息 `report: { id, title, html, status }`。HTML 经 DOMPurify 消毒后 v-html 渲染。标题从 `<h1>` 解析。

## 4. 后端

`build_answer_prompt` 要求 LLM 输出 HTML 片段，以 `<h1>` 开头。

## 5. 组件

ReportCard.vue, ReportPanel.vue, App.vue 分栏状态, useChat.js 报告缓冲。

## 6. 依赖

dompurify（前端）
