<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef } from 'vue'
import { insert } from '../state/drag'
import { controls, grouped, select, snapshot } from '../state/map'
import { changes } from '../state/preview'
import { GAP } from '../zones'
import ControlCell from './ControlCell.vue'
import GroupOutline from './GroupOutline.vue'
import TabBar from './TabBar.vue'

// The grid of the device: the profile gives every control its row and column. All tracks are equal.
const columns = computed(() => Math.max(1, ...controls.value.map((control) => control.column)))
const rows = computed(() => Math.max(1, ...controls.value.map((control) => control.row)))
const tracks = computed(() => ({
  gap: `${GAP}px`,
  gridTemplateColumns: `repeat(${columns.value}, minmax(0, 1fr))`,
  gridTemplateRows: `repeat(${rows.value}, minmax(0, 1fr))`,
}))
const { width, height } = useElementSize(useTemplateRef<HTMLElement>('grid'))
</script>

<template>
  <!-- The top padding holds the tab bar of a cell in the first row. A press on empty space (the padding, a gap of
       the grid) clears the selection; a press, not a click: the click after a drag lands on the grid. -->
  <main class="px-3 pt-8 pb-1" @pointerdown.self="select('')">
    <div ref="grid" class="relative grid h-full touch-none" :style="tracks" @pointerdown.self="select('')">
      <ControlCell
        v-for="control in controls"
        :key="control.control"
        :control
        :selected="control.control === snapshot?.selected"
        :insert="control.control === insert"
        :change="changes.get(control.control)"
      />
      <GroupOutline :cells="grouped" :columns :rows :width :height />
      <!-- A new bar for each selected control: an open popover closes. -->
      <TabBar :key="snapshot?.selected" />
    </div>
  </main>
</template>
