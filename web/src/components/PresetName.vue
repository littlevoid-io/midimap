<script setup lang="ts">
import { nextTick, ref, useTemplateRef, watch } from 'vue'
import { actions, current, differs, naming, renamePreset } from '../state/presets'
import MapTooltip from './MapTooltip.vue'

// The name of the current preset, `No preset` without one, in `text-base`: `preset<n>` and `No preset` fit the cell
// beside the menu and the page. An accent dot while the surface differs from it. Clicked, the name is edited in place
// (as in `GroupName`): Enter, or leaving the field, renames the preset; Escape leaves the name as it was. After New the
// field opens for the new preset once it is current.
const draft = ref<string | null>(null)
const field = useTemplateRef<HTMLInputElement>('field')

async function edit(): Promise<void> {
  if (!actions.value.rename) return
  draft.value = current.value
  await nextTick()
  field.value?.select()
}

function commit(): void {
  const name = draft.value?.trim()
  draft.value = null
  if (name && name !== current.value) renamePreset(name)
}

watch(current, (name) => {
  if (!naming.value || !name) return
  naming.value = false
  edit()
})
</script>

<template>
  <input
    v-if="draft !== null"
    ref="field"
    v-model="draft"
    aria-label="Name of the preset"
    class="field-sizing-content h-7 max-w-full min-w-12 rounded-control bg-ground/60 px-1 text-base/6 outline-none select-text"
    @keydown.enter="commit"
    @keydown.escape="draft = null"
    @blur="commit"
  />
  <MapTooltip v-else-if="current" text="Rename preset">
    <span
      role="button"
      class="flex h-7 min-w-0 items-center gap-1.5 rounded-control px-1 hover:bg-white/12 active:bg-white/20"
      @click="edit"
    >
      <span class="truncate text-base/6 text-ink-1">{{ current }}</span>
      <i v-if="differs" class="size-1.5 shrink-0 rounded-full bg-accent" aria-label="Differs from the preset" />
    </span>
  </MapTooltip>
  <span v-else class="shrink-0 px-1 text-base/7 whitespace-nowrap text-ink-3">No preset</span>
</template>
