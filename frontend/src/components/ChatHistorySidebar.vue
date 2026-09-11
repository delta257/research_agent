<script setup>
defineProps({
  sessions: { type: Array, default: () => [] },
  activeId: { type: String, default: "" },
  query: { type: String, default: "" },
  collapsed: Boolean,
  disabled: Boolean,
});
defineEmits(["new-chat", "select", "update:query", "toggle"]);
</script>

<template>
  <aside class="chat-sidebar" :class="{ 'chat-sidebar--collapsed': collapsed }">
    <button
      type="button"
      class="chat-sidebar__toggle"
      :class="{ 'chat-sidebar__toggle--expand': collapsed }"
      :aria-label="collapsed ? '展开历史对话' : '折叠历史对话'"
      :aria-expanded="!collapsed"
      @click="$emit('toggle')"
    >
      <AppIcon name="chevron-left" class="chat-sidebar__toggle-icon" />
    </button>
    <div class="chat-sidebar__panel">
      <div class="chat-sidebar__body">
        <div class="chat-sidebar__actions">
          <button
            type="button"
            class="chat-sidebar__action trip-btn trip-btn--primary"
            :disabled="disabled"
            @click="$emit('new-chat')"
          >
            <AppIcon name="plus" />
            <span>新建对话</span>
          </button>
          <div class="chat-sidebar__search page-search">
            <input
              :value="query"
              type="text"
              placeholder="搜索历史对话…"
              :disabled="disabled"
              @input="$emit('update:query', $event.target.value)"
            />
            <AppIcon name="search" />
          </div>
        </div>
        <ul class="chat-history">
          <li
            v-for="item in sessions"
            :key="item.id"
            class="chat-history__item"
            :class="{ active: activeId === item.id }"
            @click="!disabled && $emit('select', item.id)"
          >
            {{ item.title }}
          </li>
        </ul>
      </div>
    </div>
  </aside>
</template>
