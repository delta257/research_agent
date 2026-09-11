import { ref } from "vue";
import { sendChat } from "../api/chat.js";
import { createReportId, parseReportTitle } from "../utils/report.js";

function emptyRound(round, maxRounds) {
  return {
    round,
    maxRounds,
    action: null,
    query: "",
    url: "",
    reasoning: "",
    success: null,
    items: [],
    error: "",
    fetchTitle: "",
    contentLength: 0,
  };
}

function emptyReport() {
  return {
    id: createReportId(),
    title: "",
    html: "",
    status: "streaming",
  };
}

export function useChat() {
  const messages = ref([]);
  const loading = ref(false);
  const maxRounds = ref(Number(localStorage.getItem("max_rounds") || 5));

  function setMaxRounds(n) {
    const clamped = Math.min(10, Math.max(1, n || 5));
    maxRounds.value = clamped;
    localStorage.setItem("max_rounds", String(clamped));
  }

  async function send(question, { provider = "deepseek", model = null } = {}) {
    if (!question.trim() || loading.value) return;

    messages.value.push({ role: "user", content: question });
    messages.value.push({
      role: "assistant",
      rounds: [],
      roundsCollapsed: false,
      report: emptyReport(),
    });
    const assistantIndex = messages.value.length - 1;
    loading.value = true;

    try {
      await sendChat(
        question,
        maxRounds.value,
        (event, data) => {
          const msg = messages.value[assistantIndex];

          if (event === "round_start") {
            msg.rounds.push(emptyRound(data.round, data.max_rounds));
          } else if (event === "action") {
            const current = msg.rounds[msg.rounds.length - 1];
            if (!current) return;
            current.action = data.action;
            current.query = data.query || "";
            current.url = data.url || "";
            current.reasoning = data.reasoning || "";
          } else if (event === "tool_result") {
            const current = msg.rounds[msg.rounds.length - 1];
            if (!current) return;
            current.success = data.success;
            if (data.action === "search") {
              current.items = data.items || [];
              current.error = data.error || "";
            } else if (data.action === "fetch") {
              current.url = data.url || current.url;
              current.fetchTitle = data.title || "";
              current.contentLength = data.contentLength || 0;
              current.error = data.error || "";
            }
          } else if (event === "answer") {
            msg.report.html += data.content;
          } else if (event === "error") {
            msg.report.status = "error";
            msg.report.html = `<section><p>错误: ${data.message}</p></section>`;
            msg.report.title = "生成失败";
          }
        },
        { provider, model },
      );

      const msg = messages.value[assistantIndex];
      msg.roundsCollapsed = true;
      if (msg.report.status !== "error") {
        msg.report.title = parseReportTitle(msg.report.html);
        msg.report.status = "ready";
      }
    } catch (e) {
      const msg = messages.value[assistantIndex];
      msg.report.status = "error";
      msg.report.title = "请求失败";
      msg.report.html = `<section><p>请求失败: ${e.message}</p></section>`;
    } finally {
      loading.value = false;
    }
  }

  function reset() {
    messages.value = [];
  }

  function loadMessages(next) {
    messages.value = next;
  }

  return { messages, loading, maxRounds, setMaxRounds, send, reset, loadMessages };
}
