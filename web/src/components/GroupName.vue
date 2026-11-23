<script setup lang="ts">
import { nextTick, ref, useTemplateRef } from 'vue'
import type { Target } from '../protocol'
import { press } from '../state/drag'
import { rename } from '../state/map'
import MapTooltip from './MapTooltip.vue'

// The name of a group in the tab bar. Dragged, it moves the group (not while it is `pinned`). Clicked, the name of a
// group of the map is edited in place: Enter, or leaving the field, renames the group; Escape leaves the name as it
// was.
const props = defineProps<{ group: Target; name: string; pinned?: boolean }>()
// The name while it is edited.
const draft = ref<string | null>(null)
const field = useTemplateRef<HTMLInputElement>('field')

async function edit(): Promise<void> {
  if (props.group.kind !== 'group') return
  draft.value = props.name
  await nextTick()
  field.value?.select()
}

function commit(): void {
  const name = draft.value?.trim()
  draft.value = null
  if (name && name !== props.name) rename(props.group, name)
}
</script>

<template>
  <input
    v-if="draft !== null"
    ref="field"
    v-model="draft"
    aria-label="Name of the group"
    class="field-sizing-content h-6 min-w-8 rounded-control bg-ground/60 px-1.75 text-label font-medium outline-none select-text"
    @keydown.enter="commit"
    @keydown.escape="draft = null"
    @blur="commit"
  />
  <MapTooltip v-else :text="pinned ? 'Rename group' : 'Rename or drag group'">
    <span
      role="button"
      class="flex h-6 items-center rounded-control px-1.75 text-label font-medium hover:bg-white/12 active:bg-white/20"
      :class="pinned ? 'cursor-default' : 'cursor-grab'"
      @pointerdown="pinned || press(group, $event)"
      @click="edit"
    >
      {{ name }}
    </span>
  </MapTooltip>
</template>
