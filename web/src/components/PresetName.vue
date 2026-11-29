<script setup lang="ts">
import { computed, nextTick, ref, useTemplateRef, watch } from 'vue'
import { overflows } from '../overflow'
import { LIVE } from '../presets'
import { actions, current, naming, renamePreset } from '../state/presets'
import PanelTooltip from './PanelTooltip.vue'
import SymbolIcon from './SymbolIcon.vue'

// The name of the current preset, set like the label of a control; the live state: `Live` in a quieter ink after its
// icon. The name, its field and `Live` share one box (`h-6 px-1.75`, as `GroupName`): the text keeps its place when the
// hover fill shows or the field opens. Clicked, the name is edited in place: Enter, or leaving the field, renames the
// preset; Escape leaves the name as it was. After New the field opens for the new preset once it is current. A cut
// name shows in full in the tooltip.
const draft = ref<string | null>(null)
const field = useTemplateRef<HTMLInputElement>('field')
const text = useTemplateRef<HTMLElement>('text')
const clipped = ref(false)
const tip = computed(() => (clipped.value ? `Rename ${current.value}` : 'Rename preset'))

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
    class="field-sizing-content h-6 max-w-full min-w-12 rounded-control bg-ground/60 px-1.75 text-label font-medium outline-none select-text"
    @keydown.enter="commit"
    @keydown.escape="draft = null"
    @blur="commit"
  />
  <PanelTooltip v-else-if="current" :text="tip">
    <span
      role="button"
      class="flex h-6 min-w-0 grow items-center rounded-control px-1.75 text-label font-medium text-ink-1 hover:bg-white/12 active:bg-white/20"
      @pointerenter="clipped = overflows(text)"
      @click="edit"
    >
      <span ref="text" class="truncate">{{ current }}</span>
    </span>
  </PanelTooltip>
  <span v-else class="flex h-6 min-w-0 grow items-center gap-1 px-1.75 text-label font-medium text-ink-2">
    <SymbolIcon name="live" :size="16" class="text-ink-3" /><span class="word">{{ LIVE }}</span>
  </span>
</template>

<style scoped>
/* `Live` leaves its icon alone in a preset cell too narrow for both beside the buttons (`preset` container,
   `PresetCell`: under 125 px). */
@container preset (max-width: 124.99px) {
  .word {
    display: none;
  }
}
</style>
