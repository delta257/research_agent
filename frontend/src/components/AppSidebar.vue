<script setup>
defineProps({
  collapsed: Boolean,
});
defineEmits(["toggle"]);
</script>

<template>
  <nav class="sidebar-nav" :class="{ 'sidebar-nav--collapsed': collapsed }">
    <div class="system-title-bar">
      <div class="system-title-bar__inner">
        <button
          type="button"
          class="system-title-bar__mark"
          :aria-label="collapsed ? '展开侧栏' : '折叠侧栏'"
          :aria-expanded="!collapsed"
          @click="$emit('toggle')"
        >
          <AppIcon name="shield-alt" />
        </button>
        <div v-show="!collapsed" class="system-title-bar__text">
          <p class="system-title-bar__eyebrow">Country Monitor</p>
          <h1 class="system-title-bar__name">国别监测系统</h1>
        </div>
      </div>
    </div>
    <div class="nav-scroll">
      <div class="nav-group">
        <button type="button" class="nav-btn active" aria-current="page" title="智能分析">
          <AppIcon name="robot" />
          <span v-show="!collapsed">智能分析</span>
        </button>
      </div>
    </div>
  </nav>
</template>
