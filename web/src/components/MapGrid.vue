<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef, watchEffect } from 'vue'
import { FIXED, SPACE } from '../kinds'
import { insert } from '../state/drag'
import { bounds, laid } from '../state/geometry'
import { begin } from '../state/lasso'
import { picked } from '../state/map'
import { changes } from '../state/preview'
import ControlCell from './ControlCell.vue'
import FixedCell from './FixedCell.vue'
import GroupPlate from './GroupPlate.vue'
import SelectBox from './SelectBox.vue'

// The device: every control at the place the profile gives it, scaled to the map. The plate of the selection lies
// below the cells, its tab above them.
const area = useTemplateRef<HTMLElement>('area')
const { width, height } = useElementSize(area)
watchEffect(() => (bounds.value = { width: Math.floor(width.value), height: Math.floor(height.value) }))
// An empty place of the device is drawn as nothing.
const drawn = computed(() => laid.value.filter(({ control }) => control.kind !== SPACE))
</script>

<template>
  <!-- A press on empty space starts the selection rectangle; without a drag it clears the selection. No text is
       selected: a Shift click would. -->
  <main class="cursor-crosshair px-3 pt-1 pb-2 select-none" @pointerdown.self="begin">
    <div ref="area" class="relative size-full touch-none" @pointerdown.self="begin">
      <GroupPlate layer="below" />
      <template v-for="{ control, place } in drawn" :key="control.control">
        <FixedCell v-if="FIXED.includes(control.kind)" :control :place />
        <ControlCell
          v-else
          :control
          :place
          :selected="picked.includes(control)"
          :insert="control.control === insert"
          :change="changes.get(control.control)"
        />
      </template>
      <GroupPlate layer="above" />
      <SelectBox />
    </div>
  </main>
</template>
