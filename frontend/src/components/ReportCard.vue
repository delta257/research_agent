<script setup>
defineProps({
  report: Object,
  active: Boolean,
});
defineEmits(["open"]);
</script>

<template>
  <button
    type="button"
    class="report-card"
    :class="{ active }"
    @click="$emit('open', report.id)"
  >
    <div class="card-icon">📄</div>
    <div class="card-body">
      <span class="card-label">研究报告</span>
      <span class="card-title">{{ report.title }}</span>
    </div>
    <span class="card-arrow">→</span>
  </button>
</template>

<style scoped>
.report-card {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  margin-top: 12px;
  padding: 14px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius);
  cursor: pointer;
  text-align: left;
  font-family: inherit;
  transition: all 0.2s ease;
  box-shadow: var(--shadow-sm);
}

.report-card:hover {
  background: rgba(184, 134, 11, 0.06);
  border-color: var(--accent);
  transform: translateX(2px);
}

.report-card.active {
  border-color: var(--accent);
  background: rgba(184, 134, 11, 0.1);
  box-shadow: 0 0 0 1px var(--accent);
}

.card-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.card-body {
  flex: 1;
  min-width: 0;
}

.card-label {
  display: block;
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
  margin-bottom: 4px;
}

.card-title {
  display: block;
  font-family: var(--font-serif);
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-arrow {
  color: var(--accent);
  font-size: 1.1rem;
  flex-shrink: 0;
  transition: transform 0.2s ease;
}

.report-card:hover .card-arrow {
  transform: translateX(3px);
}
</style>
