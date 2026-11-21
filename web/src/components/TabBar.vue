<script setup lang="ts">
import { ArrowDownUp, GripVertical, Save, Trash2, X } from '@lucide/vue'
import { computed, onMounted, onUnmounted, onUpdated, ref, useTemplateRef } from 'vue'
import { press } from '../state/drag'
import { act, binding, group, grouped, recolor, selected } from '../state/map'
import ColorMenu from './ColorMenu.vue'
import IconButton from './IconButton.vue'

// The action bar of what is selected: the group of the selected control (dragged by its name), then its binding.
// It sits above a cell, clear of the outlines of the selection and the group and outside the layout of the grid:
// the first cell of the group, or else the selected cell.
const lead = computed(() => grouped.value[0])
const anchor = computed(() => lead.value ?? (binding.value ? selected.value : undefined))
// The grid area of the anchor cell. An absolute grid item ends at the edge of the grid unless its end lines are named.
const place = computed(() => {
  const { row, column } = anchor.value ?? { row: 1, column: 1 }
  return { gridArea: `${row} / ${column} / ${row + 1} / ${column + 1}` }
})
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
      class="pointer-events-auto absolute bottom-full mb-1.5 flex w-max items-center gap-0.5 rounded-sm px-1 py-0.5 text-[11px]"
      :class="[lead?.auto ? 'bg-auto' : 'bg-line', flipped ? 'right-0' : 'left-0']"
    >
      <template v-if="group && lead">
        <span class="flex cursor-grab items-center pr-1" @pointerdown="press(group, $event)">
          <GripVertical class="size-3.5 opacity-60" />{{ lead.group }}
        </span>
        <IconButton label="Sort by parameter order" class="p-0.5" @click="act('sort', group)">
          <ArrowDownUp class="size-3.5" />
        </IconButton>
        <ColorMenu
          v-if="group.kind === 'group'"
          label="Color of the group"
          :color="lead.color"
          @pick="recolor(group, $event)"
        />
        <IconButton v-else label="Save to map" class="p-0.5" @click="act('keep', group)">
          <Save class="size-3.5" />
        </IconButton>
        <IconButton label="Remove group" class="p-0.5" @click="act('remove', group)">
          <Trash2 class="size-3.5" />
        </IconButton>
      </template>
      <template v-if="binding && selected">
        <span class="px-1 opacity-70" :class="{ 'ml-1 border-l border-ink/30 pl-2': group }">
          {{ selected.control }}
        </span>
        <ColorMenu
          v-if="!selected.auto"
          label="Color of the binding"
          :color="selected.color"
          @pick="recolor(binding, $event)"
        />
        <IconButton label="Clear binding" class="p-0.5" @click="act('remove', binding)">
          <X class="size-3.5" />
        </IconButton>
      </template>
    </div>
  </div>
</template>
