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
