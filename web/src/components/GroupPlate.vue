<script setup lang="ts">
import { computed } from 'vue'
import { platePath, tabArea } from '../plate'
import { enclosed, enclosure } from '../state/geometry'
import { snapshot } from '../state/panel'
import { toneStyle } from '../tones'
import ControlOutline from './ControlOutline.vue'
import ControlTab from './ControlTab.vue'
import TabBar from './TabBar.vue'

// The plate of what is selected, tinted with its color. `below` the cells: the plate. Above them: the frosted part
// of the tab that lies over the row above (`tabArea`: not the other islands there), the outline (dashed for the auto group), the tab with its actions. For one
// control of a group, its tab beside the group tab, cut off where it meets the group.
defineProps<{ layer: 'below' | 'above' }>()
const tones = computed(() => toneStyle(enclosed.value[0]?.color))
const auto = computed(() => enclosed.value[0]?.auto)
const glass = computed(() => {
  const found = enclosure.value
  if (!found) return null
  const { x, y, width, height } = tabArea(found)
  const clipPath = `path('${platePath(found, { x: -x, y: -y })}')`
  return { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px`, clipPath }
})
</script>

<template>
  <!-- The tab is rendered before its plate exists: the plate needs its width. -->
  <div class="pointer-events-none absolute inset-0" :class="layer === 'below' ? 'z-0' : 'z-2'" :style="tones">
    <svg v-if="enclosure && layer === 'below'" class="absolute inset-0 size-full overflow-visible">
      <path :d="platePath(enclosure)" class="fill-(--tint)" />
    </svg>
    <template v-if="layer === 'above'">
      <ControlOutline />
      <div v-if="glass" class="glass absolute" :style="glass" />
      <svg v-if="enclosure" class="absolute inset-0 size-full overflow-visible">
        <path :d="platePath(enclosure)" class="edge" :class="{ auto }" />
      </svg>
      <!-- A new tab for each selection: an open popover closes. -->
      <TabBar :key="snapshot?.selected.join(' ')" />
      <ControlTab :key="snapshot?.selected.join(' ')" />
    </template>
  </div>
</template>

<style scoped>
.glass {
  background: color-mix(in srgb, var(--tint) 84%, transparent);
  backdrop-filter: blur(var(--blur-glass));
}
.edge {
  fill: none;
  stroke: color-mix(in oklab, var(--lit) 70%, transparent);
  stroke-width: 1.25;
}
.edge.auto {
  stroke-dasharray: 5 4;
}
</style>
