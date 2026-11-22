<script setup lang="ts">
import { computed } from 'vue'
import { loops, roundedPath } from '../outline'
import type { ControlState } from '../protocol'
import { GAP } from '../zones'

// The outline of the group of the selected control: a dashed line around each patch of its cells that touch, in
// the middle of the gap around them. `width`, `height`: the size of the grid, which has `columns` x `rows` equal
// tracks.
const props = defineProps<{ cells: ControlState[]; columns: number; rows: number; width: number; height: number }>()
const RADIUS = 8

const paths = computed(() => {
  const across = (props.width + GAP) / props.columns
  const down = (props.height + GAP) / props.rows
  return loops(props.cells).map((loop) =>
    roundedPath(
      loop.map((corner) => ({ x: corner.x * across - GAP / 2, y: corner.y * down - GAP / 2 })),
      RADIUS,
    ),
  )
})
</script>

<template>
  <svg class="pointer-events-none absolute inset-0 z-5 size-full overflow-visible" :class="{ auto: cells[0]?.auto }">
    <path v-for="path in paths" :key="path" :d="path" />
  </svg>
</template>

<!-- Placeholder look until the Look phase. One dash and one space are 10 px: the offset moves the line by that. -->
<style scoped>
path {
  fill: none;
  stroke: var(--color-ink);
  stroke-width: 1;
  stroke-dasharray: 6 4;
  animation: march 1.5s linear infinite;
}
.auto path {
  stroke: var(--color-auto);
}
@keyframes march {
  to {
    stroke-dashoffset: -10;
  }
}
</style>
