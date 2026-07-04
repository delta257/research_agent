# 行研智能体 — 设计规格

> 日期：2026-07-04  
> 状态：已批准，待实现

## 1. 项目目标

构建一个简单的**行业研究智能体** Web 应用，具备以下能力：

- 接收用户模糊的行研需求
- 自主拆解检索关键词，多轮调用搜索和网页抓取工具
- 自行决定何时停止检索，基于收集的信息生成回答
- 轮次上限可配置，默认 5 轮

**并行学习目标**：通过本项目系统练习 Git 版本管理（初始化仓库、commit、分支、merge 冲突、PR 等），配套 `docs/git-exercises.md` 章节式练习。

## 2. 约束与选型

| 维度 | 选择 |
|------|------|
| 用户水平 | 有编程基础，会 add/commit/push，分支与冲突需系统练习 |
| 前端 | Vue 3 + Vite（Composition API，`<script setup>`） |
| 后端 | Python + FastAPI |
| 大模型 | DeepSeek（`deepseek-v4-pro`，OpenAI SDK 兼容） |
| 搜索 | Serper API |
| 网页抓取 | httpx + trafilatura 正文提取 |
| Git 练习 | `docs/git-exercises.md` 刻意练习 |
| 代码托管 | GitHub |
| 架构方案 | 方案 B：模块化单体（monorepo） |

## 3. 整体架构

```
┌─────────────┐     HTTP/SSE      ┌──────────────────────────────┐
│  Vue3 前端   │ ◄──────────────► │  Python FastAPI 后端          │
│  聊天 + 配置  │                  │  ┌────────┐  ┌─────────────┐ │
│  max_rounds  │                  │  │  API   │→ │ Agent Loop  │ │
└─────────────┘                  │  └────────┘  └──────┬──────┘ │
                                 │                     │        │
                                 │              ┌──────▼──────┐ │
                                 │              │ Tool Router │ │
                                 │              └──┬───────┬──┘ │
                                 └─────────────────┼───────┼────┘
                                                   │       │
                                          ┌────────▼┐ ┌────▼────┐
                                          │ Serper  │ │ URL     │
                                          │ Search  │ │ Fetch   │
                                          └─────────┘ └─────────┘
                                                   │
                                          ┌────────▼────────┐
                                          │ DeepSeek API    │
                                          └─────────────────┘
```

### 3.1 数据流

1. 用户在前端输入模糊行研问题（可设 `max_rounds`，默认 5）
2. 后端 Agent 进入循环，每轮 LLM 输出结构化 JSON 决策：`search` / `fetch` / `finish`
3. 执行对应工具，结果追加到上下文
4. LLM 决定 `finish` 或达到轮次上限时退出循环
5. LLM 基于全部检索结果生成最终行研回答
6. 前端通过 SSE 实时展示检索过程和最终答案

### 3.2 仓库结构

```
research-agent/
├── backend/
│   ├── tools/           # serper_search, url_fetch
│   ├── agent/           # 循环编排、prompt、停止判断
│   ├── api/             # FastAPI 路由、SSE 流式
│   └── tests/           # 最小测试集
├── frontend/
│   └── src/             # Vue3 聊天 UI
├── docs/
│   ├── git-exercises.md # Git 刻意练习（8 课）
│   └── superpowers/specs/
├── .env.example
├── .gitignore
└── README.md
```

**不入库**：`.env`（含 `DEEPSEEK_API_KEY`、`SERPER_API_KEY`）

## 4. Agent 循环与工具设计

### 4.1 核心思路

Agent 是显式 `for` 循环，每轮 DeepSeek 输出结构化 JSON，后端解析后执行工具，结果回填上下文。

### 4.2 每轮决策格式

```json
{
  "action": "search" | "fetch" | "finish",
  "reasoning": "为什么选择这个动作",
  "query": "search 时的关键词（action=search 时必填）",
  "url": "fetch 时的网址（action=fetch 时必填）",
  "summary": "finish 时可选，说明信息是否充分"
}
```

| action | 行为 |
|--------|------|
| `search` | 调用 Serper，取 top 5 结果（标题 + 摘要 + URL） |
| `fetch` | httpx 抓取 URL，trafilatura 提取正文（截断至 ~3000 字） |
| `finish` | 结束检索循环，进入最终回答生成 |

### 4.3 停止条件

满足任一即停止：

1. LLM 输出 `action: "finish"`
2. 达到 `max_rounds`（默认 5，前端可配置 1–10）
3. 连续 2 轮工具调用失败 → 强制结束，用已有信息回答

### 4.4 工具模块（`backend/tools/`）

```
tools/
├── serper_search.py   # search(query) -> list[SearchResult]
├── url_fetch.py       # fetch(url) -> FetchResult
└── schemas.py         # SearchResult, FetchResult 数据类
```

**Serper 封装**：
- 输入：搜索关键词
- 输出：`[{title, snippet, link}, ...]`，默认 top 5
- 错误：返回空列表 + 错误信息，不中断 Agent

**URL Fetch 封装**：
- 输入：URL
- 输出：`{url, title, content}`
- 超时：10 秒
- 提取失败：返回空 content + 错误说明

### 4.5 Agent 模块（`backend/agent/`）

```
agent/
├── loop.py        # 主循环
├── prompts.py     # system prompt + 每轮 user prompt 模板
├── parser.py      # 解析 LLM JSON 输出（含容错）
└── schemas.py     # RoundDecision, AgentState
```

**AgentState 结构**：

```python
{
  "user_question": "用户的模糊行研问题",
  "max_rounds": 5,
  "current_round": 2,
  "history": [
    {"round": 1, "action": "search", "input": "...", "output": "..."},
    {"round": 2, "action": "fetch", "input": "https://...", "output": "..."}
  ]
}
```

**DeepSeek 调用**：
- 决策轮：`response_format={"type": "json_object"}`，启用 thinking
- 最终回答轮：关闭 JSON 模式，流式输出

```python
client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[...],
    response_format={"type": "json_object"},
    extra_body={"thinking": {"type": "enabled"}}
)
```

### 4.6 API 层（`backend/api/`）

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/chat` | POST | 接收 `{question, max_rounds?}`，SSE 流式返回 |
| `/api/health` | GET | 健康检查 |

**SSE 事件类型**：

| event | 数据 | 前端展示 |
|-------|------|----------|
| `round_start` | `{round, max_rounds}` | 「第 2/5 轮检索中…」 |
| `action` | `{action, query/url, reasoning}` | 「正在搜索：xxx」 |
| `tool_result` | `{action, preview}` | 结果摘要（可折叠） |
| `answer` | `{content}` | 最终回答（流式追加） |
| `done` | `{}` | 结束 |
| `error` | `{message}` | 错误提示 |

## 5. 前端设计

### 5.1 技术选型

| 项 | 选择 |
|----|------|
| 构建 | Vite + Vue 3（Composition API + `<script setup>`） |
| HTTP | 原生 fetch + SSE |
| 样式 | 纯 CSS，不引入 UI 库 |
| 状态 | 组件内 ref/reactive，不引入 Pinia |

### 5.2 组件划分

```
frontend/src/
├── App.vue
├── components/
│   ├── ChatPanel.vue       # 对话区
│   ├── MessageBubble.vue   # 单条消息
│   ├── ResearchSteps.vue   # 检索过程时间线
│   └── InputBar.vue        # 输入框 + 发送
├── composables/
│   └── useChat.js          # SSE 连接、消息状态
└── api/
    └── chat.js             # POST /api/chat，解析 SSE
```

### 5.3 交互要点

1. 发送：输入非空才可点；请求进行中禁用输入
2. 检索过程：每收到 SSE 事件追加一步，默认展开，完成后可折叠
3. 最终回答：流式追加到助手气泡
4. 设置面板：仅 `max_rounds`（1–10，默认 5），存 localStorage
5. 开发代理：Vite 将 `/api` 代理到 `http://localhost:8000`

## 6. 配置与环境变量

`.env.example`：

```
DEEPSEEK_API_KEY=your_key_here
SERPER_API_KEY=your_key_here
MAX_ROUNDS_DEFAULT=5
```

## 7. 错误处理

- **工具层**：捕获异常，返回结构化错误，不抛到上层
- **Agent 层**：连续 2 轮失败 → 强制 finish
- **API 层**：参数校验失败 → 400；未预期异常 → 500 + SSE error 事件

## 8. 测试（最小集）

- `backend/tests/test_parser.py` — JSON 解析容错
- `backend/tests/test_tools.py` — mock Serper/fetch 响应
- 前端：手动验证，不做单测

## 9. Git 练习章节（`docs/git-exercises.md`）

| 章节 | 时机 | 练习内容 | 对应代码 |
|------|------|----------|----------|
| 第1课：初始化仓库 | 脚手架搭好后 | init、.gitignore、.env.example、首次 commit、GitHub 远程、push | 根目录配置 |
| 第2课：有意义的 commit | 后端 tools 模块 | 原子 commit、commit message、git log/show | `backend/tools/` |
| 第3课：分支开发 | 后端 agent 模块 | feature 分支、合并回 main | `backend/agent/` |
| 第4课：merge 冲突 | agent 完成后 | 两分支改同一文件、手动解决冲突 | `agent/prompts.py` |
| 第5课：撤销与恢复 | 前端开发前 | checkout、restore、reset --soft | 任意文件 |
| 第6课：前端功能分支 | 前端开发 | feature/frontend 分支、GitHub PR 合并 | `frontend/` |
| 第7课：历史与 diff | 项目基本完成后 | git diff、log --graph、blame | 全项目 |
| 第8课：tag 与 release | 第一个可用版本 | git tag v0.1.0、GitHub Release | 全项目 |

每章结构：目标 → 背景 → 步骤（含命令）→ 验证 → 常见错误。

## 10. 不在范围内（YAGNI）

- 用户认证 / 多用户
- 对话历史持久化（刷新即丢失）
- 本地文档检索（仅互联网检索）
- Docker 部署
- 前端 UI 库
- Agent 框架（LangGraph 等）
