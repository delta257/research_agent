<script setup>
import ResearchSteps from "./ResearchSteps.vue";
import ReportCard from "./ReportCard.vue";

defineProps({
  message: Object,
  activeReportId: String,
});
defineEmits(["toggleRounds", "openReport"]);
</script>

<template>
  <div :class="['bubble', message.role]">
    <div class="bubble-label">
      {{ message.role === "user" ? "提问" : "研报助手" }}
    </div>

    <template v-if="message.role === 'assistant'">
      <ResearchSteps
        v-if="message.rounds?.length"
        :rounds="message.rounds"
        :collapsed="message.roundsCollapsed"
        @toggle="$emit('toggleRounds')"
      />

      <ReportCard
        v-if="message.report?.status === 'ready'"
        :report="message.report"
        :active="message.report.id === activeReportId"
        @open="$emit('openReport', $event)"
      />

      <p v-else-if="message.report?.status === 'streaming'" class="typing">
        <span class="dot-pulse" /> 正在撰写报告…
      </p>
      <p v-else-if="message.report?.status === 'error'" class="error-text">
        报告生成失败，请重试
      </p>
      <p v-else-if="!message.rounds?.length" class="typing">
        <span class="dot-pulse" /> 正在检索与分析…
      </p>
    </template>

    <div v-else class="user-content">{{ message.content }}</div>
  </div>
</template>

<style scoped>
.bubble {
  padding: 16px 20px;
  border-radius: var(--radius-lg);
  margin-bottom: 20px;
  max-width: 92%;
  box-shadow: var(--shadow-sm);
}

.bubble-label {
  font-family: var(--font-serif);
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--text-muted);
  margin-bottom: 10px;
  text-transform: uppercase;
}

.user {
  background: var(--bg-user);
  align-self: flex-end;
  margin-left: auto;
  border: 1px solid rgba(44, 82, 130, 0.12);
}

.user .bubble-label {
  color: var(--accent-search);
}

.user-content {
  font-size: 0.95rem;
  line-height: 1.6;
}

.assistant {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  align-self: flex-start;
  width: 100%;
  max-width: 100%;
}

.typing {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-muted);
  font-size: 0.9rem;
  font-style: italic;
  margin-top: 8px;
}

.error-text {
  color: var(--accent-error);
  font-size: 0.9rem;
  margin-top: 8px;
}

.dot-pulse {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--accent);
  animation: pulse 1.2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.3; transform: scale(0.9); }
  50% { opacity: 1; transform: scale(1.1); }
}
</style>
