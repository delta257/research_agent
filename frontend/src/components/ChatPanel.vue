<script setup>
import MessageBubble from "./MessageBubble.vue";

defineProps({
  messages: Array,
  activeReportId: String,
});
defineEmits(["openReport"]);
</script>

<template>
  <div class="chat-messages">
    <MessageBubble
      v-for="(msg, i) in messages"
      :key="i"
      :message="msg"
      :active-report-id="activeReportId"
      @toggleRounds="msg.roundsCollapsed = !msg.roundsCollapsed"
      @openReport="$emit('openReport', $event)"
    />
  </div>
</template>
