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
  <div class="input-bar">
    <input v-model="input" placeholder="输入行研问题..." :disabled="loading" @keyup.enter="submit" />
    <button :disabled="loading || !input.trim()" @click="submit">
      {{ loading ? "检索中..." : "发送" }}
    </button>
  </div>
</template>

<style scoped>
.input-bar { display: flex; gap: 8px; }
input { flex: 1; padding: 10px 14px; border: 1px solid #ccc; border-radius: 8px; font-size: 1em; }
button { padding: 10px 20px; background: #2563eb; color: #fff; border: none; border-radius: 8px; cursor: pointer; }
button:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
