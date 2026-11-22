<script setup lang="ts">
import { ArrowDownUp, Group, Save, Trash2, Ungroup, X } from '@lucide/vue'
import { computed, onMounted, onUnmounted, onUpdated, ref, useTemplateRef } from 'vue'
import { act, binding, group, grouped, picked, recolor, selected, SELECTION } from '../state/map'
import ColorMenu from './ColorMenu.vue'
import GroupName from './GroupName.vue'
import IconButton from './IconButton.vue'
import PinButton from './PinButton.vue'

// The action bar of what is selected: the group every selected control is in (dragged by its name), then the
// binding of the one selected control, or the bindings of several. It sits above a cell, clear of the outlines and
// outside the layout of the grid: the first cell of the group, or else the first selected cell with a binding.
const lead = computed(() => grouped.value[0])
const bound = computed(() => picked.value.filter((control) => control.target))
const many = computed(() => picked.value.length > 1 && bound.value.length > 0)
// The selected bindings of the map: an auto row is in no group of the map and has no color.
const manual = computed(() => bound.value.filter((control) => !control.auto))
// A pinned group neither moves nor sorts until it is unpinned.
const fixed = computed(() => group.value?.kind === 'group' && grouped.value.every((control) => control.pinned))
const anchor = computed(() => lead.value ?? bound.value[0])
// The grid area of the anchor cell. An absolute grid item ends at the edge of the grid unless its end lines are named.
const place = computed(() => {
  const { row, column } = anchor.value ?? { row: 1, column: 1 }
  return { gridArea: `${row} / ${column} / ${row + 1} / ${column + 1}` }
})
// The line between the group part and the part after it.
const DIVIDED = 'ml-1 border-l border-ink/30 pl-2'
const area = useTemplateRef<HTMLElement>('area')
const bar = useTemplateRef<HTMLElement>('bar')
// The bar grows to the left of its cell where it would leave the grid on the right.
const flipped = ref(false)

function fit(): void {
  const grid = area.value?.parentElement
  if (!area.value || !bar.value || !grid) return
  flipped.value = area.value.getBoundingClientRect().left + bar.value.offsetWidth > grid.getBoundingClientRect().right
}

onMounted(() => {
  fit()
  addEventListener('resize', fit)
})
onUpdated(fit)
onUnmounted(() => removeEventListener('resize', fit))
</script>

<template>
  <div v-if="anchor" ref="area" class="pointer-events-none absolute inset-0 z-10" :style="place">
    <div
      ref="bar"
      class="pointer-events-auto absolute bottom-full cursor-default mb-1.5 flex w-max items-center gap-0.5 rounded-sm px-1 py-0.5 text-[11px]"
      :class="[lead?.auto ? 'bg-auto' : 'bg-line', flipped ? 'right-0' : 'left-0']"
    >
      <template v-if="group && lead">
        <GroupName :group :name="lead.group" :pinned="fixed" />
        <IconButton label="Sort by parameter order" class="p-0.5" :disabled="fixed" @click="act('sort', group)">
          <ArrowDownUp class="size-3.5" />
        </IconButton>
        <template v-if="group.kind === 'group'">
          <ColorMenu label="Color of the group" :color="lead.color" @pick="recolor(group, $event)" />
          <PinButton :target="group" :pinned="fixed" noun="group" />
          <IconButton label="Ungroup" class="p-0.5" @click="act('ungroup', group)">
            <Ungroup class="size-3.5" />
          </IconButton>
        </template>
        <IconButton v-else label="Save to map" class="p-0.5" @click="act('keep', group)">
          <Save class="size-3.5" />
        </IconButton>
        <IconButton label="Remove group" class="p-0.5" @click="act('remove', group)">
          <Trash2 class="size-3.5" />
        </IconButton>
      </template>
      <template v-if="many">
        <span class="px-1 opacity-70" :class="{ [DIVIDED]: group }">{{ bound.length }} bindings</span>
        <template v-if="manual.length">
          <IconButton label="Group bindings" class="p-0.5" @click="act('group', SELECTION)">
            <Group class="size-3.5" />
          </IconButton>
          <IconButton
            v-if="manual.some((control) => control.group)"
            label="Ungroup bindings"
            class="p-0.5"
            @click="act('ungroup', SELECTION)"
          >
            <Ungroup class="size-3.5" />
          </IconButton>
          <ColorMenu label="Color of the bindings" :color="manual[0].color" @pick="recolor(SELECTION, $event)" />
          <PinButton :target="SELECTION" :pinned="manual.every((control) => control.pinned)" noun="bindings" />
        </template>
        <IconButton label="Clear bindings" class="p-0.5" @click="act('remove', SELECTION)">
          <X class="size-3.5" />
        </IconButton>
      </template>
      <template v-else-if="binding && selected">
        <span class="px-1 opacity-70" :class="{ [DIVIDED]: group }">
          {{ selected.control }}
        </span>
        <ColorMenu
          v-if="!selected.auto"
          label="Color of the binding"
          :color="selected.color"
          @pick="recolor(binding, $event)"
        />
        <PinButton v-if="!selected.auto" :target="binding" :pinned="selected.pinned" noun="binding" />
        <IconButton label="Clear binding" class="p-0.5" @click="act('remove', binding)">
          <X class="size-3.5" />
        </IconButton>
      </template>
    </div>
  </div>
</template>
