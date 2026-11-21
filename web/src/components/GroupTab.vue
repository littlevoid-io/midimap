<script setup lang="ts">
import type { ControlState, GroupAction } from '../protocol'
import { press } from '../state/drag'
import { send } from '../state/host'
import UiButton from './UiButton.vue'

// The first control of the group: the tab sits on the top left of its cell, outside the layout of the grid.
const props = defineProps<{ lead: ControlState }>()

function act(action: GroupAction['action']): void {
  send({ type: 'group', key: props.lead.group, auto: props.lead.auto, action, control: '' })
}
</script>

<template>
  <div
    class="absolute top-0 left-0 z-10 flex w-max -translate-y-3/4 items-center gap-1 rounded-sm py-0.5 pr-0.75 pl-2 text-[11px]"
    :class="lead.auto ? 'bg-auto' : 'bg-line'"
    :style="{ gridRow: lead.row, gridColumn: lead.column }"
  >
    <span class="cursor-grab" @pointerdown="press({ group: { key: lead.group, auto: lead.auto } }, $event)">
      {{ lead.group }}
    </span>
    <UiButton v-if="lead.auto" small @click="act('keep')">Save to map</UiButton>
    <UiButton small @click="act('remove')">Remove</UiButton>
  </div>
</template>
