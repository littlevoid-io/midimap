<script setup lang="ts">
import { Group, Ungroup, X } from '@lucide/vue'
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef, watch } from 'vue'
import { OUTSET, TAB } from '../plate'
import { enclosed, enclosure, placed, tabWidth } from '../state/geometry'
import { act, binding, group, grouped, picked, recolor, selected, SELECTION } from '../state/map'
import ColorMenu from './ColorMenu.vue'
import GroupPart from './GroupPart.vue'
import IconButton from './IconButton.vue'
import PinButton from './PinButton.vue'

// The tab of the plate: the actions of what is selected. The group every selected control is in (by its name), then
// the bindings of several; the binding of one selected control (by the name of its control) only outside a group.
// Its width shapes the plate, which places it.
const bound = computed(() => picked.value.filter((control) => control.target))
const many = computed(() => picked.value.length > 1 && bound.value.length > 0)
// The selected bindings of the map: an auto row is in no group of the map and has no color.
const manual = computed(() => bound.value.filter((control) => !control.auto))
// The selection is in a group (of the map or the auto group): one control shows the group part only.
const grouping = computed(() => Boolean(group.value && grouped.value.length))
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
    class="pointer-events-auto absolute flex w-max cursor-default items-center gap-px p-0.75 whitespace-nowrap"
    :style="place"
  >
    <GroupPart v-if="group && grouping" :group :lead="grouped[0]" />
    <span v-if="grouping && many" class="mx-1 h-4 w-px bg-white/16" />
    <template v-if="many">
      <span class="pr-1.5 pl-1 text-value text-ink-2">{{ bound.length }} selected</span>
      <template v-if="manual.length">
        <IconButton label="Group bindings" class="h-6 w-6.5" @click="act('group', SELECTION)">
          <Group class="size-4" />
        </IconButton>
        <IconButton
          v-if="manual.some((control) => control.group)"
          label="Ungroup bindings"
          class="h-6 w-6.5"
          @click="act('ungroup', SELECTION)"
        >
          <Ungroup class="size-4" />
        </IconButton>
        <ColorMenu label="Color of the bindings" :color="manual[0].color" @pick="recolor(SELECTION, $event)" />
        <PinButton :target="SELECTION" :pinned="manual.every((control) => control.pinned)" noun="bindings" />
      </template>
      <IconButton label="Clear bindings" class="h-6 w-6.5" @click="act('remove', SELECTION)"
        ><X class="size-4"
      /></IconButton>
    </template>
    <template v-else-if="binding && selected && !grouping">
      <span class="pr-1.5 pl-1 text-value text-ink-2">{{ selected.control }}</span>
      <ColorMenu
        v-if="!selected.auto"
        label="Color of the binding"
        :color="selected.color"
        @pick="recolor(binding, $event)"
      />
      <PinButton v-if="!selected.auto" :target="binding" :pinned="selected.pinned" noun="binding" />
      <IconButton label="Clear binding" class="h-6 w-6.5" @click="act('remove', binding)"
        ><X class="size-4"
      /></IconButton>
    </template>
  </div>
</template>
