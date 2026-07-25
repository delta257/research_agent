# 手动切换模型 + Ollama Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让用户在输入栏手动切换 DeepSeek / Ollama 本地模型，选择全局持久化，Agent 循环与最终回答共用所选模型。

**Architecture:** 后端新增 `llm/` Provider 工厂与模型目录探测；`GET /api/models` 聚合 DeepSeek 固定项与 Ollama `/api/tags`；`POST /api/chat` 接收 `provider`+`model` 并传入 `run_agent_loop`。前端 InputBar 增加分组下拉，`localStorage` 键 `research-agent:model` 持久化选型。

**Tech Stack:** 现有 FastAPI + OpenAI SDK + httpx + pytest；Vue 3 Composition API；Ollama OpenAI 兼容端点 `{OLLAMA_BASE_URL}/v1`。

## Global Constraints

- Provider 仅 `deepseek` | `ollama`（不做其他云端）
- Ollama 地址仅 `.env`：`OLLAMA_BASE_URL`，默认 `http://localhost:11434`（不含 `/v1`）
- `provider=ollama` 时 `model` 必填，否则 HTTP 400
- Ollama 连不上或模型不在本地列表 → SSE `error`，不静默回退 DeepSeek
- Ollama 探测失败时前端仍可选 DeepSeek；Ollama 分组显示「不可用」
- 不做设置页、按消息选模型、SSE token 事件模型改造
- DeepSeek 专用参数（如 `extra_body.thinking`）仅在 `provider=deepseek` 时传入
- 测试在 `backend/` 目录下运行：`pytest tests/... -v`

---

## File Map

| 文件 | 职责 |
|------|------|
| `backend/config.py` | 增加 `OLLAMA_BASE_URL` |
| `.env.example` | 增加 `OLLAMA_BASE_URL` 模板 |
| `backend/llm/__init__.py` | 包初始化（可空） |
| `backend/llm/provider.py` | `get_llm_client(provider)` → `(OpenAI, default_model)`；解析最终 model |
| `backend/llm/models_catalog.py` | 探测 Ollama tags；组装 `/api/models` 响应；校验 ollama 模型是否存在 |
| `backend/agent/loop.py` | 接收 `provider`/`model`；经工厂取 client；DeepSeek 特有参数条件化 |
| `backend/api/routes.py` | `GET /api/models`；`ChatRequest` 扩展；chat 预检与传参 |
| `backend/tests/test_provider.py` | Provider 工厂单元测试 |
| `backend/tests/test_models_catalog.py` | 模型目录探测（mock httpx） |
| `backend/tests/test_models_api.py` | `/api/models` 与 chat 校验 API 测试 |
| `frontend/src/api/models.js` | `fetchModels()` |
| `frontend/src/api/chat.js` | `sendChat` 增加 `provider`/`model` |
| `frontend/src/composables/useModelPreference.js` | 列表加载、选型、localStorage、回退 |
| `frontend/src/components/InputBar.vue` | 模型下拉 UI |
| `frontend/src/App.vue` | 接入 preference，传给 InputBar / send |
| `frontend/src/composables/useChat.js` | `send` 接收并转发 provider/model |

---

### Task 1: Config + LLM Provider 工厂

**Files:**
- Modify: `backend/config.py`
- Modify: `.env.example`
- Create: `backend/llm/__init__.py`
- Create: `backend/llm/provider.py`
- Test: `backend/tests/test_provider.py`

**Interfaces:**
- Consumes: `config.DEEPSEEK_*`, `config.OLLAMA_BASE_URL`
- Produces:
  - `get_llm_client(provider: str) -> tuple[OpenAI, str]`  
    返回 `(client, provider_default_model)`。`provider` 非法时 `ValueError`。
  - `resolve_model(provider: str, model: str | None) -> str`  
    deepseek 缺省 → `DEEPSEEK_MODEL`；ollama 缺省/空 → `ValueError`。

- [ ] **Step 1: Write the failing test**

创建 `backend/tests/test_provider.py`：

```python
import pytest
from llm.provider import get_llm_client, resolve_model


def test_resolve_model_deepseek_default():
    assert resolve_model("deepseek", None) == "deepseek-v4-pro"
    assert resolve_model("deepseek", "") == "deepseek-v4-pro"
    assert resolve_model("deepseek", "deepseek-v4-pro") == "deepseek-v4-pro"


def test_resolve_model_ollama_requires_model():
    with pytest.raises(ValueError, match="model"):
        resolve_model("ollama", None)
    with pytest.raises(ValueError, match="model"):
        resolve_model("ollama", "")


def test_resolve_model_ollama_passthrough():
    assert resolve_model("ollama", "qwen3:14b") == "qwen3:14b"


def test_get_llm_client_deepseek():
    client, default_model = get_llm_client("deepseek")
    assert default_model == "deepseek-v4-pro"
    assert "deepseek" in client.base_url.host or "deepseek" in str(client.base_url)


def test_get_llm_client_ollama():
    client, default_model = get_llm_client("ollama")
    assert default_model == ""
    base = str(client.base_url)
    assert base.rstrip("/").endswith("/v1")


def test_get_llm_client_invalid():
    with pytest.raises(ValueError):
        get_llm_client("openai")
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd backend
pytest tests/test_provider.py -v
```

Expected: FAIL（`ModuleNotFoundError` 或 import 失败）

- [ ] **Step 3: Update config and .env.example**

在 `backend/config.py` 末尾增加：

```python
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
```

在 `.env.example` 增加一行：

```
OLLAMA_BASE_URL=http://localhost:11434
```

- [ ] **Step 4: Write minimal implementation**

创建空文件 `backend/llm/__init__.py`。

创建 `backend/llm/provider.py`：

```python
from openai import OpenAI

from config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    OLLAMA_BASE_URL,
)

VALID_PROVIDERS = ("deepseek", "ollama")


def resolve_model(provider: str, model: str | None) -> str:
    if provider not in VALID_PROVIDERS:
        raise ValueError(f"不支持的 provider: {provider}")
    if provider == "deepseek":
        return model if model else DEEPSEEK_MODEL
    if not model:
        raise ValueError("使用 ollama 时必须提供 model")
    return model


def get_llm_client(provider: str) -> tuple[OpenAI, str]:
    if provider == "deepseek":
        return (
            OpenAI(api_key=DEEPSEEK_API_KEY or "missing", base_url=DEEPSEEK_BASE_URL),
            DEEPSEEK_MODEL,
        )
    if provider == "ollama":
        return (
            OpenAI(api_key="ollama", base_url=f"{OLLAMA_BASE_URL}/v1"),
            "",
        )
    raise ValueError(f"不支持的 provider: {provider}")
```

- [ ] **Step 5: Run test to verify it passes**

Run:

```bash
cd backend
pytest tests/test_provider.py -v
```

Expected: PASS（全部绿）

- [ ] **Step 6: Commit**

```bash
git add backend/config.py .env.example backend/llm/__init__.py backend/llm/provider.py backend/tests/test_provider.py
git commit -m "feat(llm): add provider factory for DeepSeek and Ollama"
```

---

### Task 2: Ollama 探测与模型目录

**Files:**
- Create: `backend/llm/models_catalog.py`
- Test: `backend/tests/test_models_catalog.py`

**Interfaces:**
- Consumes: `config.OLLAMA_BASE_URL`, `config.DEEPSEEK_MODEL`, `httpx`
- Produces:
  - `list_models() -> dict` — 符合规格 §4.1 的 JSON 结构
  - `validate_ollama_model(model: str) -> tuple[bool, str]` — `(True, "")` 或 `(False, 中文错误信息)`

- [ ] **Step 1: Write the failing test**

创建 `backend/tests/test_models_catalog.py`：

```python
from unittest.mock import MagicMock, patch

from llm.models_catalog import list_models, validate_ollama_model


def test_list_models_ollama_unavailable():
    with patch("llm.models_catalog.httpx.get", side_effect=ConnectionError("down")):
        data = list_models()
    assert data["default"] == {"provider": "deepseek", "model": "deepseek-v4-pro"}
    deepseek = next(p for p in data["providers"] if p["id"] == "deepseek")
    ollama = next(p for p in data["providers"] if p["id"] == "ollama")
    assert deepseek["available"] is True
    assert deepseek["models"][0]["id"] == "deepseek-v4-pro"
    assert ollama["available"] is False
    assert ollama["models"] == []
    assert "error" in ollama and ollama["error"]


def test_list_models_ollama_ok():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "models": [
            {"name": "qwen3:14b"},
            {"name": "llama3:8b"},
        ]
    }
    with patch("llm.models_catalog.httpx.get", return_value=mock_resp):
        data = list_models()
    ollama = next(p for p in data["providers"] if p["id"] == "ollama")
    assert ollama["available"] is True
    assert [m["id"] for m in ollama["models"]] == ["qwen3:14b", "llama3:8b"]
    assert "error" not in ollama or not ollama.get("error")


def test_validate_ollama_model_ok():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"models": [{"name": "qwen3:14b"}]}
    with patch("llm.models_catalog.httpx.get", return_value=mock_resp):
        ok, err = validate_ollama_model("qwen3:14b")
    assert ok is True
    assert err == ""


def test_validate_ollama_model_missing():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"models": [{"name": "llama3:8b"}]}
    with patch("llm.models_catalog.httpx.get", return_value=mock_resp):
        ok, err = validate_ollama_model("qwen3:14b")
    assert ok is False
    assert "qwen3:14b" in err or "不在" in err


def test_validate_ollama_model_unreachable():
    with patch("llm.models_catalog.httpx.get", side_effect=ConnectionError("down")):
        ok, err = validate_ollama_model("qwen3:14b")
    assert ok is False
    assert err
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd backend
pytest tests/test_models_catalog.py -v
```

Expected: FAIL（模块不存在）

- [ ] **Step 3: Write minimal implementation**

创建 `backend/llm/models_catalog.py`：

```python
import httpx

from config import DEEPSEEK_MODEL, OLLAMA_BASE_URL

OLLAMA_TIMEOUT = 3.0


def _fetch_ollama_names() -> tuple[list[str] | None, str]:
    """Returns (names, error). names is None on failure."""
    try:
        resp = httpx.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=OLLAMA_TIMEOUT)
        if resp.status_code != 200:
            return None, f"无法连接 Ollama（HTTP {resp.status_code}）"
        names = [m.get("name", "") for m in resp.json().get("models", []) if m.get("name")]
        return names, ""
    except Exception:
        return None, "无法连接 Ollama"


def list_models() -> dict:
    deepseek = {
        "id": "deepseek",
        "label": "DeepSeek",
        "available": True,
        "models": [{"id": DEEPSEEK_MODEL, "label": DEEPSEEK_MODEL}],
    }
    names, err = _fetch_ollama_names()
    if names is None:
        ollama = {
            "id": "ollama",
            "label": "Ollama",
            "available": False,
            "error": err,
            "models": [],
        }
    else:
        ollama = {
            "id": "ollama",
            "label": "Ollama",
            "available": True,
            "models": [{"id": n, "label": n} for n in names],
        }
    return {
        "default": {"provider": "deepseek", "model": DEEPSEEK_MODEL},
        "providers": [deepseek, ollama],
    }


def validate_ollama_model(model: str) -> tuple[bool, str]:
    names, err = _fetch_ollama_names()
    if names is None:
        return False, err or "无法连接 Ollama"
    if model not in names:
        return False, f"本地 Ollama 中不存在模型: {model}"
    return True, ""
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
cd backend
pytest tests/test_models_catalog.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/llm/models_catalog.py backend/tests/test_models_catalog.py
git commit -m "feat(llm): probe Ollama tags for model catalog"
```

---

### Task 3: API — `/api/models` 与 chat 请求校验

**Files:**
- Modify: `backend/api/routes.py`
- Test: `backend/tests/test_models_api.py`

**Interfaces:**
- Consumes: `list_models`, `validate_ollama_model`, `resolve_model`, `run_agent_loop`
- Produces:
  - `GET /api/models` → Task 2 的 dict
  - `ChatRequest.provider: str` 默认 `"deepseek"`
  - `ChatRequest.model: str | None` 默认 `None`
  - 非法 provider / ollama 缺 model → HTTP 400（`{"detail": "..."}`）
  - 合法请求把 `provider`、解析后的 `model` 传入 `run_agent_loop`

- [ ] **Step 1: Write the failing test**

创建 `backend/tests/test_models_api.py`：

```python
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_get_models_shape():
    fake = {
        "default": {"provider": "deepseek", "model": "deepseek-v4-pro"},
        "providers": [
            {
                "id": "deepseek",
                "label": "DeepSeek",
                "available": True,
                "models": [{"id": "deepseek-v4-pro", "label": "deepseek-v4-pro"}],
            },
            {
                "id": "ollama",
                "label": "Ollama",
                "available": False,
                "error": "无法连接 Ollama",
                "models": [],
            },
        ],
    }
    with patch("api.routes.list_models", return_value=fake):
        resp = client.get("/api/models")
    assert resp.status_code == 200
    body = resp.json()
    assert body["default"]["provider"] == "deepseek"
    assert len(body["providers"]) == 2


def test_chat_rejects_invalid_provider():
    resp = client.post(
        "/api/chat",
        json={"question": "hello", "provider": "openai", "model": "gpt"},
    )
    assert resp.status_code == 400


def test_chat_rejects_ollama_without_model():
    resp = client.post(
        "/api/chat",
        json={"question": "hello", "provider": "ollama"},
    )
    assert resp.status_code == 400


def test_chat_defaults_to_deepseek(monkeypatch):
    called = {}

    def fake_loop(question, max_rounds, on_event=None, provider="deepseek", model=None):
        called["provider"] = provider
        called["model"] = model
        if on_event:
            on_event("answer", {"content": "ok"})
        return "ok"

    with patch("api.routes.run_agent_loop", side_effect=fake_loop):
        with client.stream("POST", "/api/chat", json={"question": "hello"}) as resp:
            assert resp.status_code == 200
            list(resp.iter_bytes())
    assert called["provider"] == "deepseek"
    assert called["model"] == "deepseek-v4-pro"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd backend
pytest tests/test_models_api.py -v
```

Expected: FAIL（`/api/models` 404 或 chat 未校验）

- [ ] **Step 3: Update `backend/api/routes.py`**

完整替换为（保留现有 SSE 逻辑，扩展字段与预检）：

```python
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from config import MAX_ROUNDS_DEFAULT
from agent.loop import run_agent_loop
from llm.models_catalog import list_models, validate_ollama_model
from llm.provider import VALID_PROVIDERS, resolve_model

router = APIRouter(prefix="/api")
executor = ThreadPoolExecutor(max_workers=4)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    max_rounds: int = Field(default=MAX_ROUNDS_DEFAULT, ge=1, le=10)
    provider: str = Field(default="deepseek")
    model: str | None = Field(default=None)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/models")
def models():
    return list_models()


@router.post("/chat")
async def chat(req: ChatRequest):
    if req.provider not in VALID_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"不支持的 provider: {req.provider}")
    try:
        model = resolve_model(req.provider, req.model)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    if req.provider == "ollama":
        ok, err = validate_ollama_model(model)
        if not ok:
            # 规格：以 SSE error 返回，不静默回退
            async def err_gen():
                yield f"event: error\ndata: {json.dumps({'message': err}, ensure_ascii=False)}\n\n"
            return StreamingResponse(err_gen(), media_type="text/event-stream")

    loop = asyncio.get_event_loop()
    queue: asyncio.Queue = asyncio.Queue()

    def on_event(event: str, data: dict):
        loop.call_soon_threadsafe(queue.put_nowait, (event, data))

    async def event_generator():
        future = loop.run_in_executor(
            executor,
            lambda: run_agent_loop(
                req.question,
                req.max_rounds,
                on_event=on_event,
                provider=req.provider,
                model=model,
            ),
        )

        while True:
            try:
                event, data = await asyncio.wait_for(queue.get(), timeout=0.5)
                yield f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
            except asyncio.TimeoutError:
                if future.done():
                    await asyncio.sleep(0.1)
                    while not queue.empty():
                        event, data = queue.get_nowait()
                        yield f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
                    break

        try:
            future.result()
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'message': str(e)}, ensure_ascii=False)}\n\n"
            return

        yield f"event: done\ndata: {{}}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

注意：本步会暂时让 `run_agent_loop(..., provider=, model=)` 签名不匹配——若测试因 `TypeError` 失败，先在 Task 4 之前于 `loop.py` 增加可选参数占位（见 Step 3b）。

- [ ] **Step 3b: 若需要，给 `run_agent_loop` 加签名占位**

在 `backend/agent/loop.py` 的 `run_agent_loop` 签名临时改为（实现仍用 DeepSeek，下一 Task 再接工厂）：

```python
def run_agent_loop(
    question: str,
    max_rounds: int,
    on_event: EventCallback | None = None,
    provider: str = "deepseek",
    model: str | None = None,
) -> str:
```

（函数体暂不使用 `provider`/`model`，避免本 Task 的 API 测试因签名炸掉。）

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
cd backend
pytest tests/test_models_api.py tests/test_provider.py tests/test_models_catalog.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/api/routes.py backend/agent/loop.py backend/tests/test_models_api.py
git commit -m "feat(api): add /api/models and chat provider/model params"
```

---

### Task 4: Agent Loop 接入所选模型

**Files:**
- Modify: `backend/agent/loop.py`
- Test: `backend/tests/test_loop_provider.py`

**Interfaces:**
- Consumes: `get_llm_client`, `resolve_model`
- Produces: `run_agent_loop(..., provider="deepseek", model=None)` 决策轮与最终回答均用解析后的 model；仅 deepseek 传 `extra_body={"thinking": {"type": "enabled"}}`；仅 deepseek 检查 API Key

- [ ] **Step 1: Write the failing test**

创建 `backend/tests/test_loop_provider.py`：

```python
from unittest.mock import MagicMock, patch

from agent.loop import run_agent_loop


def _mock_decision_response():
    msg = MagicMock()
    msg.content = '{"action": "finish", "reasoning": "done", "query": "", "url": ""}'
    choice = MagicMock()
    choice.message = msg
    resp = MagicMock()
    resp.choices = [choice]
    return resp


def _mock_answer_stream():
    chunk = MagicMock()
    chunk.choices = [MagicMock()]
    chunk.choices[0].delta.content = "<h1>报告</h1>"
    return iter([chunk])


def test_loop_uses_resolved_ollama_model():
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = [
        _mock_decision_response(),
        _mock_answer_stream(),
    ]
    with patch("agent.loop.get_llm_client", return_value=(fake_client, "")) as get_client:
        with patch("agent.loop.resolve_model", return_value="qwen3:14b") as resolve:
            run_agent_loop("q", 1, provider="ollama", model="qwen3:14b")
    get_client.assert_called_once_with("ollama")
    resolve.assert_called_once_with("ollama", "qwen3:14b")
    # 两次 create：决策 + 回答；model 均为 qwen3:14b
    calls = fake_client.chat.completions.create.call_args_list
    assert calls[0].kwargs["model"] == "qwen3:14b"
    assert calls[1].kwargs["model"] == "qwen3:14b"
    # ollama 不应带 thinking
    assert "extra_body" not in calls[0].kwargs or calls[0].kwargs.get("extra_body") is None


def test_loop_deepseek_keeps_thinking():
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = [
        _mock_decision_response(),
        _mock_answer_stream(),
    ]
    with patch("agent.loop.get_llm_client", return_value=(fake_client, "deepseek-v4-pro")):
        with patch("agent.loop.resolve_model", return_value="deepseek-v4-pro"):
            with patch("agent.loop.DEEPSEEK_API_KEY", "sk-test"):
                run_agent_loop("q", 1, provider="deepseek", model=None)
    decision_kwargs = fake_client.chat.completions.create.call_args_list[0].kwargs
    assert decision_kwargs.get("extra_body") == {"thinking": {"type": "enabled"}}
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd backend
pytest tests/test_loop_provider.py -v
```

Expected: FAIL（仍硬编码 DeepSeek / 未调用工厂）

- [ ] **Step 3: Write minimal implementation**

修改 `backend/agent/loop.py`：

1. 替换顶部导入：删除直接使用的 `OpenAI` 与 `DEEPSEEK_BASE_URL`/`DEEPSEEK_MODEL` 用于建 client；改为：

```python
from config import DEEPSEEK_API_KEY
from llm.provider import get_llm_client, resolve_model
```

2. 更新 `run_agent_loop` 开头：

```python
def run_agent_loop(
    question: str,
    max_rounds: int,
    on_event: EventCallback | None = None,
    provider: str = "deepseek",
    model: str | None = None,
) -> str:
    resolved = resolve_model(provider, model)

    if provider == "deepseek" and (
        not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY == "your_key_here"
    ):
        raise ValueError(
            "未配置 DEEPSEEK_API_KEY。请在项目根目录创建 .env 文件并填入密钥（参考 .env.example）"
        )

    client, _ = get_llm_client(provider)
    state = AgentState(user_question=question, max_rounds=max_rounds)
    # ... emit 与循环不变 ...
```

3. 决策轮 `create` 改为：

```python
        create_kwargs = {
            "model": resolved,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "response_format": {"type": "json_object"},
        }
        if provider == "deepseek":
            create_kwargs["extra_body"] = {"thinking": {"type": "enabled"}}
        response = client.chat.completions.create(**create_kwargs)
```

4. 最终回答流式 `create` 改为使用 `model=resolved`（无 thinking）：

```python
    stream = client.chat.completions.create(
        model=resolved,
        messages=[
            {"role": "system", "content": "你是一位专业的行业研究助手。"},
            {"role": "user", "content": answer_prompt},
        ],
        stream=True,
    )
```

5. 对 LLM 调用的异常：若 `provider == "ollama"`，将连接类错误包装为更明确的中文（可选但推荐）：

```python
# 在 create 外包一层 try/except 不便处处复制时，可仅在函数最外层不捕获；
# routes 已把 Exception 转 SSE。至少保证 raise 的 message 可读，例如：
# raise RuntimeError(f"Ollama 推理失败: {e}") from e
```

YAGNI：若测试未要求包装，保持 `raise` 原错误即可；前端已显示 `data.message`。

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
cd backend
pytest tests/test_loop_provider.py tests/test_models_api.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/agent/loop.py backend/tests/test_loop_provider.py
git commit -m "feat(agent): run loop with selected provider and model"
```

---

### Task 5: 前端 API 与模型偏好 composable

**Files:**
- Create: `frontend/src/api/models.js`
- Modify: `frontend/src/api/chat.js`
- Create: `frontend/src/composables/useModelPreference.js`
- Modify: `frontend/src/composables/useChat.js`

**Interfaces:**
- Consumes: `GET /api/models`, `POST /api/chat`
- Produces:
  - `fetchModels() -> Promise<object>`
  - `sendChat(question, maxRounds, onEvent, { provider, model })`
  - `useModelPreference()` → `{ providers, selected, fallbackNotice, loadingModels, loadModels, selectModel }`
  - `useChat().send(question, { provider, model })`

- [ ] **Step 1: Create `frontend/src/api/models.js`**

```javascript
export async function fetchModels() {
  const resp = await fetch("/api/models");
  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status}`);
  }
  return resp.json();
}
```

- [ ] **Step 2: Update `frontend/src/api/chat.js`**

将 `sendChat` 签名改为：

```javascript
export async function sendChat(question, maxRounds, onEvent, options = {}) {
  const { provider = "deepseek", model = null } = options;
  const body = { question, max_rounds: maxRounds, provider };
  if (model) body.model = model;

  const resp = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  // ... 其余 SSE 解析逻辑保持不变 ...
}
```

- [ ] **Step 3: Create `frontend/src/composables/useModelPreference.js`**

```javascript
import { ref } from "vue";
import { fetchModels } from "../api/models.js";

const STORAGE_KEY = "research-agent:model";

const BUILTIN_DEFAULT = {
  default: { provider: "deepseek", model: "deepseek-v4-pro" },
  providers: [
    {
      id: "deepseek",
      label: "DeepSeek",
      available: true,
      models: [{ id: "deepseek-v4-pro", label: "deepseek-v4-pro" }],
    },
    {
      id: "ollama",
      label: "Ollama",
      available: false,
      error: "无法加载模型列表",
      models: [],
    },
  ],
};

function readStored() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function isSelectable(catalog, provider, model) {
  const p = catalog.providers.find((x) => x.id === provider);
  if (!p || !p.available) return false;
  return p.models.some((m) => m.id === model);
}

export function useModelPreference() {
  const providers = ref(BUILTIN_DEFAULT.providers);
  const selected = ref({ ...BUILTIN_DEFAULT.default });
  const fallbackNotice = ref("");
  const loadingModels = ref(false);

  async function loadModels() {
    loadingModels.value = true;
    fallbackNotice.value = "";
    let catalog = BUILTIN_DEFAULT;
    try {
      catalog = await fetchModels();
      providers.value = catalog.providers;
    } catch {
      providers.value = BUILTIN_DEFAULT.providers;
      fallbackNotice.value = "无法加载模型列表，已使用 DeepSeek 默认项";
    } finally {
      loadingModels.value = false;
    }

    const stored = readStored();
    if (stored && isSelectable(catalog, stored.provider, stored.model)) {
      selected.value = { provider: stored.provider, model: stored.model };
    } else {
      if (stored && (stored.provider !== catalog.default.provider || stored.model !== catalog.default.model)) {
        fallbackNotice.value =
          fallbackNotice.value || "原选模型不可用，已回退到 DeepSeek";
      }
      selected.value = { ...catalog.default };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(selected.value));
    }
  }

  function selectModel(provider, model) {
    selected.value = { provider, model };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(selected.value));
    fallbackNotice.value = "";
  }

  return {
    providers,
    selected,
    fallbackNotice,
    loadingModels,
    loadModels,
    selectModel,
  };
}
```

- [ ] **Step 4: Update `useChat.js` 的 `send`**

将：

```javascript
async function send(question) {
```

改为：

```javascript
async function send(question, { provider = "deepseek", model = null } = {}) {
```

并将：

```javascript
await sendChat(question, maxRounds.value, (event, data) => {
```

改为：

```javascript
await sendChat(question, maxRounds.value, (event, data) => {
```

回调内部不变；调用改为：

```javascript
await sendChat(
  question,
  maxRounds.value,
  (event, data) => { /* 原回调不变 */ },
  { provider, model },
);
```

- [ ] **Step 5: Manual sanity check（无前端单测框架）**

在浏览器 DevTools Console（或临时 `node` 不适用）确认模块可被 Vite 解析：启动前端后打开页面无 import 报错。

Expected: 无模块 404；尚未接 UI 时行为与改前一致（若 App 仍 `send(q)` 无第二参，默认 deepseek）。

- [ ] **Step 6: Commit**

```bash
git add frontend/src/api/models.js frontend/src/api/chat.js frontend/src/composables/useModelPreference.js frontend/src/composables/useChat.js
git commit -m "feat(frontend): add model preference API and storage"
```

---

### Task 6: InputBar 模型选择器与 App 接线

**Files:**
- Modify: `frontend/src/components/InputBar.vue`
- Modify: `frontend/src/App.vue`

**Interfaces:**
- Consumes: `useModelPreference`, `useChat().send`
- Produces: 输入栏分组下拉；loading 时禁用；页面加载调用 `loadModels`

- [ ] **Step 1: Update `InputBar.vue`**

替换 `<script setup>` 与 template 核心结构：

```vue
<script setup>
import { ref, computed } from "vue";

const props = defineProps({
  loading: Boolean,
  providers: { type: Array, default: () => [] },
  selected: { type: Object, required: true },
  fallbackNotice: { type: String, default: "" },
});
const emit = defineEmits(["send", "selectModel"]);
const input = ref("");

const selectedValue = computed({
  get() {
    return `${props.selected.provider}::${props.selected.model}`;
  },
  set(v) {
    const [provider, model] = v.split("::");
    emit("selectModel", provider, model);
  },
});

function submit() {
  if (!input.value.trim() || props.loading) return;
  emit("send", input.value);
  input.value = "";
}
</script>

<template>
  <div class="input-dock">
    <p v-if="fallbackNotice" class="model-notice">{{ fallbackNotice }}</p>
    <div class="input-bar">
      <input
        v-model="input"
        type="text"
        placeholder="输入行研问题，例如：2025 年中国 AI 应用市场份额…"
        :disabled="loading"
        @keyup.enter="submit"
      />
      <select
        class="model-select"
        v-model="selectedValue"
        :disabled="loading"
        aria-label="选择模型"
      >
        <optgroup
          v-for="p in providers"
          :key="p.id"
          :label="p.available ? p.label : `${p.label}（不可用）`"
          :disabled="!p.available || !p.models.length"
        >
          <option
            v-for="m in p.models"
            :key="`${p.id}::${m.id}`"
            :value="`${p.id}::${m.id}`"
          >
            {{ m.label }}
          </option>
        </optgroup>
      </select>
      <button type="button" :disabled="loading || !input.trim()" @click="submit">
        {{ loading ? "检索中" : "发送" }}
      </button>
    </div>
  </div>
</template>
```

在 `<style scoped>` 中追加（保留原有样式）：

```css
.model-notice {
  margin: 0 0 8px;
  font-size: 0.8rem;
  color: var(--text-muted);
}

.model-select {
  max-width: 180px;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--bg-page);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  color: var(--text-primary);
  cursor: pointer;
}

.model-select:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
```

- [ ] **Step 2: Wire `App.vue`**

在 script 中：

```javascript
import { onMounted } from "vue";
import { useModelPreference } from "./composables/useModelPreference.js";

const {
  providers,
  selected,
  fallbackNotice,
  loadModels,
  selectModel,
} = useModelPreference();

onMounted(() => {
  loadModels();
});

function onSend(question) {
  send(question, {
    provider: selected.value.provider,
    model: selected.value.model,
  });
}
```

模板中 InputBar 改为：

```vue
<InputBar
  :loading="loading"
  :providers="providers"
  :selected="selected"
  :fallback-notice="fallbackNotice"
  @send="onSend"
  @select-model="selectModel"
/>
```

- [ ] **Step 3: Manual verification**

1. 启动后端与前端；打开页面，下拉应出现 DeepSeek；若本机无 Ollama，Ollama 分组为「不可用」。
2. 选择 DeepSeek，提问，行为与改前一致。
3. 若本机 Ollama 已装模型：刷新后列表出现模型名；选中后 `localStorage['research-agent:model']` 为对应 JSON；再刷新仍选中。
4. 停止 Ollama 后刷新：若曾选 Ollama，应回退 DeepSeek 并出现提示。
5. loading 期间下拉禁用。

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components/InputBar.vue frontend/src/App.vue
git commit -m "feat(frontend): add model selector with Ollama grouping"
```

- [ ] **Step 5: Update README（可选但推荐，同一 commit 或紧随）**

在 `README.md` 增加简短说明：

```markdown
## 模型切换

- 默认 DeepSeek（需 `DEEPSEEK_API_KEY`）
- 可选本机 Ollama：设置 `OLLAMA_BASE_URL`（默认 `http://localhost:11434`），并确保 `ollama serve` 已运行
- 前端输入栏选择模型，偏好保存在浏览器 localStorage
```

```bash
git add README.md
git commit -m "docs: note DeepSeek/Ollama model switching"
```

---

## Self-Review Checklist（写计划后已核对）

| Spec 要求 | 对应 Task |
|-----------|-----------|
| Provider 抽象 deepseek/ollama | Task 1 |
| `OLLAMA_BASE_URL` + `.env.example` | Task 1 |
| `GET /api/models` 自动发现 | Task 2–3 |
| Ollama 不可用仍返回 DeepSeek | Task 2 |
| chat `provider`/`model` 校验与默认 | Task 3 |
| ollama 失效 → SSE error | Task 3 |
| loop 共用所选 model；DeepSeek thinking 条件化 | Task 4 |
| localStorage + 回退 + InputBar 下拉 | Task 5–6 |
| 最小后端测试集 | Task 1–4 |
| 不做设置页 / 按消息选模型 | 全计划未包含 |

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-07-25-model-switch-ollama.md`. Two execution options:

**1. Subagent-Driven (recommended)** — 每个 Task 派一个新子代理，Task 间复审，迭代快  

**2. Inline Execution** — 本会话用 executing-plans 按检查点批量执行  

Which approach?
