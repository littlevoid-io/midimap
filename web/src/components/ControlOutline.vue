<script setup lang="ts">
import { computed, useId } from 'vue'
import { platePath, tabPath } from '../plate'
import { controlPlace, enclosure } from '../state/geometry'

// The glass and outline of the tab of one selected control of a group (`controlTab`), as the tab of the plate outside
// a group: neutral glass, a 1 px hairline, open at the bottom. Both are cut by the area of the group, so the tab ends
// at the outline of the group tab and the plate: it reads as tucked under them. The cut is even-odd of the tab and the
// group: inside the tab that leaves the tab minus the group.
const id = useId()
const cut = computed(() => {
  const found = controlPlace.value
  return found && enclosure.value && `${tabPath(found)} ${platePath(enclosure.value)}`
})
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
  <template v-if="controlPlace && cut && glass">
    <div class="absolute bg-glass backdrop-blur-glass" :style="glass" />
    <svg class="absolute inset-0 size-full overflow-visible">
      <clipPath :id>
        <path :d="cut" clip-rule="evenodd" />
      </clipPath>
      <path :d="tabPath(controlPlace, { inset: 0.5 })" :clip-path="`url(#${id})`" class="fill-none stroke-hair-2" />
    </svg>
  </template>
</template>
