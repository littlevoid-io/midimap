<script setup lang="ts">
import { computed } from 'vue'
import { DOT, dotsOf } from '../overview'
import { controls, snapshot } from '../state/map'
import { bindings, show } from '../state/pages'
import MapTooltip from './MapTooltip.vue'

// Every page as a small map of the device: a dot per control, in the color of its binding on that page. A click
// shows the page. The draft (the empty page after the last one) has a dashed frame and a dimmed, blurred `Draft` overlay.
// An SVG, not a grid: Chromium 132 (the Web Render TOP) lays out no grid inside a `<button>`.
const pages = computed(() => dotsOf(controls.value, bindings.value, snapshot.value?.pages ?? 0))
const box = computed(() => {
  const dots = pages.value[0] ?? []
  const width = Math.max(0, ...dots.map((dot) => dot.x + DOT.width))
  const height = Math.max(0, ...dots.map((dot) => dot.y + DOT.height))
  return { width, height, viewBox: `0 0 ${width} ${height}` }
})
const draft = computed(() => (snapshot.value?.draft ? snapshot.value.page : 0))
const CURRENT = 'bg-white/7 inset-ring inset-ring-white/30'
const DRAFT = 'bg-white/7 outline-1 -outline-offset-1 outline-dashed outline-white/40'
</script>

<template>
  <nav class="flex items-center gap-1">
    <MapTooltip
      v-for="(dots, index) in pages"
      :key="index"
      :text="index + 1 === draft ? `Page ${index + 1}: draft, gone once left without a binding` : `Page ${index + 1}`"
    >
      <button
        :aria-label="`Page ${index + 1}`"
        class="relative rounded-control px-1.25 py-1 hover:bg-white/10"
        :class="index + 1 === draft ? DRAFT : index + 1 === snapshot?.page ? CURRENT : ''"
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
        <span
          v-if="index + 1 === draft"
          class="absolute inset-0 flex items-center justify-center rounded-control bg-black/45 text-name font-medium text-ink-1 backdrop-blur-[1.5px]"
        >
          Draft
        </span>
      </button>
    </MapTooltip>
  </nav>
</template>
