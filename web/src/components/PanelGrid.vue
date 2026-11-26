<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef, watchEffect } from 'vue'
import { curveInCell } from '../curves'
import { FIXED, SPACE } from '../kinds'
import { insert } from '../state/drag'
import { bounds, laid } from '../state/geometry'
import { chosen } from '../state/lasso'
import { snapshot } from '../state/panel'
import { performing } from '../state/mode'
import { changes } from '../state/preview'
import ActionMenu from './ActionMenu.vue'
import CellCurve from './CellCurve.vue'
import ControlCell from './ControlCell.vue'
import FixedCell from './FixedCell.vue'
import GroupPlate from './GroupPlate.vue'
import PresetCell from './PresetCell.vue'
import SelectBox from './SelectBox.vue'

// The device: every control at the place the profile gives it, scaled to the panel. The plate of the selection lies
// below the cells, its tab above them; `perform` shows no selection. The display holds the presets. A control has a
// menu of actions in `edit` (`ActionMenu`).
const area = useTemplateRef<HTMLElement>('area')
const { width, height } = useElementSize(area)
watchEffect(() => (bounds.value = { width: Math.floor(width.value), height: Math.floor(height.value) }))
// An empty place of the device is drawn as nothing.
const drawn = computed(() => laid.value.filter(({ control }) => control.kind !== SPACE))
// The cells shown as selected: those the selection rectangle would select while it is dragged.
const shown = computed(() => new Set(chosen.value ?? snapshot.value?.selected))
</script>

<template>
  <!-- No text is selected: a Shift click would. -->
  <main class="cursor-crosshair px-3 pt-1 pb-2 select-none">
    <div ref="area" class="relative size-full">
      <GroupPlate v-if="!performing" layer="below" />
      <template v-for="{ control, place } in drawn" :key="control.control">
        <PresetCell v-if="control.kind === 'display'" :place />
        <FixedCell v-else-if="FIXED.includes(control.kind)" :control :place />
        <ActionMenu v-else :control>
          <ControlCell
            :control
            :place
            :selected="!performing && shown.has(control.control)"
            :insert="control.control === insert"
            :change="changes.get(control.control)"
          />
        </ActionMenu>
        <CellCurve v-if="curveInCell(control, place.width)" :control :place />
      </template>
      <GroupPlate v-if="!performing" layer="above" />
      <SelectBox />
    </div>
  </main>
</template>
