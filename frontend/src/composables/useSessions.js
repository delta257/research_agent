import { computed, ref } from "vue";
import {
  createSessionId,
  filterSessionsByTitle,
  shouldStartNewChat,
  titleFromQuestion,
} from "./sessionUtils.js";

export function useSessions(chat) {
  const sessions = ref([]);
  const activeId = ref("");
  const query = ref("");
  const historyCollapsed = ref(false);

  const filteredSessions = computed(() =>
    filterSessionsByTitle(sessions.value, query.value),
  );

  function ensureActive(question) {
    if (activeId.value) {
      const current = sessions.value.find((s) => s.id === activeId.value);
      if (current && current.messages === chat.messages.value) return;
    }
    const id = createSessionId();
    sessions.value.unshift({
      id,
      title: titleFromQuestion(question),
      messages: chat.messages.value,
    });
    activeId.value = id;
  }

  function newChat() {
    if (chat.loading.value) return;
    if (!shouldStartNewChat(chat.messages.value.length)) return;
    chat.reset();
    activeId.value = "";
  }

  function selectSession(id) {
    if (chat.loading.value) return;
    const session = sessions.value.find((s) => s.id === id);
    if (!session) return;
    chat.loadMessages(session.messages);
    activeId.value = id;
  }

  function toggleHistory() {
    historyCollapsed.value = !historyCollapsed.value;
  }

  return {
    sessions,
    activeId,
    query,
    filteredSessions,
    historyCollapsed,
    ensureActive,
    newChat,
    selectSession,
    toggleHistory,
  };
}
