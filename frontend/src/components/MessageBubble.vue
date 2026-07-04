<script setup>
import ResearchSteps from "./ResearchSteps.vue";
defineProps({ message: Object });
defineEmits(["toggleSteps"]);
</script>

<template>
  <div :class="['bubble', message.role]">
    <strong>{{ message.role === 'user' ? '你' : '助手' }}</strong>
    <ResearchSteps
      v-if="message.role === 'assistant' && message.steps?.length"
      :steps="message.steps"
      :collapsed="message.stepsCollapsed"
      @toggle="$emit('toggleSteps')"
    />
    <p v-if="message.content">{{ message.content }}</p>
    <p v-else-if="message.role === 'assistant'" class="typing">检索中...</p>
  </div>
</template>

<style scoped>
.bubble { padding: 12px 16px; border-radius: 12px; margin-bottom: 12px; max-width: 90%; }
.user { background: #dbeafe; align-self: flex-end; margin-left: auto; }
.assistant { background: #fff; border: 1px solid #e5e5e5; }
.typing { color: #999; font-style: italic; }
</style>
