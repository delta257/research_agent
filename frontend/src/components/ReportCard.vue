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
    class="report-message-card"
    :class="{ 'report-message-card--active': active }"
    @click="$emit('open', report.id)"
  >
    <h4 class="report-message-card__title">{{ report.title }}</h4>
    <span class="report-message-card__cta">
      查看报告
      <AppIcon name="chevron-left" style="transform: rotate(180deg)" />
    </span>
  </button>
</template>
