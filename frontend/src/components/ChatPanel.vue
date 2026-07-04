<script setup>
import MessageBubble from "./MessageBubble.vue";
defineProps({ messages: Array });
</script>

<template>
  <div class="chat-panel">
    <MessageBubble
      v-for="(msg, i) in messages"
      :key="i"
      :message="msg"
      @toggleSteps="msg.stepsCollapsed = !msg.stepsCollapsed"
    />
  </div>
</template>

<style scoped>
.chat-panel { display: flex; flex-direction: column; min-height: 400px; padding: 16px 0; }
</style>
