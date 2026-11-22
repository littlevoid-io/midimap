<script setup lang="ts">
import { computed } from 'vue'
import { curvePath } from '../curves'

// A mapping curve drawn as a line in the current color, stroked like the Lucide icons.
const props = defineProps<{ curve: string }>()
const path = computed(() => curvePath(props.curve))
</script>

<template>
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path :d="path" />
  </svg>
</template>
