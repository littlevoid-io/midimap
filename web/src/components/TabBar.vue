<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef, watch } from 'vue'
import { common, shaped } from '../curves'
import { INDICATOR } from '../indicator'
import { OUTSET, TAB } from '../plate'
import { parametersOf, SELECTION } from '../selection'
import { enclosed, enclosure, placed, tabWidth } from '../state/geometry'
import { act, binding, openParameters, recolor, recurve, selected, selection } from '../state/panel'
import { selectedRestorable } from '../state/pages'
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
// shapes the plate, which places it.
// The selected bindings of the map: an auto row is in no group of the map and has no color.
const manual = computed(() => selection.value.bound.filter((control) => !control.auto))
// The selected bindings of the map whose value a curve shapes.
const curving = computed(() => manual.value.filter(shaped))
// What the parameters button opens; null: no button.
const parameters = computed(() => parametersOf(selection.value))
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
    <GroupPart v-if="selection.group" :group="selection.group" :lead="selection.members[0]" />
    <template v-if="!selection.bound.length">
      <span class="pr-1.5 pl-1 text-value text-ink-2">{{
        selection.control?.control ?? `${selection.picked.length} selected`
      }}</span>
      <RestoreButton />
    </template>
    <template v-else-if="selection.kind === 'controls'">
      <span v-if="selection.group" class="mx-1 h-4 w-px bg-white/16" />
      <BindingName />
      <template v-if="manual.length">
        <IconButton label="Group bindings" class="h-6 w-6.5" @click="act('group', SELECTION)">
          <SymbolIcon name="group" />
        </IconButton>
        <IconButton
          v-if="manual.some((control) => control.group)"
          label="Ungroup bindings"
          class="h-6 w-6.5"
          @click="act('ungroup', SELECTION)"
        >
          <SymbolIcon name="ungroup" />
        </IconButton>
        <ColorMenu label="Color of the bindings" :color="manual[0].color" @pick="recolor(SELECTION, $event)" />
        <CurveMenu
          v-if="curving.length"
          label="Curve of the bindings"
          class="h-6 w-6.5"
          :curve="common(curving)"
          @pick="recurve(SELECTION, $event)"
        />
        <PinButton :target="SELECTION" :pinned="manual.every((control) => control.pinned)" noun="bindings" />
      </template>
      <ResetButton :target="SELECTION" :controls="selection.bound" />
      <RestoreButton />
      <IconButton label="Clear bindings" shortcut="Delete" class="h-6 w-6.5" @click="act('remove', SELECTION)"
        ><SymbolIcon name="delete"
      /></IconButton>
    </template>
    <template v-else-if="binding && selected && selection.group">
      <!-- TEMPORARY (Q19): option B shows this part on the tab of the control (`ControlTab`). -->
      <template
        v-if="
          INDICATOR === 'cell' &&
          ((!selected.auto && shaped(selected)) || selected.changed || selectedRestorable.length)
        "
      >
        <span class="mx-1 h-4 w-px bg-white/16" />
        <CurveMenu
          v-if="!selected.auto && shaped(selected)"
          :label="`Curve of ${selected.label}`"
          class="h-6 w-6.5"
          :curve="selected.curve"
          @pick="recurve(binding, $event)"
        />
        <ResetButton :target="binding" :controls="[selected]" />
        <RestoreButton />
      </template>
    </template>
    <template v-else-if="binding && selected">
      <BindingName />
      <ColorMenu
        v-if="!selected.auto"
        label="Color of the binding"
        :color="selected.color"
        @pick="recolor(binding, $event)"
      />
      <CurveMenu
        v-if="!selected.auto && shaped(selected)"
        label="Curve of the binding"
        class="h-6 w-6.5"
        :curve="selected.curve"
        @pick="recurve(binding, $event)"
      />
      <PinButton v-if="!selected.auto" :target="binding" :pinned="selected.pinned" noun="binding" />
      <ResetButton :target="binding" :controls="[selected]" />
      <RestoreButton />
      <IconButton label="Clear binding" shortcut="Delete" class="h-6 w-6.5" @click="act('remove', binding)"
        ><SymbolIcon name="delete"
      /></IconButton>
    </template>
    <template v-else-if="selection.kind === 'group' && selectedRestorable.length">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <RestoreButton />
    </template>
    <template v-if="parameters">
      <span class="mx-1 h-4 w-px bg-white/16" />
      <IconButton label="Open parameters" class="h-6 w-6.5" @click="openParameters(parameters)">
        <SymbolIcon name="parameters" />
      </IconButton>
    </template>
  </div>
</template>
