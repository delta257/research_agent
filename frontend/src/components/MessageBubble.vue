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
  <div class="chat-msg" :class="{ 'chat-msg--user': message.role === 'user' }">
    <div
      class="chat-msg__avatar"
      :class="message.role === 'user' ? 'chat-msg__avatar--user' : 'chat-msg__avatar--bot'"
    >
      <AppIcon :name="message.role === 'user' ? 'user' : 'robot'" />
    </div>
    <div class="chat-bubble" :class="message.role === 'user' ? 'chat-bubble--user' : 'chat-bubble--bot'">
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
        <p v-else-if="message.report?.status === 'error'" class="error-text">
          报告生成失败，请重试
        </p>
        <p v-else-if="!message.rounds?.length" class="typing">
          正在检索与分析…
        </p>
        <p v-else-if="message.report?.status === 'streaming'" class="typing">
          正在撰写报告…
        </p>
      </template>
      <div v-else>{{ message.content }}</div>
    </div>
  </div>
</template>

<style scoped>
.typing {
  color: var(--trip-muted);
  font-size: 0.9rem;
  margin-top: 8px;
}

.error-text {
  color: var(--trip-risk-high);
  font-size: 0.9rem;
  margin-top: 8px;
}
</style>
