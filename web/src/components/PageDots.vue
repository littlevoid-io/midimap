<script setup lang="ts">
import { computed } from 'vue'
import { DOT, type Dot } from '../overview'

// One page as a small map of the device: a dot per control, in the color of its binding on that page.
// An SVG, not a grid: Chromium 132 (the Web Render TOP) lays out no grid inside a `<button>`.
const props = defineProps<{ dots: Dot[] }>()
const box = computed(() => {
  const width = Math.max(0, ...props.dots.map((dot) => dot.x + DOT.width))
  const height = Math.max(0, ...props.dots.map((dot) => dot.y + DOT.height))
  return { width, height, viewBox: `0 0 ${width} ${height}` }
})
</script>

<template>
  <svg class="block h-6.5 w-auto" v-bind="box">
    <rect
      v-for="dot in dots"
      :key="dot.control"
      :x="dot.x"
      :y="dot.y"
      :width="DOT.width"
      :height="DOT.height"
      rx="0.5"
      :fill="dot.fill"
    />
  </svg>
</template>
