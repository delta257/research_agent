<script setup>
defineProps({ rounds: Array, collapsed: Boolean });
defineEmits(["toggle"]);

function shortUrl(url) {
  try {
    const u = new URL(url);
    const path = u.pathname.length > 30 ? u.pathname.slice(0, 30) + "…" : u.pathname;
    return u.hostname + path;
  } catch {
    return url.length > 48 ? url.slice(0, 48) + "…" : url;
  }
}

function actionLabel(action) {
  if (action === "search") return "搜索";
  if (action === "fetch") return "抓取";
  if (action === "finish") return "完成";
  return action;
}
</script>

<template>
  <div class="timeline" v-if="rounds.length">
    <button type="button" class="timeline-toggle" @click="$emit('toggle')">
      <span class="toggle-icon">{{ collapsed ? "▸" : "▾" }}</span>
      <span class="toggle-label">检索过程</span>
      <span class="toggle-meta">{{ rounds.length }} 轮</span>
    </button>

    <div v-show="!collapsed" class="timeline-body">
      <div v-for="r in rounds" :key="r.round" class="round-card">
        <div class="round-header">
          <span class="round-badge">第 {{ r.round }}/{{ r.maxRounds }} 轮</span>
          <span v-if="r.action" :class="['action-tag', r.action]">{{ actionLabel(r.action) }}</span>
        </div>

        <!-- finish -->
        <div v-if="r.action === 'finish'" class="finish-block">
          <span class="finish-icon">✓</span>
          <span>信息充分，停止检索</span>
          <p v-if="r.reasoning" class="reasoning">{{ r.reasoning }}</p>
        </div>

        <!-- search action -->
        <template v-else-if="r.action === 'search'">
          <p class="query-line">
            <span class="query-label">关键词</span>
            {{ r.query }}
          </p>
          <p v-if="r.reasoning" class="reasoning">{{ r.reasoning }}</p>

          <ul v-if="r.success && r.items?.length" class="result-list">
            <li v-for="(item, idx) in r.items" :key="idx">
              <a :href="item.link" target="_blank" rel="noopener">{{ item.title }}</a>
              <span v-if="item.snippet" class="snippet">{{ item.snippet }}</span>
            </li>
          </ul>
          <p v-else-if="r.success === false" class="error-msg">{{ r.error || "搜索失败" }}</p>
          <p v-else-if="r.success && !r.items?.length" class="muted">未找到结果</p>
        </template>

        <!-- fetch action -->
        <template v-else-if="r.action === 'fetch'">
          <p class="query-line">
            <span class="query-label">URL</span>
            <a v-if="r.url" :href="r.url" target="_blank" rel="noopener">{{ shortUrl(r.url) }}</a>
          </p>
          <p v-if="r.reasoning" class="reasoning">{{ r.reasoning }}</p>

          <div v-if="r.success" class="fetch-ok">
            <span class="fetch-title">{{ r.fetchTitle || "页面" }}</span>
            <span class="fetch-meta">已提取 {{ r.contentLength }} 字</span>
          </div>
          <p v-else-if="r.success === false" class="error-msg">抓取失败：{{ r.error }}</p>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
.timeline {
  margin-bottom: 16px;
  border: 1px solid var(--border-light);
  border-radius: var(--radius);
  background: var(--bg-muted);
  overflow: hidden;
}

.timeline-toggle {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 10px 14px;
  background: transparent;
  border: none;
  cursor: pointer;
  font-family: var(--font-sans);
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-secondary);
  text-align: left;
}

.timeline-toggle:hover {
  background: rgba(184, 134, 11, 0.06);
}

.toggle-icon {
  color: var(--accent);
  font-size: 0.75rem;
}

.toggle-meta {
  margin-left: auto;
  font-weight: 500;
  font-size: 0.8rem;
  color: var(--text-muted);
}

.timeline-body {
  padding: 0 14px 14px;
  border-top: 1px solid var(--border-light);
}

.round-card {
  position: relative;
  padding: 12px 0 12px 16px;
  border-left: 2px solid var(--border);
  margin-left: 6px;
  margin-top: 12px;
}

.round-card:first-child {
  margin-top: 14px;
}

.round-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.round-badge {
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.02em;
  color: var(--text-muted);
  text-transform: uppercase;
}

.action-tag {
  font-size: 0.7rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
  letter-spacing: 0.04em;
}

.action-tag.search {
  background: rgba(44, 82, 130, 0.12);
  color: var(--accent-search);
}

.action-tag.fetch {
  background: rgba(39, 103, 73, 0.12);
  color: var(--accent-fetch);
}

.action-tag.finish {
  background: rgba(184, 134, 11, 0.15);
  color: var(--accent-finish);
}

.query-line {
  font-size: 0.9rem;
  margin-bottom: 6px;
}

.query-label {
  display: inline-block;
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--text-muted);
  margin-right: 8px;
  letter-spacing: 0.06em;
}

.reasoning {
  font-size: 0.82rem;
  color: var(--text-secondary);
  font-style: italic;
  margin-bottom: 8px;
  line-height: 1.5;
}

.result-list {
  list-style: none;
  margin-top: 8px;
}

.result-list li {
  padding: 8px 0;
  border-bottom: 1px solid var(--border-light);
}

.result-list li:last-child {
  border-bottom: none;
}

.result-list a {
  font-size: 0.88rem;
  font-weight: 500;
  line-height: 1.4;
  display: block;
}

.snippet {
  display: block;
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-top: 4px;
  line-height: 1.45;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.fetch-ok {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 8px;
  margin-top: 6px;
  padding: 8px 10px;
  background: rgba(39, 103, 73, 0.08);
  border-radius: 6px;
}

.fetch-title {
  font-size: 0.88rem;
  font-weight: 500;
  color: var(--accent-fetch);
}

.fetch-meta {
  font-size: 0.78rem;
  color: var(--text-muted);
}

.error-msg {
  font-size: 0.85rem;
  color: var(--accent-error);
  margin-top: 6px;
}

.muted {
  font-size: 0.85rem;
  color: var(--text-muted);
}

.finish-block {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: 0.9rem;
  color: var(--accent-finish);
  font-weight: 500;
}

.finish-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: rgba(184, 134, 11, 0.15);
  font-size: 0.75rem;
}
</style>
