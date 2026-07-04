<script setup>
defineProps({ steps: Array, collapsed: Boolean });
defineEmits(["toggle"]);
</script>

<template>
  <div class="steps" v-if="steps.length">
    <button class="toggle" @click="$emit('toggle')">
      {{ collapsed ? "▶ 检索过程" : "▼ 检索过程" }} ({{ steps.length }} 步)
    </button>
    <ol v-show="!collapsed">
      <li v-for="(s, i) in steps" :key="i">
        <span v-if="s.type === 'round'">第 {{ s.round }}/{{ s.max_rounds }} 轮</span>
        <span v-else-if="s.type === 'action'">
          {{ s.action === 'search' ? '🔍 搜索' : '📄 抓取' }}: {{ s.query || s.url }}
          <em v-if="s.reasoning"> — {{ s.reasoning }}</em>
        </span>
        <span v-else-if="s.type === 'result'">{{ s.preview }}</span>
      </li>
    </ol>
  </div>
</template>

<style scoped>
.steps { background: #f0f0f0; border-radius: 8px; padding: 8px 12px; margin-bottom: 8px; font-size: 0.85em; }
.toggle { background: none; border: none; cursor: pointer; font-weight: 600; padding: 0; }
ol { margin-top: 8px; padding-left: 20px; }
li { margin-bottom: 4px; }
em { color: #666; }
</style>
