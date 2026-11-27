<script setup lang="ts">
import { computed } from 'vue'
import type { Dot } from '../overview'

// One page as a small map of the device: a mark per control over the cells it spans, in the color of its binding on
// that page. An SVG, not a grid: Chromium 132 (the Web Render TOP) lays out no grid inside a `<button>`.
// The map is stretched to 2:1, about the shape of the panel, whatever the number of rows and columns of the grid.
const props = defineProps<{ dots: Dot[] }>()
const viewBox = computed(() => {
  const width = Math.max(0, ...props.dots.map((dot) => dot.x + dot.width))
  const height = Math.max(0, ...props.dots.map((dot) => dot.y + dot.height))
  return `0 0 ${width} ${height}`
})
</script>

<template>
  <svg class="block aspect-2/1 h-6.5" preserveAspectRatio="none" :viewBox>
    <rect
      v-for="dot in dots"
      :key="dot.control"
      :x="dot.x"
      :y="dot.y"
      :width="dot.width"
      :height="dot.height"
      rx="0.5"
      :fill="dot.fill"
    />
  </svg>
</template>
