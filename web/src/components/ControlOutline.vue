<script setup lang="ts">
import { computed, useId } from 'vue'
import { platePath, tabPath } from '../plate'
import { controlPlace, enclosure } from '../state/geometry'

// The glass and outline of the tab of one selected control of a group (`controlTab`), as the tab of the plate outside
// a group: neutral glass, a 1 px hairline. Both are cut by the area of the group, so the tab ends at the outline of
// the group tab and the plate: it reads as tucked under them. The glass: even-odd of the tab and the group, which
// inside the tab leaves the tab minus the group. The outline: a mask without the group and its edge, so its bottom
// edge goes where it lies on the top edge of the plate.
const id = useId()
const group = computed(() => enclosure.value && platePath(enclosure.value))
const glass = computed(() => {
  const found = controlPlace.value
  if (!found || !enclosure.value) return null
  const { x, y, width, height } = found.tab
  const by = { x: -x, y: -y }
  const clipPath = `path(evenodd, '${tabPath(found, { by })} ${platePath(enclosure.value, by)}')`
  return { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px`, clipPath }
})
</script>

<template>
  <template v-if="controlPlace && group && glass">
    <div class="absolute bg-glass backdrop-blur-glass" :style="glass" />
    <svg class="absolute inset-0 size-full overflow-visible">
      <mask :id>
        <rect v-bind="controlPlace.tab" class="fill-white" />
        <path :d="group" class="fill-black stroke-black" stroke-width="2.5" />
      </mask>
      <path :d="tabPath(controlPlace, { inset: 0.5 })" :mask="`url(#${id})`" class="fill-none stroke-hair-2" />
    </svg>
  </template>
</template>
