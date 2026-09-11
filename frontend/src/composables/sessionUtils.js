export function createSessionId() {
  return `s-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

export function titleFromQuestion(question, maxLen = 24) {
  const text = String(question || "").trim().replace(/\s+/g, " ");
  if (text.length <= maxLen) return text;
  return `${text.slice(0, maxLen)}…`;
}

export function filterSessionsByTitle(sessions, query) {
  const q = String(query || "").trim().toLowerCase();
  if (!q) return sessions;
  return sessions.filter((s) => String(s.title || "").toLowerCase().includes(q));
}

export function shouldStartNewChat(messageCount) {
  return Number(messageCount) > 0;
}
