<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef } from 'vue'
import { OUTSET, TAB } from '../plate'
import { bounds, enclosure, placed } from '../state/geometry'
import { binding, selected, selection } from '../state/panel'
import ControlPart from './ControlPart.vue'

// The tab of one selected bound control of a group, in the default color, beside the tab of its group (`TabBar`): the
// actions on that control (`ControlPart`). It stands on the plate over the cell of the control, right of the group tab
// where that covers the cell, and left of the group tab where it would pass the right edge of the panel. Outside a
// group the tab of the plate is the tab of the control.
const GAP = 4
const tab = useTemplateRef<HTMLElement>('tab')
const { width } = useElementSize(tab, undefined, { box: 'border-box' })
const place = computed(() => {
  const group = enclosure.value?.tab
  const cell = binding.value && selection.value.group && selected.value && placed.value.get(selected.value.control)
  if (!group || !cell) return null
  const beside = Math.max(cell.x - OUTSET, group.x + group.width + GAP)
  const x = beside + width.value > bounds.value.width ? group.x - width.value - GAP : beside
  return { left: `${x}px`, top: `${group.y}px`, height: `${TAB.height}px` }
})
</script>

<template>
  <div
    v-if="place"
    ref="tab"
    role="toolbar"
    :aria-label="selected?.control"
    class="pointer-events-auto absolute flex w-max cursor-default items-center gap-px rounded-t-tab border border-b-0 border-hair-2 bg-glass p-0.75 whitespace-nowrap backdrop-blur-glass"
    :style="place"
  >
    <ControlPart />
  </div>
</template>
