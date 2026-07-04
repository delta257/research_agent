# 行研智能体 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建 Vue3 + Python FastAPI 行研智能体 Web 应用，支持 Serper 搜索、URL 抓取、DeepSeek 多轮自主检索，并配套 Git 刻意练习文档。

**Architecture:** 模块化单体 monorepo。`backend/tools/` 封装 Serper 与 fetch；`backend/agent/` 显式 for 循环驱动 LLM JSON 决策；`backend/api/` 通过 SSE 推送检索过程与最终回答；`frontend/` Vue3 聊天界面消费 SSE 事件。

**Tech Stack:** Python 3.11+, FastAPI, uvicorn, httpx, trafilatura, openai SDK, pytest; Vue 3, Vite; DeepSeek API, Serper API

---

## File Map（全部新建）

| 文件 | 职责 |
|------|------|
| `.gitignore` | 忽略 `.env`、`node_modules`、`__pycache__` 等 |
| `.env.example` | API Key 模板 |
| `README.md` | 项目说明与启动命令 |
| `backend/requirements.txt` | Python 依赖 |
| `backend/config.py` | 从环境变量读取配置 |
| `backend/main.py` | FastAPI 入口 |
| `backend/tools/schemas.py` | SearchResult, FetchResult 数据类 |
| `backend/tools/serper_search.py` | Serper 搜索封装 |
| `backend/tools/url_fetch.py` | URL 抓取 + trafilatura 提取 |
| `backend/agent/schemas.py` | RoundDecision, AgentState, HistoryEntry |
| `backend/agent/parser.py` | LLM JSON 输出解析（含 markdown 包裹容错） |
| `backend/agent/prompts.py` | system prompt 与每轮 user prompt |
| `backend/agent/loop.py` | Agent 主循环 + DeepSeek 调用 |
| `backend/api/routes.py` | `/api/health`, `/api/chat` SSE 端点 |
| `backend/tests/test_parser.py` | parser 单元测试 |
| `backend/tests/test_tools.py` | tools mock 单元测试 |
| `docs/git-exercises.md` | 8 课 Git 刻意练习 |
| `frontend/` | Vite + Vue3 全套前端文件 |

---

### Task 1: 项目脚手架与根目录配置

**Files:**
- Create: `.gitignore`
- Create: `.env.example`
- Create: `README.md`
- Create: `backend/requirements.txt`
- Create: `backend/config.py`

- [ ] **Step 1: 创建 `.gitignore`**

```gitignore
# Python
__pycache__/
*.py[cod]
.venv/
venv/
.env

# Node
node_modules/
frontend/dist/

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```

- [ ] **Step 2: 创建 `.env.example`**

```
DEEPSEEK_API_KEY=your_key_here
SERPER_API_KEY=your_key_here
MAX_ROUNDS_DEFAULT=5
```

- [ ] **Step 3: 创建 `backend/requirements.txt`**

```
fastapi>=0.110.0
uvicorn[standard]>=0.27.0
httpx>=0.27.0
trafilatura>=1.8.0
openai>=1.30.0
python-dotenv>=1.0.0
pytest>=8.0.0
pytest-asyncio>=0.23.0
```

- [ ] **Step 4: 创建 `backend/config.py`**

```python
import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
SERPER_API_KEY = os.environ.get("SERPER_API_KEY", "")
MAX_ROUNDS_DEFAULT = int(os.environ.get("MAX_ROUNDS_DEFAULT", "5"))
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-v4-pro"
```

- [ ] **Step 5: 创建 `README.md`**

```markdown
# 行研智能体

Vue3 + Python FastAPI 行业研究智能体。接收模糊行研问题，自主多轮 Serper 搜索与网页抓取，DeepSeek 汇总回答。

## 环境要求

- Python 3.11+
- Node.js 18+

## 后端启动

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env   # 填入真实 API Key
uvicorn main:app --reload --port 8000
```

## 前端启动

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 http://localhost:5173

## Git 练习

见 [docs/git-exercises.md](docs/git-exercises.md)
```

- [ ] **Step 6: 复制环境变量文件**

```bash
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY 和 SERPER_API_KEY
```

- [ ] **Step 7: Commit（Git 第1课续：脚手架 commit）**

```bash
git add .gitignore .env.example README.md backend/requirements.txt backend/config.py
git commit -m "chore: add project scaffold and config"
```

---

### Task 2: 工具层数据模型

**Files:**
- Create: `backend/tools/__init__.py`（空文件）
- Create: `backend/tools/schemas.py`

- [ ] **Step 1: 创建 `backend/tools/schemas.py`**

```python
from dataclasses import dataclass, field


@dataclass
class SearchResult:
    title: str
    snippet: str
    link: str


@dataclass
class SearchResponse:
    results: list[SearchResult] = field(default_factory=list)
    error: str | None = None


@dataclass
class FetchResult:
    url: str
    title: str
    content: str
    error: str | None = None
```

- [ ] **Step 2: Commit**

```bash
git add backend/tools/
git commit -m "feat(tools): add SearchResult and FetchResult schemas"
```

---

### Task 3: Serper 搜索工具（TDD）

**Files:**
- Create: `backend/tests/__init__.py`（空文件）
- Create: `backend/tests/test_tools.py`
- Create: `backend/tools/serper_search.py`

- [ ] **Step 1: 写失败测试**

创建 `backend/tests/test_tools.py`：

```python
from unittest.mock import patch, MagicMock
from tools.serper_search import search


@patch("tools.serper_search.httpx.post")
def test_search_returns_results(mock_post):
    mock_post.return_value = MagicMock(
        status_code=200,
        json=lambda: {
            "organic": [
                {"title": "T1", "snippet": "S1", "link": "https://a.com"},
                {"title": "T2", "snippet": "S2", "link": "https://b.com"},
            ]
        },
    )
    resp = search("新能源车 2025")
    assert resp.error is None
    assert len(resp.results) == 2
    assert resp.results[0].title == "T1"
    assert resp.results[0].link == "https://a.com"


@patch("tools.serper_search.httpx.post")
def test_search_api_error_returns_empty(mock_post):
    mock_post.return_value = MagicMock(status_code=500, text="Server Error")
    resp = search("test query")
    assert resp.results == []
    assert resp.error is not None
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd backend
pip install -r requirements.txt
pytest tests/test_tools.py::test_search_returns_results -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'tools.serper_search'`

- [ ] **Step 3: 实现 `backend/tools/serper_search.py`**

```python
import httpx
from config import SERPER_API_KEY
from tools.schemas import SearchResult, SearchResponse

SERPER_URL = "https://google.serper.dev/search"
TOP_N = 5


def search(query: str) -> SearchResponse:
    if not SERPER_API_KEY:
        return SearchResponse(results=[], error="SERPER_API_KEY not configured")

    try:
        resp = httpx.post(
            SERPER_URL,
            headers={"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"},
            json={"q": query, "num": TOP_N},
            timeout=15.0,
        )
        if resp.status_code != 200:
            return SearchResponse(results=[], error=f"Serper API error: {resp.status_code}")

        organic = resp.json().get("organic", [])[:TOP_N]
        results = [
            SearchResult(title=item.get("title", ""), snippet=item.get("snippet", ""), link=item.get("link", ""))
            for item in organic
        ]
        return SearchResponse(results=results)
    except Exception as e:
        return SearchResponse(results=[], error=str(e))
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd backend
pytest tests/test_tools.py::test_search_returns_results tests/test_tools.py::test_search_api_error_returns_empty -v
```

Expected: 2 passed

- [ ] **Step 5: Commit（Git 第2课：原子 commit）**

```bash
git add backend/tools/serper_search.py backend/tests/
git commit -m "feat(tools): add Serper search with error handling"
```

---

### Task 4: URL Fetch 工具（TDD）

**Files:**
- Modify: `backend/tests/test_tools.py`（追加测试）
- Create: `backend/tools/url_fetch.py`

- [ ] **Step 1: 追加失败测试到 `backend/tests/test_tools.py`**

```python
from unittest.mock import patch, MagicMock
from tools.url_fetch import fetch


@patch("tools.url_fetch.trafilatura.extract")
@patch("tools.url_fetch.trafilatura.extract_metadata")
@patch("tools.url_fetch.httpx.get")
def test_fetch_returns_content(mock_get, mock_meta, mock_extract):
    mock_get.return_value = MagicMock(status_code=200, text="<html>body</html>", raise_for_status=lambda: None)
    mock_meta.return_value = MagicMock(title="Page Title")
    mock_extract.return_value = "Article body text here."
    result = fetch("https://example.com/article")
    assert result.error is None
    assert result.title == "Page Title"
    assert "Article body" in result.content


@patch("tools.url_fetch.httpx.get")
def test_fetch_timeout_returns_error(mock_get):
    import httpx
    mock_get.side_effect = httpx.TimeoutException("timeout")
    result = fetch("https://slow.example.com")
    assert result.content == ""
    assert result.error is not None
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd backend
pytest tests/test_tools.py::test_fetch_returns_content -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: 实现 `backend/tools/url_fetch.py`**

```python
import httpx
import trafilatura
from tools.schemas import FetchResult

MAX_CONTENT_LEN = 3000
TIMEOUT = 10.0


def fetch(url: str) -> FetchResult:
    try:
        resp = httpx.get(url, timeout=TIMEOUT, follow_redirects=True)
        resp.raise_for_status()
        html = resp.text
        meta = trafilatura.extract_metadata(html)
        title = meta.title if meta and meta.title else url
        content = trafilatura.extract(html) or ""
        if len(content) > MAX_CONTENT_LEN:
            content = content[:MAX_CONTENT_LEN] + "..."
        if not content:
            return FetchResult(url=url, title=title, content="", error="Failed to extract content")
        return FetchResult(url=url, title=title, content=content)
    except Exception as e:
        return FetchResult(url=url, title="", content="", error=str(e))
```

- [ ] **Step 4: 运行全部 tools 测试**

```bash
cd backend
pytest tests/test_tools.py -v
```

Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add backend/tools/url_fetch.py backend/tests/test_tools.py
git commit -m "feat(tools): add URL fetch with trafilatura extraction"
```

---

### Task 5: Agent JSON 解析器（TDD）

**Files:**
- Create: `backend/agent/__init__.py`（空文件）
- Create: `backend/tests/test_parser.py`
- Create: `backend/agent/parser.py`

- [ ] **Step 1: 写失败测试 `backend/tests/test_parser.py`**

```python
import pytest
from agent.parser import parse_decision


def test_parse_valid_json():
    raw = '{"action": "search", "reasoning": "broad search", "query": "EV market 2025"}'
    d = parse_decision(raw)
    assert d.action == "search"
    assert d.query == "EV market 2025"
    assert d.reasoning == "broad search"


def test_parse_json_wrapped_in_markdown():
    raw = '```json\n{"action": "fetch", "reasoning": "read source", "url": "https://a.com"}\n```'
    d = parse_decision(raw)
    assert d.action == "fetch"
    assert d.url == "https://a.com"


def test_parse_invalid_json_raises():
    with pytest.raises(ValueError):
        parse_decision("not json at all")
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd backend
pytest tests/test_parser.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: 创建 `backend/agent/schemas.py`**

```python
from dataclasses import dataclass, field


@dataclass
class RoundDecision:
    action: str  # "search" | "fetch" | "finish"
    reasoning: str = ""
    query: str = ""
    url: str = ""
    summary: str = ""


@dataclass
class HistoryEntry:
    round: int
    action: str
    input: str
    output: str


@dataclass
class AgentState:
    user_question: str
    max_rounds: int
    current_round: int = 0
    history: list[HistoryEntry] = field(default_factory=list)
    consecutive_failures: int = 0
```

- [ ] **Step 4: 实现 `backend/agent/parser.py`**

```python
import json
import re
from agent.schemas import RoundDecision

VALID_ACTIONS = {"search", "fetch", "finish"}


def parse_decision(raw: str) -> RoundDecision:
    text = raw.strip()
    md_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if md_match:
        text = md_match.group(1).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}") from e

    action = data.get("action", "")
    if action not in VALID_ACTIONS:
        raise ValueError(f"Invalid action: {action}")

    if action == "search" and not data.get("query"):
        raise ValueError("search action requires query")
    if action == "fetch" and not data.get("url"):
        raise ValueError("fetch action requires url")

    return RoundDecision(
        action=action,
        reasoning=data.get("reasoning", ""),
        query=data.get("query", ""),
        url=data.get("url", ""),
        summary=data.get("summary", ""),
    )
```

- [ ] **Step 5: 运行测试确认通过**

```bash
cd backend
pytest tests/test_parser.py -v
```

Expected: 3 passed

- [ ] **Step 6: Commit**

```bash
git add backend/agent/schemas.py backend/agent/parser.py backend/tests/test_parser.py
git commit -m "feat(agent): add decision parser and agent schemas"
```

---

### Task 6: Agent Prompts

**Files:**
- Create: `backend/agent/prompts.py`

> **Git 第3课：** 开始前创建分支 `git checkout -b feature/agent-loop`

- [ ] **Step 1: 创建 `backend/agent/prompts.py`**

```python
SYSTEM_PROMPT = """你是一位专业的行业研究助手。用户会提出模糊的行研问题，你需要通过多轮互联网检索来收集信息。

每轮你必须输出一个 JSON 对象（不要 markdown 包裹），格式：
{
  "action": "search" | "fetch" | "finish",
  "reasoning": "简短说明为什么选择此动作",
  "query": "search 时的关键词（action=search 时必填）",
  "url": "fetch 时的网址（action=fetch 时必填）",
  "summary": "finish 时说明信息是否充分"
}

规则：
1. 第一轮通常用 search 做广泛搜索
2. 看到搜索结果中有价值的具体 URL，用 fetch 深入阅读
3. 信息足够回答用户问题时，用 finish 停止检索
4. 关键词应具体、有针对性，适合 Google 搜索
5. 只输出 JSON，不要其他文字"""


def build_round_prompt(question: str, round_num: int, max_rounds: int, history_summary: str) -> str:
    return f"""用户问题：{question}

当前：第 {round_num}/{max_rounds} 轮

已收集信息：
{history_summary if history_summary else "（尚无）"}

请决定下一步动作（search / fetch / finish），输出 JSON。"""


def build_answer_prompt(question: str, history_summary: str) -> str:
    return f"""用户问题：{question}

以下是你通过多轮检索收集的信息：
{history_summary}

请基于以上信息，撰写一份结构清晰的行业研究报告式回答。包含：
- 核心观点摘要
- 关键数据与事实
- 趋势分析
- 信息来源说明

如果信息不足，明确说明局限性。"""
```

- [ ] **Step 2: Commit**

```bash
git add backend/agent/prompts.py
git commit -m "feat(agent): add system and round prompts"
```

---

### Task 7: Agent 主循环

**Files:**
- Create: `backend/agent/loop.py`

- [ ] **Step 1: 创建 `backend/agent/loop.py`**

```python
import json
from typing import AsyncGenerator, Callable
from openai import OpenAI

from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL
from agent.schemas import AgentState, HistoryEntry, RoundDecision
from agent.parser import parse_decision
from agent.prompts import SYSTEM_PROMPT, build_round_prompt, build_answer_prompt
from tools.serper_search import search
from tools.url_fetch import fetch

EventCallback = Callable[[str, dict], None]


def _format_history(history: list[HistoryEntry]) -> str:
    lines = []
    for h in history:
        lines.append(f"[第{h.round}轮 {h.action}] 输入: {h.input}\n结果: {h.output[:500]}")
    return "\n\n".join(lines)


def _execute_tool(decision: RoundDecision) -> tuple[str, str, bool]:
    """Returns (input_str, output_str, success)."""
    if decision.action == "search":
        resp = search(decision.query)
        if resp.error:
            return decision.query, f"搜索失败: {resp.error}", False
        output = json.dumps(
            [{"title": r.title, "snippet": r.snippet, "link": r.link} for r in resp.results],
            ensure_ascii=False,
        )
        return decision.query, output, True

    if decision.action == "fetch":
        result = fetch(decision.url)
        if result.error:
            return decision.url, f"抓取失败: {result.error}", False
        output = json.dumps({"title": result.title, "content": result.content}, ensure_ascii=False)
        return decision.url, output, True

    return "", "", True


def run_agent_loop(
    question: str,
    max_rounds: int,
    on_event: EventCallback | None = None,
) -> str:
    """同步版 Agent 循环，返回最终回答文本。on_event 用于 SSE 推送。"""
    client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
    state = AgentState(user_question=question, max_rounds=max_rounds)

    def emit(event: str, data: dict):
        if on_event:
            on_event(event, data)

    for round_num in range(1, max_rounds + 1):
        state.current_round = round_num
        emit("round_start", {"round": round_num, "max_rounds": max_rounds})

        history_summary = _format_history(state.history)
        user_prompt = build_round_prompt(question, round_num, max_rounds, history_summary)

        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            extra_body={"thinking": {"type": "enabled"}},
        )
        raw = response.choices[0].message.content or ""
        decision = parse_decision(raw)

        emit("action", {
            "action": decision.action,
            "reasoning": decision.reasoning,
            "query": decision.query,
            "url": decision.url,
        })

        if decision.action == "finish":
            break

        tool_input, tool_output, success = _execute_tool(decision)
        preview = tool_output[:200] + "..." if len(tool_output) > 200 else tool_output
        emit("tool_result", {"action": decision.action, "preview": preview})

        state.history.append(HistoryEntry(
            round=round_num, action=decision.action, input=tool_input, output=tool_output
        ))

        if success:
            state.consecutive_failures = 0
        else:
            state.consecutive_failures += 1
            if state.consecutive_failures >= 2:
                break

    # 生成最终回答（流式）
    history_summary = _format_history(state.history)
    answer_prompt = build_answer_prompt(question, history_summary)

    stream = client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=[
            {"role": "system", "content": "你是一位专业的行业研究助手。"},
            {"role": "user", "content": answer_prompt},
        ],
        stream=True,
    )

    full_answer = []
    for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        if delta:
            full_answer.append(delta)
            emit("answer", {"content": delta})

    return "".join(full_answer)
```

- [ ] **Step 2: 手动冒烟测试（需真实 API Key）**

```bash
cd backend
python -c "
from agent.loop import run_agent_loop
def printer(e, d): print(e, d)
ans = run_agent_loop('2025年新能源车市场趋势', 3, on_event=printer)
print('DONE', len(ans))
"
```

Expected: 打印 round_start / action / tool_result / answer 事件，最终输出回答文本

- [ ] **Step 3: Commit**

```bash
git add backend/agent/loop.py
git commit -m "feat(agent): add multi-round research loop with DeepSeek"
```

- [ ] **Step 4: 合并分支（Git 第3课）**

```bash
git checkout master
git merge feature/agent-loop
git branch -d feature/agent-loop
```

> **Git 第4课（冲突练习）：** 在 master 上改 `prompts.py` 一行，再建 `feature/improve-prompts` 分支改同一文件不同位置，merge 并手动解决冲突。详见 `docs/git-exercises.md` 第4课。

---

### Task 8: FastAPI SSE API 层

**Files:**
- Create: `backend/api/__init__.py`（空文件）
- Create: `backend/api/routes.py`
- Create: `backend/main.py`

- [ ] **Step 1: 创建 `backend/api/routes.py`**

```python
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from config import MAX_ROUNDS_DEFAULT
from agent.loop import run_agent_loop

router = APIRouter(prefix="/api")
executor = ThreadPoolExecutor(max_workers=4)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    max_rounds: int = Field(default=MAX_ROUNDS_DEFAULT, ge=1, le=10)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/chat")
async def chat(req: ChatRequest):
    loop = asyncio.get_event_loop()
    queue: asyncio.Queue = asyncio.Queue()

    def on_event(event: str, data: dict):
        loop.call_soon_threadsafe(queue.put_nowait, (event, data))

    async def event_generator():
        future = loop.run_in_executor(
            executor,
            lambda: run_agent_loop(req.question, req.max_rounds, on_event=on_event),
        )

        while True:
            if future.done() and queue.empty():
                break
            try:
                event, data = await asyncio.wait_for(queue.get(), timeout=0.5)
                yield f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
            except asyncio.TimeoutError:
                if future.done():
                    break

        try:
            future.result()
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'message': str(e)}, ensure_ascii=False)}\n\n"
            return

        yield f"event: done\ndata: {{}}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

- [ ] **Step 2: 创建 `backend/main.py`**

```python
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router

app = FastAPI(title="Research Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
```

- [ ] **Step 3: 启动并测试 health 端点**

```bash
cd backend
uvicorn main:app --reload --port 8000
# 另开终端：
curl http://localhost:8000/api/health
```

Expected: `{"status":"ok"}`

- [ ] **Step 4: 测试 SSE chat 端点**

```bash
curl -N -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "2025年新能源车市场", "max_rounds": 2}'
```

Expected: 流式输出 `event: round_start`, `event: action`, `event: tool_result`, `event: answer`, `event: done`

- [ ] **Step 5: Commit**

```bash
git add backend/api/ backend/main.py
git commit -m "feat(api): add SSE chat endpoint and health check"
```

---

### Task 9: Git 练习文档

**Files:**
- Create: `docs/git-exercises.md`

- [ ] **Step 1: 创建 `docs/git-exercises.md`**

```markdown
# Git 刻意练习 — 行研智能体项目

> 配合项目开发进度，每完成一个模块后做对应章节练习。

---

## 第1课：初始化仓库

**目标：** 创建 Git 仓库，配置忽略规则，完成首次 push 到 GitHub。

**背景：** 版本控制从 `git init` 开始。`.env` 含密钥绝不能入库，用 `.env.example` 作模板。

**步骤：**

1. 确认已有首次 commit（设计 spec 已提交）
2. 创建 `.gitignore` 和 `.env.example`（Task 1 已完成）
3. 复制环境变量：`cp .env.example .env`，填入真实 Key
4. 确认 `.env` 未被跟踪：`git status`（不应出现 `.env`）
5. 在 GitHub 创建空仓库（不要勾选 README）
6. 关联远程并推送：
   ```bash
   git remote add origin git@github.com:YOUR_USER/research-agent.git
   git push -u origin master
   ```

**验证：** GitHub 页面能看到 `docs/superpowers/specs/` 目录。

**常见错误：**
- 把 `.env` 提交上去 → `git rm --cached .env` 后重新 commit
- `push` 被拒 → 检查 SSH key 或改用 HTTPS URL

---

## 第2课：有意义的 commit

**目标：** 练习原子 commit 和规范 commit message。

**背景：** 每个 commit 只做一件事，message 用 `feat:` / `fix:` / `docs:` / `chore:` 前缀。

**步骤：**

1. 完成 Task 3（Serper）后：`git log --oneline -3`
2. 查看某 commit 详情：`git show HEAD`
3. 若两个不相关改动在同一 commit，用 `git reset --soft HEAD~1` 撤销后拆分（Task 13 第5课会练）

**验证：** `git log --oneline` 每条 message 能独立描述一个变更。

**常见错误：**
- message 太模糊如 "update" → 改为 `feat(tools): add Serper search with error handling`

---

## 第3课：分支开发

**目标：** 用 feature 分支开发 agent 模块，再合并回 master。

**背景：** 分支让主分支保持稳定，功能在隔离环境开发。

**步骤：**

1. 创建分支：`git checkout -b feature/agent-loop`
2. 在分支上完成 Task 6、7（prompts + loop）
3. 查看分支：`git branch`
4. 切回 master 合并：`git checkout master && git merge feature/agent-loop`
5. 删除已合并分支：`git branch -d feature/agent-loop`

**验证：** `git log --oneline --graph` 显示 merge 节点。

**常见错误：**
- 在 master 上直接开发 → 习惯先 `git checkout -b feature/xxx`

---

## 第4课：制造并解决 merge 冲突

**目标：** 亲身体验冲突的产生与手动解决。

**背景：** 两人改同一文件同一区域时 Git 无法自动合并。

**步骤：**

1. 在 master 上修改 `backend/agent/prompts.py` 第1行 SYSTEM_PROMPT 末尾加 `# v1`
2. commit：`git commit -am "docs: mark prompts v1 on master"`
3. 创建分支：`git checkout -b feature/improve-prompts`
4. 在同一文件 SYSTEM_PROMPT 末尾加 `# improved`（与 v1 不同内容）
5. commit：`git commit -am "feat: improve system prompt"`
6. 切回 master 合并：`git checkout master && git merge feature/improve-prompts`
7. 看到 CONFLICT 后打开文件，保留两行合并结果，删除 `<<<<<<<` / `=======` / `>>>>>>>` 标记
8. 标记已解决：`git add backend/agent/prompts.py && git commit -m "merge: resolve prompts conflict"`

**验证：** `git log --oneline --graph` 无未解决冲突，文件内容正确。

**常见错误：**
- 忘记删除冲突标记 → 运行后端会语法错误或 prompt 含乱码
- 用 `git merge --abort` 可放弃本次 merge 重来

---

## 第5课：撤销与恢复

**目标：** 掌握 `restore`、`checkout`、`reset --soft`。

**步骤：**

1. 故意改坏 `README.md` 一行
2. 未 stage 时恢复：`git restore README.md`
3. 改坏并 `git add README.md`
4. 取消 stage：`git restore --staged README.md`
5. 做一个 commit 后后悔：`git reset --soft HEAD~1`（改动保留在暂存区）

**验证：** 每步后 `git status` 符合预期。

**常见错误：**
- `git reset --hard` 会丢失未 commit 改动，练习时慎用

---

## 第6课：GitHub Pull Request

**目标：** 走完整 PR 流程合并前端功能。

**步骤：**

1. `git checkout -b feature/frontend`
2. 完成 Task 10–12 前端开发
3. push 分支：`git push -u origin feature/frontend`
4. GitHub 上点 "Compare & pull request"
5. 填写 PR 标题和描述，创建 PR
6. 审查 diff，点击 Merge pull request
7. 本地同步：`git checkout master && git pull origin master`

**验证：** GitHub 显示 PR 已 merged，本地 master 含前端代码。

**常见错误：**
- PR 有冲突 → 本地 merge master 到 feature 分支，解决后 push

---

## 第7课：查看历史与 diff

**目标：** 熟练使用 log、diff、blame。

**步骤：**

1. 图形历史：`git log --oneline --graph --all`
2. 对比最近 3 个 commit：`git diff HEAD~3 HEAD`
3. 查看某文件谁改的：`git blame backend/agent/loop.py`
4. 查看某 commit 改了什么：`git show ad7e717`（替换为实际 hash）

**验证：** 能回答「loop.py 是谁在哪次 commit 引入的」。

---

## 第8课：Tag 与 Release

**目标：** 为第一个可用版本打 tag 并发布 Release。

**步骤：**

1. 确认测试通过、前后端联调 OK
2. 打 tag：`git tag -a v0.1.0 -m "First working research agent"`
3. 推送 tag：`git push origin v0.1.0`
4. GitHub → Releases → Draft a new release → 选 v0.1.0 tag
5. 填写 Release notes（功能列表、启动方式）

**验证：** GitHub Releases 页面有 v0.1.0。

**常见错误：**
- 忘记 push tag → 远程看不到，`git push origin v0.1.0` 单独推
```

- [ ] **Step 2: Commit**

```bash
git add docs/git-exercises.md
git commit -m "docs: add 8-chapter git exercises guide"
```

---

### Task 10: 前端 Vite 脚手架

**Files:**
- Create: `frontend/package.json`, `frontend/vite.config.js`, `frontend/index.html`, `frontend/src/main.js`, `frontend/src/style.css`

> **Git 第5课：** 开始前练习 `git restore` 和 `git reset --soft`（故意改错再恢复）
> **Git 第6课：** `git checkout -b feature/frontend`

- [ ] **Step 1: 初始化 Vue3 项目**

```bash
cd frontend
npm create vite@latest . -- --template vue
npm install
```

- [ ] **Step 2: 配置 `frontend/vite.config.js` 代理**

```javascript
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
```

- [ ] **Step 3: 创建 `frontend/src/style.css` 基础样式**

```css
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: system-ui, sans-serif; background: #f5f5f5; color: #333; }
#app { max-width: 800px; margin: 0 auto; padding: 20px; }
```

- [ ] **Step 4: Commit**

```bash
git add frontend/
git commit -m "chore(frontend): scaffold Vue3 + Vite project"
```

---

### Task 11: 前端 API 层与 useChat

**Files:**
- Create: `frontend/src/api/chat.js`
- Create: `frontend/src/composables/useChat.js`

- [ ] **Step 1: 创建 `frontend/src/api/chat.js`**

```javascript
export async function sendChat(question, maxRounds, onEvent) {
  const resp = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, max_rounds: maxRounds }),
  });

  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status}`);
  }

  const reader = resp.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const parts = buffer.split("\n\n");
    buffer = parts.pop();

    for (const part of parts) {
      const lines = part.split("\n");
      let event = "message";
      let data = {};
      for (const line of lines) {
        if (line.startsWith("event: ")) event = line.slice(7);
        if (line.startsWith("data: ")) data = JSON.parse(line.slice(6));
      }
      onEvent(event, data);
    }
  }
}
```

- [ ] **Step 2: 创建 `frontend/src/composables/useChat.js`**

```javascript
import { ref } from "vue";
import { sendChat } from "../api/chat.js";

export function useChat() {
  const messages = ref([]);
  const loading = ref(false);
  const maxRounds = ref(Number(localStorage.getItem("max_rounds") || 5));

  function setMaxRounds(n) {
    maxRounds.value = n;
    localStorage.setItem("max_rounds", String(n));
  }

  async function send(question) {
    if (!question.trim() || loading.value) return;

    messages.value.push({ role: "user", content: question });
    const assistantMsg = { role: "assistant", content: "", steps: [], stepsCollapsed: false };
    messages.value.push(assistantMsg);
    loading.value = true;

    try {
      await sendChat(question, maxRounds.value, (event, data) => {
        if (event === "round_start") {
          assistantMsg.steps.push({ type: "round", ...data });
        } else if (event === "action") {
          assistantMsg.steps.push({ type: "action", ...data });
        } else if (event === "tool_result") {
          assistantMsg.steps.push({ type: "result", ...data });
        } else if (event === "answer") {
          assistantMsg.content += data.content;
        } else if (event === "error") {
          assistantMsg.content = `错误: ${data.message}`;
        }
      });
      assistantMsg.stepsCollapsed = true;
    } catch (e) {
      assistantMsg.content = `请求失败: ${e.message}`;
    } finally {
      loading.value = false;
    }
  }

  return { messages, loading, maxRounds, setMaxRounds, send };
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/api/ frontend/src/composables/
git commit -m "feat(frontend): add SSE chat API and useChat composable"
```

---

### Task 12: 前端 UI 组件

**Files:**
- Create: `frontend/src/components/ChatPanel.vue`
- Create: `frontend/src/components/MessageBubble.vue`
- Create: `frontend/src/components/ResearchSteps.vue`
- Create: `frontend/src/components/InputBar.vue`
- Modify: `frontend/src/App.vue`

- [ ] **Step 1: 创建 `frontend/src/components/ResearchSteps.vue`**

```vue
<script setup>
defineProps({ steps: Array, collapsed: Boolean });
defineEmits(["toggle"]);
</script>

<template>
  <div class="steps" v-if="steps.length">
    <button class="toggle" @click="$emit('toggle')">
      {{ collapsed ? "▶ 检索过程" : "▼ 检索过程" }} ({{ steps.length }} 步)
    </button>
    <ol v-show="!collapsed">
      <li v-for="(s, i) in steps" :key="i">
        <span v-if="s.type === 'round'">第 {{ s.round }}/{{ s.max_rounds }} 轮</span>
        <span v-else-if="s.type === 'action'">
          {{ s.action === 'search' ? '🔍 搜索' : '📄 抓取' }}: {{ s.query || s.url }}
          <em v-if="s.reasoning"> — {{ s.reasoning }}</em>
        </span>
        <span v-else-if="s.type === 'result'">{{ s.preview }}</span>
      </li>
    </ol>
  </div>
</template>

<style scoped>
.steps { background: #f0f0f0; border-radius: 8px; padding: 8px 12px; margin-bottom: 8px; font-size: 0.85em; }
.toggle { background: none; border: none; cursor: pointer; font-weight: 600; padding: 0; }
ol { margin-top: 8px; padding-left: 20px; }
li { margin-bottom: 4px; }
em { color: #666; }
</style>
```

- [ ] **Step 2: 创建 `frontend/src/components/MessageBubble.vue`**

```vue
<script setup>
import ResearchSteps from "./ResearchSteps.vue";
defineProps({ message: Object });
defineEmits(["toggleSteps"]);
</script>

<template>
  <div :class="['bubble', message.role]">
    <strong>{{ message.role === 'user' ? '你' : '助手' }}</strong>
    <ResearchSteps
      v-if="message.role === 'assistant' && message.steps?.length"
      :steps="message.steps"
      :collapsed="message.stepsCollapsed"
      @toggle="$emit('toggleSteps')"
    />
    <p v-if="message.content">{{ message.content }}</p>
    <p v-else-if="message.role === 'assistant'" class="typing">检索中...</p>
  </div>
</template>

<style scoped>
.bubble { padding: 12px 16px; border-radius: 12px; margin-bottom: 12px; max-width: 90%; }
.user { background: #dbeafe; align-self: flex-end; margin-left: auto; }
.assistant { background: #fff; border: 1px solid #e5e5e5; }
.typing { color: #999; font-style: italic; }
</style>
```

- [ ] **Step 3: 创建 `frontend/src/components/ChatPanel.vue`**

```vue
<script setup>
import MessageBubble from "./MessageBubble.vue";
defineProps({ messages: Array });
</script>

<template>
  <div class="chat-panel">
    <MessageBubble
      v-for="(msg, i) in messages"
      :key="i"
      :message="msg"
      @toggleSteps="msg.stepsCollapsed = !msg.stepsCollapsed"
    />
  </div>
</template>

<style scoped>
.chat-panel { display: flex; flex-direction: column; min-height: 400px; padding: 16px 0; }
</style>
```

- [ ] **Step 4: 创建 `frontend/src/components/InputBar.vue`**

```vue
<script setup>
import { ref } from "vue";
const props = defineProps({ loading: Boolean });
const emit = defineEmits(["send"]);
const input = ref("");

function submit() {
  if (!input.value.trim() || props.loading) return;
  emit("send", input.value);
  input.value = "";
}
</script>

<template>
  <div class="input-bar">
    <input v-model="input" placeholder="输入行研问题..." :disabled="loading" @keyup.enter="submit" />
    <button :disabled="loading || !input.trim()" @click="submit">
      {{ loading ? "检索中..." : "发送" }}
    </button>
  </div>
</template>

<style scoped>
.input-bar { display: flex; gap: 8px; }
input { flex: 1; padding: 10px 14px; border: 1px solid #ccc; border-radius: 8px; font-size: 1em; }
button { padding: 10px 20px; background: #2563eb; color: #fff; border: none; border-radius: 8px; cursor: pointer; }
button:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
```

- [ ] **Step 5: 更新 `frontend/src/App.vue`**

```vue
<script setup>
import { ref } from "vue";
import ChatPanel from "./components/ChatPanel.vue";
import InputBar from "./components/InputBar.vue";
import { useChat } from "./composables/useChat.js";

const { messages, loading, maxRounds, setMaxRounds, send } = useChat();
const showSettings = ref(false);
</script>

<template>
  <header>
    <h1>行研智能体</h1>
    <button class="settings-btn" @click="showSettings = !showSettings">⚙</button>
  </header>
  <div v-if="showSettings" class="settings">
    <label>最大检索轮次 (1-10)：
      <input type="number" min="1" max="10" :value="maxRounds" @change="setMaxRounds(Number($event.target.value))" />
    </label>
  </div>
  <ChatPanel :messages="messages" />
  <InputBar :loading="loading" @send="send" />
</template>

<style scoped>
header { display: flex; justify-content: space-between; align-items: center; }
h1 { font-size: 1.4em; }
.settings-btn { background: none; border: none; font-size: 1.4em; cursor: pointer; }
.settings { background: #fff; border: 1px solid #e5e5e5; border-radius: 8px; padding: 12px; margin-bottom: 12px; }
</style>
```

- [ ] **Step 6: 端到端手动测试**

```bash
# 终端1
cd backend && uvicorn main:app --reload --port 8000
# 终端2
cd frontend && npm run dev
```

浏览器打开 http://localhost:5173，输入「2025年新能源车市场趋势」，确认：
- 检索步骤实时显示
- 最终回答流式输出
- 设置面板可改 max_rounds

- [ ] **Step 7: Commit 并合并前端分支（Git 第6课 PR 流程）**

```bash
git add frontend/src/
git commit -m "feat(frontend): add chat UI with research steps timeline"
git checkout master
git merge feature/frontend
git branch -d feature/frontend
# 推送到 GitHub 后可在 GitHub 上走 PR 流程（练习第6课）
```

---

### Task 13: 收尾 — 测试、Tag、Push

**Files:**
- Modify: `README.md`（如有必要补充）

- [ ] **Step 1: 运行全部后端测试**

```bash
cd backend
pytest tests/ -v
```

Expected: 全部 passed（7 tests）

- [ ] **Step 2: Git 第7课 — 查看历史**

```bash
git log --oneline --graph
git diff HEAD~3 HEAD
```

- [ ] **Step 3: Git 第8课 — 打 tag 并推送**

```bash
git tag v0.1.0
git push -u origin master
git push origin v0.1.0
# 在 GitHub 上创建 Release v0.1.0
```

- [ ] **Step 4: Commit plan 文件本身**

```bash
git add docs/superpowers/plans/2026-07-04-research-agent.md
git commit -m "docs: add implementation plan"
```

---

## Spec Coverage Checklist

| Spec 要求 | 对应 Task |
|-----------|-----------|
| Serper 搜索 top 5 | Task 3 |
| URL fetch + trafilatura + 3000字截断 | Task 4 |
| LLM JSON 决策 search/fetch/finish | Task 5, 7 |
| 停止条件（finish / max_rounds / 连续2轮失败） | Task 7 |
| DeepSeek deepseek-v4-pro + thinking | Task 7 |
| SSE 事件 round_start/action/tool_result/answer/done/error | Task 8 |
| Vue3 聊天 + 检索时间线 + max_rounds 设置 | Task 11, 12 |
| .env.example / .gitignore | Task 1 |
| test_parser + test_tools | Task 3, 4, 5 |
| docs/git-exercises.md 8课 | Task 9 |
| Vite /api 代理 | Task 10 |

## Placeholder Scan

- [x] 无 TBD / TODO
- [x] 每步含完整代码或命令
- [x] 类型名一致：RoundDecision, AgentState, SearchResponse, FetchResult 全计划统一
