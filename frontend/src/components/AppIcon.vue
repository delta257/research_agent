<script setup>
import { FontAwesomeIcon } from "@fortawesome/vue-fontawesome";
import { iconMap } from "../icons.js";

defineProps({
  name: { type: String, required: true },
});
</script>

<template>
  <FontAwesomeIcon v-if="iconMap[name]" :icon="iconMap[name]" aria-hidden="true" />
</template>
