<script setup>
import MessageBubble from "./MessageBubble.vue";

defineProps({
  messages: Array,
  activeReportId: String,
});
defineEmits(["toggleRounds", "openReport"]);
</script>

<template>
  <div class="chat-panel">
    <MessageBubble
      v-for="(msg, i) in messages"
      :key="i"
      :message="msg"
      :active-report-id="activeReportId"
      @toggleRounds="msg.roundsCollapsed = !msg.roundsCollapsed"
      @openReport="$emit('openReport', $event)"
    />
    <div v-if="!messages.length" class="empty-state">
      <p class="empty-title">开始你的行业研究</p>
      <p class="empty-hint">输入模糊的行研问题，智能体将自主多轮检索并生成 HTML 报告</p>
    </div>
  </div>
</template>

<style scoped>
.chat-panel {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 100%;
  padding: 8px 0 16px;
  box-sizing: border-box;
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  min-height: 100%;
  padding: 48px 32px;
  border: 1px dashed var(--border);
  border-radius: var(--radius-lg);
  background: var(--bg-card);
  box-shadow: var(--shadow-sm);
}

.empty-title {
  font-family: var(--font-serif);
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.empty-hint {
  font-size: 0.95rem;
  color: var(--text-muted);
  max-width: 360px;
  line-height: 1.7;
}
</style>
