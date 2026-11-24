<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef } from 'vue'
import { shaped } from '../curves'
import { OUTSET, TAB } from '../plate'
import { bounds, enclosure, placed } from '../state/geometry'
import { binding, selected, selection } from '../state/panel'
import { selectedRestorable } from '../state/pages'
import CurveIndicator from './CurveIndicator.vue'
import ResetButton from './ResetButton.vue'
import RestoreButton from './RestoreButton.vue'

// TEMPORARY (Q19, option B; `indicator.ts`): the tab of one selected control of a group, in the default color, beside
// the tab of its group (`TabBar`): its label, its curve (`CurveIndicator`), reset and restore. It stands on the plate
// over the cell of the control, right of the group tab where that covers the cell, and left of the group tab where it
// would pass the right edge of the panel. Shown while it holds more than the label.
const GAP = 4
const tab = useTemplateRef<HTMLElement>('tab')
const { width } = useElementSize(tab, undefined, { box: 'border-box' })
const control = computed(() => (binding.value && selection.value.group ? selected.value : null))
const shown = computed(
  () => control.value && (shaped(control.value) || control.value.changed || selectedRestorable.value.length),
)
const place = computed(() => {
  const group = enclosure.value?.tab
  const cell = control.value && placed.value.get(control.value.control)
  if (!group || !cell) return null
  const beside = Math.max(cell.x - OUTSET, group.x + group.width + GAP)
  const x = beside + width.value > bounds.value.width ? group.x - width.value - GAP : beside
  return { left: `${x}px`, top: `${group.y}px`, height: `${TAB.height}px` }
})
</script>

<template>
  <div
    v-if="shown && control && binding && place"
    ref="tab"
    role="toolbar"
    :aria-label="control.label"
    class="pointer-events-auto absolute flex w-max cursor-default items-center gap-px rounded-t-tab border border-b-0 border-hair-2 bg-glass p-0.75 whitespace-nowrap backdrop-blur-glass"
    :style="place"
  >
    <span class="pr-1.5 pl-1 text-value text-ink-2">{{ control.label }}</span>
    <CurveIndicator v-if="shaped(control)" :control class="h-6 w-6.5" />
    <ResetButton :target="binding" :controls="[control]" />
    <RestoreButton />
  </div>
</template>
