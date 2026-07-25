<script setup>
import { ref } from "vue";
const props = defineProps({ loading: Boolean });
const emit = defineEmits(["send"]);
const input = ref("");

function submit() {
  if (!input.value.trim() || props.loading) return;
  emit("send", input.value);
  input.value = "";
}
</script>

<template>
  <div class="input-dock">
    <div class="input-bar">
      <input
        v-model="input"
        type="text"
        placeholder="输入行研问题，例如：2025 年中国 AI 应用市场份额…"
        :disabled="loading"
        @keyup.enter="submit"
      />
      <button type="button" :disabled="loading || !input.trim()" @click="submit">
        {{ loading ? "检索中" : "发送" }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.input-dock {
  position: sticky;
  bottom: 0;
  margin-top: auto;
  padding: 16px 0 8px;
  background: linear-gradient(to top, var(--bg-page) 80%, transparent);
  z-index: 10;
  flex-shrink: 0;
}

.input-bar {
  display: flex;
  gap: 10px;
  width: 100%;
  padding: 8px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

input {
  flex: 1;
  padding: 12px 16px;
  border: none;
  background: transparent;
  font-family: var(--font-sans);
  font-size: 0.95rem;
  color: var(--text-primary);
  outline: none;
}

input::placeholder {
  color: var(--text-muted);
}

input:disabled {
  opacity: 0.6;
}

button {
  padding: 12px 24px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  cursor: pointer;
  transition: background 0.15s ease;
  white-space: nowrap;
}

button:hover:not(:disabled) {
  background: var(--accent-hover);
}

button:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
</style>
