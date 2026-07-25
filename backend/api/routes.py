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
