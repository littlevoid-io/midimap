<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef, watch } from 'vue'
import { common } from '../curves'
import { OUTSET, TAB } from '../plate'
import { SELECTION } from '../selection'
import { enclosed, enclosure, placed, tabWidth } from '../state/geometry'
import { act, binding, openParameters, recolor, recurve, selection } from '../state/panel'
import { tools } from '../state/tools'
import BindingName from './BindingName.vue'
import ColorMenu from './ColorMenu.vue'
import ControlPart from './ControlPart.vue'
import CurveMenu from './CurveMenu.vue'
import GroupPart from './GroupPart.vue'
import IconButton from './IconButton.vue'
import PinButton from './PinButton.vue'
import ResetButton from './ResetButton.vue'
import RestoreButton from './RestoreButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The tab of the plate: the actions of what is selected (`selection`). The group every selected binding is in (by its
// name). The bindings of several selected controls, by a name that drags them (`BindingName`). One selected binding
// outside a group: this tab is the tab of its control (`ControlPart`); inside a group the control has a tab of its
// own beside this one (`ControlTab`). Reset shows while a control of the target differs from the preset. Restore
// shows while a selected control is not at its default binding; without a selected binding it is all the bar holds.
// Last, after a divider, the parameters of a group or of several bindings; one binding has them on the tab of its
// control. Its width shapes the plate, which places it. Which actions show: `tools` (`tools.ts`), for the layer shown.
const bar = useTemplateRef<HTMLElement>('bar')
const { width } = useElementSize(bar, undefined, { box: 'border-box' })
// A bar that is not laid out yet measures 0: the plate keeps the width before.
watch(width, (now) => {
  if (now) tabWidth.value = Math.ceil(now)
})
// Before the plate is known: on top of the plate of the first cell.
const place = computed(() => {
  const first = enclosed.value[0] && placed.value.get(enclosed.value[0].control)
  const tab = enclosure.value?.tab ?? (first && { x: first.x - OUTSET, y: first.y - OUTSET - TAB.height })
  return tab ? { left: `${tab.x}px`, top: `${tab.y}px`, height: `${TAB.height}px` } : null
})
</script>

<template>
  <div
    v-if="place"
    ref="bar"
    role="toolbar"
    aria-label="Selection"
    class="pointer-events-auto absolute flex w-max cursor-default items-center gap-px p-0.75 whitespace-nowrap"
    :style="place"
  >
    <GroupPart v-if="tools.group" :group="tools.group" :lead="selection.members[0]" />
    <template v-if="!selection.bound.length">
      <span class="pr-1.5 pl-1 text-value text-ink-2">{{
        selection.control?.control ?? `${selection.picked.length} selected`
      }}</span>
      <RestoreButton v-if="tools.restore" />
    </template>
    <template v-else-if="selection.kind === 'controls'">
      <span v-if="tools.group" class="mx-1 h-4 w-px bg-white/16" />
      <BindingName />
      <template v-if="tools.manual.length">
        <IconButton
          :label="tools.join ? `Add to ${tools.join}` : 'Group bindings'"
          class="h-6 w-6.5"
          @click="act('group', SELECTION)"
        >
          <SymbolIcon name="group" />
        </IconButton>
        <IconButton v-if="tools.ungroup" label="Ungroup bindings" class="h-6 w-6.5" @click="act('ungroup', SELECTION)">
          <SymbolIcon name="ungroup" />
        </IconButton>
        <ColorMenu label="Color of the bindings" :color="tools.manual[0].color" @pick="recolor(SELECTION, $event)" />
        <CurveMenu
          v-if="tools.curving.length"
          label="Curve of the bindings"
          class="h-6 w-6.5"
          :curve="common(tools.curving)"
          @pick="recurve(SELECTION, $event)"
        />
        <PinButton :target="SELECTION" :pinned="tools.manual.every((control) => control.pinned)" noun="bindings" />
      </template>
      <ResetButton v-if="tools.reset" :target="SELECTION" />
      <RestoreButton v-if="tools.restore" />
      <IconButton
        v-if="tools.clear"
        label="Clear bindings"
        shortcut="Delete"
        class="h-6 w-6.5"
        @click="act('remove', SELECTION)"
        ><SymbolIcon name="delete"
      /></IconButton>
    </template>
    <ControlPart v-else-if="binding && !selection.group" />
    <template v-else-if="selection.kind === 'group' && tools.restore">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <RestoreButton />
    </template>
    <template v-if="tools.parameters && !binding">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <IconButton label="Open parameters" class="h-6 w-6.5" @click="openParameters(tools.parameters)">
        <SymbolIcon name="parameters" />
      </IconButton>
    </template>
  </div>
</template>
