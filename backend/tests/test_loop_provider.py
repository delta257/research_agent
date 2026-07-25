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
    # ollama 不应带 thinking 或 response_format
    assert "extra_body" not in calls[0].kwargs or calls[0].kwargs.get("extra_body") is None
    assert "response_format" not in calls[0].kwargs or calls[0].kwargs.get("response_format") is None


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
    assert decision_kwargs.get("response_format") == {"type": "json_object"}
