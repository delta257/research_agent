# 智能分析 UI 复用 — 设计规格

> 日期：2026-09-11  
> 状态：已批准  
> 参照：`C:\Users\admin\Desktop\graph_risk_monitor` 的智能分析视图（`ChatView` + `AppSidebar` + `ChatReportPanel`）

## 1. 目标

把参照项目「智能分析」的壳与样式复用到本仓库前端：左侧系统导航、默认对话界面、生成后的右侧报告面板。本仓库的多轮检索过程（轮次、动作、关键词、原因、返回结果）完整保留。后端、Agent 循环、SSE 协议不改。

## 2. 方案

**搬布局和样式，逻辑留在当前项目。** 从参照项目抽出需要的 CSS token、侧栏、对话、按钮样式，以及精简后的布局组件。不把 `graph_risk_monitor` 整仓接入，不引入 Vue Router / TypeScript。对话、SSE、模型切换、轮次、HTML 消毒继续用现有 `useChat` / `useModelPreference` / `utils/report.js`。

## 3. 页面结构

单页，无路由。「智能分析」始终为当前页。

```
系统导航 | 对话历史（可折叠） | 消息区 + 输入条 | 右侧报告（默认关闭）
```

- **系统导航**：深色 navy。标题为「Country Monitor / 国别监测系统」。折叠按钮保留。导航只一项「智能分析」。底部「未登录」区块不出现。
- **对话历史**：新建对话、搜索框、本机会话列表。打开右侧报告时隐藏历史侧栏（与参照项目 `openReportId` 行为一致）；关闭报告后恢复。
- **默认态**：消息区空白。无欢迎文案、无建议问题 chips。
- **右侧报告**：点击对话里的报告卡片才打开，不自动弹出。无目录、无滚动高亮、无摘要字段、无风险徽章。

## 4. 视觉

- 主界面改用参照项目 token：`--nav-navy` / `--trip-amber` / `--trip-surface` 等（见参照 `src/assets/styles/tokens.css`）。
- 字体改用参照项目：`DM Sans`（界面）+ `IBM Plex Mono`（导航 eyebrow）。报告 HTML 正文跟参照阅读区排版，不再用当前「研报编辑室」暖纸底作为整页底色。
- 图标：引入 Font Awesome 子集（与参照 `AppIcon` 同类），仅本页用到的图标：`shield-alt`、`robot`、`user`、`plus`、`search`、`chevron-left`、`paper-plane`、`times`、`file-pdf`、`file-word`、`cog`。
- 检索时间线换新 token 着色，数据结构不变。

## 5. 组件

### 5.1 壳

| 组件 | 职责 |
|------|------|
| `AppSidebar.vue` | 系统标题栏 + 仅「智能分析」+ 折叠。无 RouterLink，该项始终 `active`。 |
| `App.vue` | 拼装「导航 \| 对话 \| 报告」。 |

### 5.2 对话

| 组件 | 职责 |
|------|------|
| 历史侧栏 | 新建对话、搜索、列表；打开报告时不渲染。 |
| `ChatPanel` / `MessageBubble` | 头像 + 气泡。用户显示提问文本；助手内部顺序固定为：检索时间线 → 报告卡片或状态文案。 |
| `ResearchSteps.vue` | 可折叠「检索过程 · N 轮」。字段见第 6 节。 |
| `ReportCard.vue` | 标题（来自 `<h1>`）+「查看报告」。无报告类型、无风险等级。 |
| `InputBar.vue` | 输入框 + 轮次齿轮（1–10，写入 `localStorage`）+ 模型下拉 + 发送。加载中禁用，按钮文案「检索中」。 |

默认空对话不渲染空状态插画或虚线框提示。

### 5.3 报告

`ReportPanel.vue`：标题、关闭、PDF / DOCX 按钮（点击 `alert` 占位，不实现导出）、消毒后的整篇 HTML。不引入 `ReportTocSidebar` / `ReportDocument` 的章节模型。

## 6. 检索过程（完整保留）

助手消息仍为 `rounds[]`，由现有 SSE 合并，不改协议。

每一轮必须能展示：

| 动作 | 展示 |
|------|------|
| `search` | 第 N/M 轮、动作标签、关键词、原因、结果列表（标题/链接/摘要），或失败/空结果 |
| `fetch` | 第 N/M 轮、动作标签、URL、原因、页面标题与提取字数，或失败信息 |
| `finish` | 第 N/M 轮、动作标签、结束说明与原因 |

进行中：有轮次则展开时间线；尚无轮次显示「正在检索与分析…」；`report.status === 'streaming'` 显示「正在撰写报告…」。完成后时间线默认折叠（现有 `roundsCollapsed = true` 行为保留）。禁止把过程收成一句「已完成检索」。

## 7. 本机会话

前端内存，刷新丢失，无后端。

```
session: { id, title, messages }
```

- `messages` 与 `useChat` 当前会话共用同一数组引用。`useChat` 增加切换/清空所需的最小 API（例如 `reset()` 或载入某次 `messages`），**不改** SSE 事件合并语义。
- 第一条用户消息发出后，用该问题截断作为历史标题。
- 搜索只过滤标题；无匹配则空列表。
- 「新建对话」：当前会话已有消息则保留在列表并开空白会话；当前已是空会话则不再新增。
- 检索进行中禁止切换历史、禁止新建对话，避免 SSE 写到错误会话。
- 点历史项：切到该会话并关闭右侧报告。

新增 `useSessions.js`（或等价）管理列表与当前 `id`；不要把会话逻辑散写在 `App.vue` 里。

## 8. 数据流

```
输入条 send
  → useChat.send(question, { provider, model })
  → POST /api/chat SSE
  → round_start / action / tool_result → ResearchSteps
  → answer → report.html
  → 结束且非 error → parseReportTitle，status=ready
  → 点击 ReportCard → 打开 ReportPanel
```

模型与轮次仍用现有 `localStorage` 键，行为与现在一致。

报告模型不变：`{ id, title, html, status }`。`status === 'ready'` 才渲染可点击卡片。

## 9. 错误与边界

| 情况 | 行为 |
|------|------|
| SSE `error` / 网络失败 | 气泡失败文案，不出现可打开的报告卡片（与现在一致） |
| 搜索无结果 / 抓取失败 | 写在对应轮次，不中断时间线 |
| PDF / DOCX | `alert` 占位 |
| 历史搜索无匹配 | 空列表 |
| 空会话点「新建」 | 不新增空白历史 |
| 打开报告 | 历史侧栏隐藏；关闭后恢复 |
| 模型列表加载失败 / Ollama 不可用 | 沿用现有 `useModelPreference` 提示 |

## 10. 改动范围

**新增（前端）**

- `AppSidebar.vue`、历史侧栏组件、`useSessions.js`
- 从参照项目抽出并适配的样式（token、layout、sidebar、chat、按钮、报告阅读区中与「无目录面板」相关的部分）
- 精简 `AppIcon` + Font Awesome 依赖

**修改（前端）**

- `App.vue`、`ChatPanel.vue`、`MessageBubble.vue`、`InputBar.vue`、`ResearchSteps.vue`、`ReportCard.vue`、`ReportPanel.vue`、`style.css`、`index.html`（标题与字体）

**不改**

- `backend/**`、`useChat.js` 的 SSE 事件合并与报告缓冲（仅允许为会话切换加最小 API）
- `useModelPreference.js`、`api/chat.js`、`utils/report.js` 的消毒与标题解析（除非为接会话层做最小导出）

`index.html` 的 `<title>` 改为「国别监测系统」。

## 11. 测试

- 后端 pytest 不改。
- 不新增前端测试框架。
- 实现后手测：空对话、检索中时间线字段完整、报告打开/关闭与历史侧栏显隐、检索中历史锁定、新建对话、历史搜索、模型与轮次、系统导航折叠、PDF/DOCX 占位。

## 12. 不在范围

会话持久化、登录、建议 chips、报告目录、改 prompt / 后端输出结构、真正的 PDF/DOCX 导出、把本前端嵌进 `graph_risk_monitor` 仓库。
