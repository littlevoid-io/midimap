<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef, watch } from 'vue'
import { common } from '../curves'
import { OUTSET, TAB } from '../plate'
import { SELECTION } from '../selection'
import { enclosed, enclosure, placed, tabWidth } from '../state/geometry'
import { act, binding, openParameters, recolor, recurve, selected, selection } from '../state/panel'
import { tools } from '../state/tools'
import BindingName from './BindingName.vue'
import ColorMenu from './ColorMenu.vue'
import CurveMenu from './CurveMenu.vue'
import GroupPart from './GroupPart.vue'
import IconButton from './IconButton.vue'
import PinButton from './PinButton.vue'
import ResetButton from './ResetButton.vue'
import RestoreButton from './RestoreButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The tab of the plate: the actions of what is selected (`selection`). The group every selected binding is in (by its
// name); a whole group shows nothing else. Then the bindings of several selected controls, or the binding of one
// outside a group, each by a name that drags them (`BindingName`). Inside a group one selected control has its curve after a divider: a
// curve belongs to a binding. Reset shows while a control of the target differs from the preset. Restore shows while a selected control is not at its default binding; without a
// selected binding it is all the bar holds. Last, after a divider, the parameters of what is selected. Its width
// shapes the plate, which places it. Which actions show: `tools` (`tools.ts`), for the layer shown.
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
        <IconButton label="Group bindings" class="h-6 w-6.5" @click="act('group', SELECTION)">
          <SymbolIcon name="group" />
        </IconButton>
        <IconButton v-if="tools.ungroup" label="Ungroup bindings" class="h-6 w-6.5" @click="act('ungroup', SELECTION)">
          <SymbolIcon name="ungroup" />
        </IconButton>
        <ColorMenu label="Color of the bindings" :color="tools.manual[0].color" @pick="recolor(SELECTION, $event)" />
        <CurveMenu
          v-if="tools.curving.length"
          label="Curve of the bindings"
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
    <template v-else-if="binding && selected && tools.group">
      <template v-if="tools.curving.length || tools.reset || tools.restore">
        <span class="mx-1 h-4 w-px bg-white/16" />
        <CurveMenu
          v-if="tools.curving.length"
          :label="`Curve of ${selected.label}`"
          :curve="selected.curve"
          @pick="recurve(binding, $event)"
        />
        <ResetButton v-if="tools.reset" :target="binding" />
        <RestoreButton v-if="tools.restore" />
      </template>
    </template>
    <template v-else-if="binding && selected">
      <BindingName />
      <ColorMenu
        v-if="tools.manual.length"
        label="Color of the binding"
        :color="selected.color"
        @pick="recolor(binding, $event)"
      />
      <CurveMenu
        v-if="tools.curving.length"
        label="Curve of the binding"
        :curve="selected.curve"
        @pick="recurve(binding, $event)"
      />
      <PinButton v-if="tools.manual.length" :target="binding" :pinned="selected.pinned" noun="binding" />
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
    </template>
    <template v-else-if="selection.kind === 'group' && tools.restore">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <RestoreButton />
    </template>
    <template v-if="tools.parameters">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <IconButton label="Open parameters" class="h-6 w-6.5" @click="openParameters(tools.parameters)">
        <SymbolIcon name="parameters" />
      </IconButton>
    </template>
  </div>
</template>
