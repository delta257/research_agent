# 行研智能体

面向行业研究场景的 Web 应用：你用自然语言提出模糊的行研问题，智能体自动拆解检索、多轮搜索与网页阅读，再汇总成一份 **HTML 研究报告**。

技术栈：**Vue 3 + Vite** 前端，**Python FastAPI** 后端，大模型可选 **DeepSeek 云端** 或 **本机 Ollama**，搜索走 **Serper**，网页正文用 **httpx + trafilatura** 提取。

---

## 功能一览

### 1. 自主多轮检索

- 输入模糊问题（例如「2025 年中国 AI 应用市场份额」）
- Agent 每轮由大模型输出结构化决策：`search`（搜索）/ `fetch`（打开网页）/ `finish`（结束检索）
- 搜索结果与抓取正文进入上下文，供下一轮决策与最终成稿使用
- 默认最多 **5** 轮（可在设置中改为 1–10），连续工具失败达到上限会提前结束

### 2. 实时过程展示（SSE）

后端通过 Server-Sent Events 推送过程，前端即时更新：

| 事件 | 含义 |
|------|------|
| `round_start` | 开始新一轮检索 |
| `action` | 本轮决策：搜索词 / 抓取 URL / 结束理由 |
| `tool_result` | 搜索列表或抓取摘要 |
| `answer` | 最终报告 HTML 流式片段 |
| `error` / `done` | 失败信息或正常结束 |

左侧对话区展示用户问题与检索时间线（按轮次折叠）；过程可展开查看推理与结果。

### 3. HTML 研究报告 + 分栏阅读

- 最终回答要求模型输出 **HTML 片段**（以 `<h1>` 标题开头，分 section 写观点、数据、趋势、来源等）
- 不要求模型自带 CSS；版式由前端 `.report-html` 统一套「研报编辑室」样式
- HTML 经 DOMPurify 消毒后渲染，降低 XSS 风险
- 点击报告卡片可打开 **右侧报告面板**，与左侧对话分栏对照阅读

### 4. 模型手动切换（DeepSeek / Ollama）

- 输入栏旁可选择模型提供方与具体模型名
- **DeepSeek**：默认云端模型（如 `deepseek-v4-pro`），需配置 API Key
- **Ollama**：自动探测本机已安装模型（`GET /api/tags`）；Ollama 未启动时分组显示「不可用」，仍可只用 DeepSeek
- 选型写入浏览器 `localStorage`，刷新后仍生效；若原选 Ollama 模型已不可用，会回退到 DeepSeek 默认并提示
- 同一次对话的决策循环与最终成稿使用同一套 `provider` + `model`

### 5. 其它界面能力

- 顶部可调「最大检索轮次」
- 固定标题栏 + 底部输入区，对话区独立滚动
- 浅色研报风视觉（衬线标题 / 无衬线正文、暖纸底、暗金强调色）

---

## 整体流程

```
用户提问（可选模型、轮次）
        │
        ▼
   POST /api/chat  (SSE)
        │
        ▼
   Agent Loop（所选 LLM）
     ├─ 决策：search / fetch / finish
     ├─ Serper 搜索 / URL 抓取
     └─ 生成 HTML 报告（流式 answer）
        │
        ▼
   前端：时间线 + 报告面板
```

---

## 环境要求

- **本地开发**：Python **3.11+**、Node.js **18+**
- **Docker 部署**：已安装并运行 [Docker Desktop](https://www.docker.com/products/docker-desktop/)（或兼容的 Docker Engine + Compose）
- （可选）本机已安装并运行 [Ollama](https://ollama.com/)，用于本地模型

---

## 配置

在仓库根目录复制环境变量模板并填写：

```bash
cp .env.example .env
```

| 变量 | 说明 |
|------|------|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥（使用云端模型时必需） |
| `SERPER_API_KEY` | Serper 搜索 API 密钥 |
| `MAX_ROUNDS_DEFAULT` | 默认最大检索轮次，默认 `5` |
| `OLLAMA_BASE_URL` | Ollama 服务地址（不含 `/v1`）。本地开发默认 `http://localhost:11434`；**Docker 部署且 Ollama 在宿主机**时用 `http://host.docker.internal:11434` |

本地开发时，后端会从**仓库根目录**的 `.env` 加载配置。Docker 部署时通过 Compose 的 `env_file` 注入环境变量（`.env` 不会打进镜像）。

前端偏好（最大检索轮次、模型选型）存在浏览器 `localStorage`，**不使用数据库**。

---

## 启动

### 方式一：Docker Compose（推荐部署）

架构：浏览器 → 前端 nginx（`:8080`）→ 反代 `/api` → 后端容器；宿主机 Ollama 经 `host.docker.internal` 供后端访问。

```bash
# 先配置根目录 .env（见上文），宿主机 Ollama 建议：
# OLLAMA_BASE_URL=http://host.docker.internal:11434

docker compose up -d --build
```

- 访问地址：[http://localhost:8080](http://localhost:8080)
- 健康检查：`GET http://localhost:8080/api/health`
- 模型列表：`GET http://localhost:8080/api/models`
- Compose 项目名固定为 `research-agent`（避免中文目录名导致项目名为空）

常用命令：

```bash
docker compose ps          # 查看状态
docker compose logs -f     # 跟踪日志
docker compose down        # 停止并移除容器
```

**局域网访问**：端口映射为 `8080:80`（绑定 `0.0.0.0`），同一网段设备可用 `http://<宿主机局域网IP>:8080` 打开。若不通，检查本机防火墙是否放行 TCP 8080。

**说明：**

- 前端镜像多阶段构建：Node 编译静态资源 → nginx 托管，并对 `/api` 反向代理到 `backend:8000`
- nginx 关闭 `proxy_buffering`、拉长 `proxy_read_timeout`，以支持 SSE 长连接
- 后端不对外映射端口，仅在 Compose 网络内被前端访问
- `extra_hosts: host.docker.internal:host-gateway` 保证 Linux / Windows / macOS 均可解析宿主机

### 方式二：本地开发

#### 后端

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

- API 根地址：`http://localhost:8000`
- 健康检查：`GET /api/health`
- 模型列表：`GET /api/models`

#### 前端

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 [http://localhost:5173](http://localhost:5173)。开发服务器会把 `/api` 代理到 `http://localhost:8000`。

### 使用 Ollama（可选）

1. 启动 Ollama（如 `ollama serve`）
2. 拉取并确认本地有模型，例如：`ollama pull qwen3:14b`
3. 确认 `.env` 中 `OLLAMA_BASE_URL` 正确（本地开发用 `localhost`，Docker 用 `host.docker.internal`）
4. 刷新前端，在输入栏下拉中选择 Ollama 模型后发送

---

## 主要 API

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/health` | 健康检查 |
| `GET` | `/api/models` | 可选模型列表（DeepSeek 固定项 + Ollama 探测结果） |
| `POST` | `/api/chat` | 发起检索；请求体含 `question`、`max_rounds`、`provider`、`model`；响应为 SSE 事件流 |

`provider` 为 `ollama` 时必须提供 `model`；非法 provider 或缺少 model 返回 HTTP 400；Ollama 连不上或模型不在本地时通过 SSE `error` 返回，不会静默改用 DeepSeek。

---

## 仓库结构

```
检索智能体/
├── backend/
│   ├── agent/          # Agent 循环、prompt、决策解析
│   ├── api/            # FastAPI 路由与 SSE
│   ├── llm/            # DeepSeek / Ollama Provider 与模型目录
│   ├── tools/          # Serper 搜索、URL 抓取
│   ├── tests/          # pytest
│   ├── Dockerfile
│   ├── config.py
│   └── main.py
├── frontend/
│   ├── src/            # Vue3 界面、SSE 客户端、报告渲染
│   ├── Dockerfile
│   └── nginx.conf      # 静态托管 + /api 反代（含 SSE）
├── docs/
│   ├── git-exercises.md
│   └── superpowers/    # 设计规格与实现计划
├── docker-compose.yml
├── .dockerignore
├── .env.example
└── README.md
```

---

## 测试

在 `backend/` 目录下：

```bash
pytest tests/ -v
```

覆盖解析器、搜索/抓取 mock、LLM Provider、模型列表、chat 参数校验与 Agent 选型接线等。

---

## 设计文档

| 文档 | 内容 |
|------|------|
| [docs/superpowers/specs/2026-07-04-research-agent-design.md](docs/superpowers/specs/2026-07-04-research-agent-design.md) | 初始行研智能体设计 |
| [docs/superpowers/specs/2026-07-04-frontend-redesign-design.md](docs/superpowers/specs/2026-07-04-frontend-redesign-design.md) | 前端研报风改版 |
| [docs/superpowers/specs/2026-07-04-split-report-layout-design.md](docs/superpowers/specs/2026-07-04-split-report-layout-design.md) | 分栏报告布局 |
| [docs/superpowers/specs/2026-07-25-model-switch-ollama-design.md](docs/superpowers/specs/2026-07-25-model-switch-ollama-design.md) | 模型切换与 Ollama |

配套实现计划见 `docs/superpowers/plans/`。

---

## Git 练习

本仓库同时用于练习 Git 工作流，见 [docs/git-exercises.md](docs/git-exercises.md)。
