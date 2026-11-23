<script setup lang="ts">
import { computed } from 'vue'
import { DOT, dotsOf } from '../overview'
import { controls, snapshot } from '../state/map'
import { bindings, show } from '../state/pages'
import MapTooltip from './MapTooltip.vue'

// Every page as a small map of the device: a dot per control, in the color of its binding on that page. A click
// shows the page. An SVG, not a grid: Chromium 132 (the Web Render TOP) lays out no grid inside a `<button>`.
const pages = computed(() => dotsOf(controls.value, bindings.value, snapshot.value?.pages ?? 0))
const box = computed(() => {
  const dots = pages.value[0] ?? []
  const width = Math.max(0, ...dots.map((dot) => dot.x + DOT.width))
  const height = Math.max(0, ...dots.map((dot) => dot.y + DOT.height))
  return { width, height, viewBox: `0 0 ${width} ${height}` }
})
</script>

<template>
  <nav class="flex items-center gap-1">
    <MapTooltip v-for="(dots, index) in pages" :key="index" :text="`Page ${index + 1}`">
      <button
        :aria-label="`Page ${index + 1}`"
        class="rounded-control px-1.25 py-1 hover:bg-white/10"
        :class="{ 'bg-white/7 inset-ring inset-ring-white/30': index + 1 === snapshot?.page }"
        @click="show(index + 1)"
      >
        <svg class="block" v-bind="box">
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
      </button>
    </MapTooltip>
  </nav>
</template>
