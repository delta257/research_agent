<script setup>
import { ref, computed, onMounted } from "vue";
import AppSidebar from "./components/AppSidebar.vue";
import ChatPanel from "./components/ChatPanel.vue";
import InputBar from "./components/InputBar.vue";
import ReportPanel from "./components/ReportPanel.vue";
import { useChat } from "./composables/useChat.js";
import { useModelPreference } from "./composables/useModelPreference.js";

const navCollapsed = ref(false);
const { messages, loading, maxRounds, setMaxRounds, send } = useChat();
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

function onSend(question) {
  send(question, {
    provider: selected.value.provider,
    model: selected.value.model,
  });
}

const showSettings = ref(false);
const layoutMode = ref("single");
const activeReportId = ref(null);

const activeReport = computed(() => {
  if (!activeReportId.value) return null;
  for (const msg of messages.value) {
    if (msg.report?.id === activeReportId.value) return msg.report;
  }
  return null;
});

function openReport(reportId) {
  activeReportId.value = reportId;
  layoutMode.value = "split";
}

function closeReport() {
  layoutMode.value = "single";
}
</script>

<template>
  <div class="app-shell">
    <AppSidebar :collapsed="navCollapsed" @toggle="navCollapsed = !navCollapsed" />
    <main class="app-main">
      <div class="app-content">
        <div class="legacy-chat" :class="{ split: layoutMode === 'split' }">
          <div class="main-column">
            <div class="column-top">
              <header class="app-header">
                <div class="brand">
                  <h1>研究助理</h1>
                </div>
                <button
                  type="button"
                  class="settings-btn"
                  :class="{ active: showSettings }"
                  aria-label="设置"
                  @click="showSettings = !showSettings"
                >
                  ⚙
                </button>
              </header>

              <Transition name="slide">
                <div v-if="showSettings" class="settings-panel">
                  <label class="settings-label">
                    <span>最大检索轮次</span>
                    <input
                      type="number"
                      min="1"
                      max="10"
                      :value="maxRounds"
                      @change="setMaxRounds(Number($event.target.value))"
                    />
                  </label>
                  <p class="settings-hint">范围 1–10，默认 5 轮</p>
                </div>
              </Transition>
            </div>

            <div class="chat-scroll">
              <ChatPanel
                :messages="messages"
                :active-report-id="activeReportId"
                @open-report="openReport"
              />
            </div>

            <InputBar
              :loading="loading"
              :loading-models="loadingModels"
              :providers="providers"
              :selected="selected"
              :fallback-notice="fallbackNotice"
              @send="onSend"
              @select-model="selectModel"
            />
          </div>

          <Transition name="panel-slide">
            <ReportPanel
              v-if="layoutMode === 'split' && activeReport"
              :report="activeReport"
              @close="closeReport"
            />
          </Transition>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.legacy-chat {
  flex: 1;
  min-height: 0;
  display: flex;
  height: 100%;
  width: 100%;
  max-width: 820px;
  margin: 0 auto;
  transition: max-width 0.3s ease;
}

.legacy-chat.split {
  max-width: 100%;
  gap: 0;
}

.main-column {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
  height: 100vh;
  overflow: hidden;
  padding: 0 20px 16px;
  transition: flex 0.3s ease;
}

.legacy-chat.split .main-column {
  flex: 0 0 42%;
  max-width: 42%;
  border-right: 1px solid var(--border-light);
}

.column-top {
  flex-shrink: 0;
  padding-top: var(--app-header-offset-top);
  background: var(--bg-page);
  z-index: 2;
}

.chat-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding-top: 8px;
  display: flex;
  flex-direction: column;
}

.app-header {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  height: var(--app-header-height);
  min-height: var(--app-header-height);
  padding: 0 56px;
  margin-bottom: 0;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
  box-sizing: border-box;
}

.brand {
  text-align: center;
  max-width: 100%;
}

.brand h1 {
  font-family: var(--font-serif);
  font-size: var(--app-header-title-size);
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 0.02em;
  line-height: 1.25;
  margin: 0;
}

.settings-btn {
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  width: 40px;
  height: 40px;
  font-size: 1.1rem;
  cursor: pointer;
  transition: all 0.15s ease;
  color: var(--text-secondary);
}

.settings-btn:hover,
.settings-btn.active {
  border-color: var(--accent);
  color: var(--accent);
  background: rgba(184, 134, 11, 0.08);
}

.settings-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius);
  padding: 16px 18px;
  margin-top: 12px;
  margin-bottom: 12px;
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;
}

.settings-label {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.settings-label input {
  width: 72px;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 6px;
  font-family: var(--font-sans);
  font-size: 0.95rem;
  text-align: center;
}

.settings-hint {
  font-size: 0.78rem;
  color: var(--text-muted);
  margin-top: 8px;
}

.slide-enter-active,
.slide-leave-active {
  transition: all 0.2s ease;
}

.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

.panel-slide-enter-active,
.panel-slide-leave-active {
  transition: transform 0.3s ease, opacity 0.3s ease;
}

.panel-slide-enter-from,
.panel-slide-leave-to {
  transform: translateX(100%);
  opacity: 0;
}

.legacy-chat.split :deep(.report-panel) {
  flex: 1;
  min-width: 0;
  height: 100vh;
  position: sticky;
  top: 0;
}
</style>
