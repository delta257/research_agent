# 手动切换模型 + Ollama 本地模型 — 设计规格

> 日期：2026-07-25  
> 状态：已批准

## 1. 目标

将行研智能体的 LLM 调用从「硬编码 DeepSeek」改为**可手动切换**，并增加 **Ollama 本地模型**选项。

成功标准：
- 用户可在输入栏选择 DeepSeek 或本机已安装的 Ollama 模型
- 选择全局生效，刷新后仍记住（`localStorage`）
- Ollama 未启动时，DeepSeek 仍可正常使用；Ollama 分组显示不可用
- Agent 决策循环与最终回答使用同一次请求选定的 `provider` + `model`

## 2. 约束与决策

| 维度 | 选择 |
|------|------|
| 模型来源 | 保留 DeepSeek + 增加 Ollama（不做其他云端 Provider） |
| 作用范围 | 全局偏好，`localStorage` 持久化 |
| 模型列表 | 自动发现：后端探测 Ollama `GET /api/tags` |
| Ollama 不可用 | 下拉仅 DeepSeek 可选；Ollama 分组提示不可用 |
| Ollama 地址 | `.env` 的 `OLLAMA_BASE_URL`，默认 `http://localhost:11434`；无设置页 |
| 实现路径 | 后端统一 Provider + 前端选择器（方案 A） |

**明确不做：** 多 Provider 设置页、前端配置密钥/自定义 base URL、按消息选模型、SSE token 流式改造。

## 3. 架构

在现有 Vue ↔ FastAPI ↔ Agent Loop 链条上增加 LLM Provider 抽象；检索工具（Serper / fetch）不变。

```
前端 InputBar
  ├─ 模型下拉（localStorage 持久化）
  └─ POST /api/chat { question, max_rounds, provider, model }
           │
           ▼
     GET /api/models  ← 探测 Ollama + 返回可选列表
           │
           ▼
   llm/provider.py → OpenAI SDK
           ├─ deepseek → DEEPSEEK_BASE_URL + DEEPSEEK_API_KEY
           └─ ollama   → {OLLAMA_BASE_URL}/v1（占位 API key 即可）
           │
           ▼
      Agent Loop（决策 + 最终回答共用同一 model）
```

Provider 枚举仅两个：`deepseek` | `ollama`。

默认选中：当前 DeepSeek 模型（`deepseek-v4-pro`）。

## 4. API 契约

### 4.1 `GET /api/models`

返回可选模型列表：

```json
{
  "default": { "provider": "deepseek", "model": "deepseek-v4-pro" },
  "providers": [
    {
      "id": "deepseek",
      "label": "DeepSeek",
      "available": true,
      "models": [{ "id": "deepseek-v4-pro", "label": "deepseek-v4-pro" }]
    },
    {
      "id": "ollama",
      "label": "Ollama",
      "available": false,
      "error": "无法连接 Ollama",
      "models": []
    }
  ]
}
```

行为：
- Ollama 可用：请求 `{OLLAMA_BASE_URL}/api/tags`，将 `models[].name` 填入列表，`available: true`
- 超时或连接失败：`available: false`，`models: []`，附带简短 `error`；不影响 DeepSeek 项

### 4.2 `POST /api/chat`

在现有字段上增加：

| 字段 | 类型 | 说明 |
|------|------|------|
| `provider` | string | `deepseek` \| `ollama`，默认 `deepseek` |
| `model` | string | 模型名。`provider=deepseek` 且缺省时用 `deepseek-v4-pro`；`provider=ollama` 时 **必须** 提供 `model`，否则 HTTP 400 |

校验：
- `provider` 非法 → HTTP 400
- `provider=ollama` 且未传 `model` → HTTP 400
- `provider=ollama` 但连不上、或模型不在本地列表 → 以 SSE `error` 返回明确中文信息（**不**静默回退 DeepSeek）
- Agent 循环内所有 LLM 调用共用请求中的 `provider` + `model`

### 4.3 配置

| 变量 | 默认 | 说明 |
|------|------|------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 服务地址（不含 `/v1`） |
| 现有 `DEEPSEEK_*` | 不变 | DeepSeek 配置保持原样 |

更新 `.env.example` 增加 `OLLAMA_BASE_URL`。

## 5. 后端改动要点

| 位置 | 改动 |
|------|------|
| `backend/config.py` | 增加 `OLLAMA_BASE_URL` |
| `backend/llm/provider.py`（新） | 按 provider 构造 `OpenAI` client 与 model 名 |
| `backend/agent/loop.py` | 接收 `provider`/`model`，经 provider 工厂取 client，不再硬编码 DeepSeek |
| `backend/api/routes.py` | `ChatRequest` 增加字段；新增 `GET /api/models`；把选型传入 `run_agent_loop` |

Ollama 调用使用 OpenAI 兼容端点：`base_url = f"{OLLAMA_BASE_URL}/v1"`，`api_key` 可用占位字符串（如 `"ollama"`）。

## 6. 前端交互

在 `InputBar` 发送按钮旁增加模型选择器（pill / 下拉），视觉对齐现有浅色行研 UI。

行为：
1. 页面加载请求 `GET /api/models` 填充下拉
2. 分组展示：DeepSeek / Ollama
   - Ollama `available: false`：分组可见，显示「不可用」，组内无可选或禁用
   - DeepSeek 始终可选
3. 选中写入 `localStorage`，键名如 `research-agent:model`，值 `{ provider, model }`
4. 若本地存的是 Ollama 模型，但本次探测不可用或模型已卸载 → 自动回退到 `default`（DeepSeek），可短暂提示原因
5. `sendChat` 将 `provider`、`model` 一并 POST
6. `loading` 期间禁用切换

涉及文件（预期）：`InputBar.vue`、`useChat.js`、`api/chat.js`，必要时小幅改 `App.vue` / `ChatPanel.vue` 传参。

## 7. 错误处理

| 场景 | 行为 |
|------|------|
| Ollama 未启动 / 探测超时 | `/api/models` 标记不可用；下拉仍可用 DeepSeek |
| 前端绕过仍提交失效 Ollama 选型 | SSE `error`，明确中文错误 |
| DeepSeek Key 缺失且选用 deepseek | 与现网一致：调用失败时 SSE `error` |
| Ollama 推理超时 / 模型加载失败 | SSE `error`，文案区分「连接失败」与「推理失败」 |
| `/api/models` 请求失败 | 前端仅保留内置 DeepSeek 默认项，选择器仍可用 |

## 8. 测试（最小集）

- 单元：provider 工厂为 `deepseek` / `ollama` 组装正确 `base_url` 与 model
- API：`/api/models` 在 Ollama mock 成功/失败时返回形态正确
- API：`/api/chat` 拒绝非法 `provider`；缺省回落 DeepSeek
- 不强制真实 Ollama / DeepSeek 联调（可用 mock）

## 9. 范围边界

**做：** Provider 抽象、模型列表接口、chat 传参、输入栏选择器、localStorage、Ollama 探测与降级展示。

**不做：** 设置页、任意兼容端点配置 UI、按消息/按会话独立模型、流式 token 输出改造、其他云端厂商。
