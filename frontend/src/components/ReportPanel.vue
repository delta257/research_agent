<script setup>
import { computed } from "vue";
import { sanitizeReportBodyHtml } from "../utils/report.js";

const props = defineProps({
  report: Object,
});
defineEmits(["close"]);

const safeHtml = computed(() =>
  props.report?.html ? sanitizeReportBodyHtml(props.report.html) : ""
);
</script>

<template>
  <aside v-if="report" class="report-panel">
    <header class="panel-header">
      <div class="panel-title-wrap">
        <h2 class="panel-title">{{ report.title }}</h2>
      </div>
      <button type="button" class="close-btn" aria-label="关闭报告" @click="$emit('close')">
        ✕
      </button>
    </header>
    <div class="panel-body report-html" v-html="safeHtml" />
  </aside>
</template>

<style scoped>
.report-panel {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding-top: var(--app-header-offset-top);
  box-sizing: border-box;
  background: var(--bg-card);
  border-left: 1px solid var(--border);
  overflow: hidden;
}

.panel-header {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  height: var(--app-header-height);
  min-height: var(--app-header-height);
  padding: 0 56px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
  box-sizing: border-box;
}

.panel-title-wrap {
  text-align: center;
  max-width: 100%;
}

.panel-title {
  font-family: var(--font-serif);
  font-size: var(--app-header-title-size);
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.25;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.close-btn {
  position: absolute;
  right: 24px;
  top: 50%;
  transform: translateY(-50%);
  width: 40px;
  height: 40px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-card);
  color: var(--text-secondary);
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.15s ease;
}

.close-btn:hover {
  border-color: var(--accent-error);
  color: var(--accent-error);
  background: rgba(197, 48, 48, 0.06);
}

.panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 24px 28px 40px;
}
</style>
