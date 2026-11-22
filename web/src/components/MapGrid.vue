<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef } from 'vue'
import { insert } from '../state/drag'
import { begin } from '../state/lasso'
import { controls, grouped, picked, snapshot } from '../state/map'
import { changes } from '../state/preview'
import { GAP } from '../zones'
import ControlCell from './ControlCell.vue'
import GroupOutline from './GroupOutline.vue'
import SelectBox from './SelectBox.vue'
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
       the grid) starts the selection rectangle; without a drag it clears the selection. No text is selected: a
       Shift click would. -->
  <main class="cursor-crosshair px-3 pt-8 pb-1 select-none" @pointerdown.self="begin">
    <div ref="grid" class="relative grid h-full touch-none" :style="tracks" @pointerdown.self="begin">
      <ControlCell
        v-for="control in controls"
        :key="control.control"
        :control
        :selected="picked.includes(control)"
        :insert="control.control === insert"
        :change="changes.get(control.control)"
      />
      <GroupOutline :cells="grouped" :columns :rows :width :height />
      <!-- A new bar for each selection: an open popover closes. -->
      <TabBar :key="snapshot?.selected.join(' ')" />
      <SelectBox />
    </div>
  </main>
</template>
