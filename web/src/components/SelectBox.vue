<script setup lang="ts">
import { computed } from 'vue'
import { box } from '../state/lasso'

// The selection rectangle while it is dragged.
const place = computed(() => {
  const { left, top, width, height } = box.value ?? { left: 0, top: 0, width: 0, height: 0 }
  return { left: `${left}px`, top: `${top}px`, width: `${width}px`, height: `${height}px` }
})
</script>

<template>
  <div v-if="box" class="pointer-events-none fixed z-20 rounded-xs border border-ink-2/70 bg-ink-1/6" :style="place" />
</template>
