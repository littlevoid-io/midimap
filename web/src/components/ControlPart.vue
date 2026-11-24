<script setup lang="ts">
import { computed } from 'vue'
import { curveInCell, shaped } from '../curves'
import { parametersOf } from '../selection'
import { placed } from '../state/geometry'
import { act, binding, openParameters, recolor, selected, selection } from '../state/panel'
import BindingName from './BindingName.vue'
import ColorMenu from './ColorMenu.vue'
import CurveIndicator from './CurveIndicator.vue'
import IconButton from './IconButton.vue'
import PinButton from './PinButton.vue'
import ResetButton from './ResetButton.vue'
import RestoreButton from './RestoreButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The actions on the one selected bound control, on its tab (`ControlTab` in a group, the tab of the plate outside
// one): the name of the control, which drags its binding; color and pin outside a group (in one, the group holds
// them); the curve while its cell is too narrow to show it (`curveInCell`); reset, restore, clear; after a divider its
// parameters.
const free = computed(() => selected.value && !selected.value.auto && !selection.value.group)
const curved = computed(() => {
  const control = selected.value
  return control && shaped(control) && !curveInCell(control, placed.value.get(control.control)?.width ?? 0)
})
const parameters = computed(() => parametersOf(selection.value))
</script>

<template>
  <template v-if="selected && binding">
    <BindingName />
    <ColorMenu v-if="free" label="Color of the binding" :color="selected.color" @pick="recolor(binding, $event)" />
    <CurveIndicator v-if="curved" :control="selected" class="h-6 w-6.5" />
    <PinButton v-if="free" :target="binding" :pinned="selected.pinned" noun="binding" />
    <ResetButton :target="binding" :controls="[selected]" />
    <RestoreButton />
    <IconButton label="Clear binding" shortcut="Delete" class="h-6 w-6.5" @click="act('remove', binding)"
      ><SymbolIcon name="delete"
    /></IconButton>
    <template v-if="parameters">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <IconButton label="Open parameters" class="h-6 w-6.5" @click="openParameters(parameters)">
        <SymbolIcon name="parameters" />
      </IconButton>
    </template>
  </template>
</template>
