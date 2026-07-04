<script setup>
import { ref } from "vue";
import ChatPanel from "./components/ChatPanel.vue";
import InputBar from "./components/InputBar.vue";
import { useChat } from "./composables/useChat.js";

const { messages, loading, maxRounds, setMaxRounds, send } = useChat();
const showSettings = ref(false);
</script>

<template>
  <header>
    <h1>行研智能体</h1>
    <button class="settings-btn" @click="showSettings = !showSettings">⚙</button>
  </header>
  <div v-if="showSettings" class="settings">
    <label>最大检索轮次 (1-10)：
      <input type="number" min="1" max="10" :value="maxRounds" @change="setMaxRounds(Number($event.target.value))" />
    </label>
  </div>
  <ChatPanel :messages="messages" />
  <InputBar :loading="loading" @send="send" />
</template>

<style scoped>
header { display: flex; justify-content: space-between; align-items: center; }
h1 { font-size: 1.4em; }
.settings-btn { background: none; border: none; font-size: 1.4em; cursor: pointer; }
.settings { background: #fff; border: 1px solid #e5e5e5; border-radius: 8px; padding: 12px; margin-bottom: 12px; }
</style>
