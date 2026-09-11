<script setup>
import { computed } from "vue";
import { sanitizeReportBodyHtml } from "../utils/report.js";

const props = defineProps({
  report: Object,
});
defineEmits(["close"]);

const safeHtml = computed(() =>
  props.report?.html ? sanitizeReportBodyHtml(props.report.html) : "",
);

function onExportPdf() {
  alert("PDF 导出功能开发中");
}

function onExportDocx() {
  alert("DOCX 导出功能开发中");
}
</script>

<template>
  <aside v-if="report" class="chat-report-panel">
    <div class="chat-report-panel__panel">
      <div class="reports-bar chat-report-panel__header">
        <h2 class="chat-report-panel__title">{{ report.title }}</h2>
        <div class="chat-report-panel__actions">
          <button type="button" class="trip-btn trip-btn--ghost" @click="onExportPdf">
            <AppIcon name="file-pdf" /> PDF 下载
          </button>
          <button type="button" class="trip-btn trip-btn--ghost" @click="onExportDocx">
            <AppIcon name="file-word" /> DOCX 下载
          </button>
          <button
            type="button"
            class="trip-btn trip-btn--ghost chat-report-panel__close"
            aria-label="关闭报告"
            @click="$emit('close')"
          >
            <AppIcon name="times" />
          </button>
        </div>
      </div>
      <div class="chat-report-panel__reader">
        <div class="report-document-scroll">
          <article class="report-document-page">
            <div class="report-html" v-html="safeHtml" />
          </article>
        </div>
      </div>
    </div>
  </aside>
</template>
