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

## 模型切换

- 默认 DeepSeek（需 `DEEPSEEK_API_KEY`）
- 可选本机 Ollama：设置 `OLLAMA_BASE_URL`（默认 `http://localhost:11434`），并确保 `ollama serve` 已运行
- 前端输入栏选择模型，偏好保存在浏览器 localStorage

## Git 练习

见 [docs/git-exercises.md](docs/git-exercises.md)
