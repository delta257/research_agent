<script setup>
import { ref, computed } from "vue";

const props = defineProps({
  loading: Boolean,
  loadingModels: Boolean,
  providers: { type: Array, default: () => [] },
  selected: { type: Object, required: true },
  fallbackNotice: { type: String, default: "" },
  maxRounds: { type: Number, required: true },
});
const emit = defineEmits(["send", "selectModel", "set-max-rounds"]);
const input = ref("");
const showRounds = ref(false);

const selectedValue = computed({
  get() {
    return `${props.selected.provider}::${props.selected.model}`;
  },
  set(v) {
    const [provider, model] = v.split("::");
    emit("selectModel", provider, model);
  },
});

function submit(event) {
  if (event?.isComposing || event?.keyCode === 229) return;
  if (!input.value.trim() || props.loading) return;
  emit("send", input.value);
  input.value = "";
}
</script>

<template>
  <div class="chat-composer">
    <p v-if="fallbackNotice" class="model-notice">{{ fallbackNotice }}</p>
    <div v-if="showRounds" class="rounds-pop">
      <label>
        最大检索轮次
        <input
          type="number"
          min="1"
          max="10"
          :value="maxRounds"
          :disabled="loading"
          @change="emit('set-max-rounds', Number($event.target.value))"
        />
      </label>
      <p>范围 1–10，默认 5 轮</p>
    </div>
    <div class="chat-composer__input-wrap">
      <input
        v-model="input"
        type="text"
        class="chat-composer__input"
        placeholder="输入分析问题或描述关注的事件、实体…"
        :disabled="loading || loadingModels"
        @keydown.enter="submit"
      />
      <span class="chat-composer__hint">↵</span>
    </div>
    <button
      type="button"
      class="trip-btn trip-btn--ghost composer-icon-btn"
      aria-label="设置检索轮次"
      :disabled="loading"
      @click="showRounds = !showRounds"
    >
      <AppIcon name="cog" />
    </button>
    <select
      class="model-select"
      v-model="selectedValue"
      :disabled="loading || loadingModels"
      aria-label="选择模型"
    >
      <optgroup
        v-for="p in providers"
        :key="p.id"
        :label="p.available ? p.label : `${p.label}（不可用）`"
        :disabled="!p.available || !p.models.length"
      >
        <option
          v-for="m in p.models"
          :key="`${p.id}::${m.id}`"
          :value="`${p.id}::${m.id}`"
        >
          {{ m.label }}
        </option>
      </optgroup>
    </select>
    <button
      type="button"
      class="trip-btn trip-btn--primary"
      :disabled="loading || !input.trim()"
      @click="submit"
    >
      <AppIcon name="paper-plane" />
      {{ loading ? "检索中" : "发送" }}
    </button>
  </div>
</template>
