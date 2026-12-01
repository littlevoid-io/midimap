<script setup lang="ts">
import { computed } from 'vue'
import { curveInCell } from '../curves'
import { placed } from '../state/geometry'
import { act, binding, openParameters, recolor, selected, selection } from '../state/panel'
import { tools } from '../state/tools'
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
// them); the curve while its cell is too narrow to show it (`curveInCell`); ungroup in a group of the map, which takes
// this binding alone out of it; reset, restore, clear; after a divider its
// parameters. Which of them show: `tools` (`tools.ts`), for the layer shown.
const free = computed(() => tools.value.manual.length > 0 && !selection.value.group)
const curved = computed(() => {
  const control = tools.value.curving[0]
  return control && !curveInCell(control, placed.value.get(control.control)?.width ?? 0)
})
</script>

<template>
  <template v-if="selected && binding">
    <BindingName />
    <ColorMenu v-if="free" label="Color of the binding" :color="selected.color" @pick="recolor(binding, $event)" />
    <CurveIndicator v-if="curved" :control="selected" class="h-6 w-6.5" />
    <PinButton v-if="free" :target="binding" :pinned="selected.pinned" noun="binding" />
    <IconButton v-if="tools.ungroup" label="Ungroup binding" class="h-6 w-6.5" @click="act('ungroup', binding)">
      <SymbolIcon name="ungroup" />
    </IconButton>
    <ResetButton v-if="tools.reset" :target="binding" />
    <RestoreButton v-if="tools.restore" />
    <IconButton
      v-if="tools.clear"
      label="Clear binding"
      shortcut="Delete"
      class="h-6 w-6.5"
      @click="act('remove', binding)"
      ><SymbolIcon name="delete"
    /></IconButton>
    <template v-if="tools.parameters">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <IconButton label="Open parameters" class="h-6 w-6.5" @click="openParameters(tools.parameters)">
        <SymbolIcon name="parameters" />
      </IconButton>
    </template>
  </template>
</template>
