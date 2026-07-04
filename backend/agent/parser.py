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
