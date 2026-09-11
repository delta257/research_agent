<script setup>
import { ref, computed, onMounted } from "vue";
import AppSidebar from "./components/AppSidebar.vue";
import ChatHistorySidebar from "./components/ChatHistorySidebar.vue";
import ChatPanel from "./components/ChatPanel.vue";
import InputBar from "./components/InputBar.vue";
import ReportPanel from "./components/ReportPanel.vue";
import { useChat } from "./composables/useChat.js";
import { useSessions } from "./composables/useSessions.js";
import { useModelPreference } from "./composables/useModelPreference.js";

const navCollapsed = ref(false);
const chat = useChat();
const {
  messages,
  loading,
  maxRounds,
  setMaxRounds,
  send,
} = chat;
const {
  activeId,
  query,
  filteredSessions,
  historyCollapsed,
  ensureActive,
  newChat,
  selectSession,
  toggleHistory,
} = useSessions(chat);

const {
  providers,
  selected,
  fallbackNotice,
  loadingModels,
  loadModels,
  selectModel,
} = useModelPreference();

onMounted(() => {
  loadModels();
});

const activeReportId = ref(null);

const activeReport = computed(() => {
  if (!activeReportId.value) return null;
  for (const msg of messages.value) {
    if (msg.report?.id === activeReportId.value) return msg.report;
  }
  return null;
});

function onSend(question) {
  ensureActive(question);
  send(question, {
    provider: selected.value.provider,
    model: selected.value.model,
  });
}

function openReport(reportId) {
  activeReportId.value = reportId;
}

function closeReport() {
  activeReportId.value = null;
}

function onSelectSession(id) {
  closeReport();
  selectSession(id);
}

function onNewChat() {
  closeReport();
  newChat();
}
</script>

<template>
  <div class="app-shell">
    <AppSidebar :collapsed="navCollapsed" @toggle="navCollapsed = !navCollapsed" />
    <main class="app-main">
      <div class="app-content">
        <div class="chat-view view-page" :class="{ 'chat-view--report-open': !!activeReport }">
          <ChatHistorySidebar
            v-if="!activeReport"
            :sessions="filteredSessions"
            :active-id="activeId"
            :query="query"
            :collapsed="historyCollapsed"
            :disabled="loading"
            @new-chat="onNewChat"
            @select="onSelectSession"
            @update:query="query = $event"
            @toggle="toggleHistory"
          />
          <div class="chat-main" :class="{ 'chat-main--with-report': !!activeReport }">
            <ChatPanel
              :messages="messages"
              :active-report-id="activeReportId"
              @open-report="openReport"
            />
            <InputBar
              :loading="loading"
              :loading-models="loadingModels"
              :providers="providers"
              :selected="selected"
              :fallback-notice="fallbackNotice"
              :max-rounds="maxRounds"
              @send="onSend"
              @select-model="selectModel"
              @set-max-rounds="setMaxRounds"
            />
          </div>
          <ReportPanel
            v-if="activeReport"
            :report="activeReport"
            @close="closeReport"
          />
        </div>
      </div>
    </main>
  </div>
</template>
