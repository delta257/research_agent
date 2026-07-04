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
