<script setup lang="ts">
import { ToggleGroupItem, ToggleGroupRoot } from 'reka-ui'
import { computed } from 'vue'
import { lookOf, type Look } from '../layers'
import { addLayer, draft, layers, pickLayer, shown } from '../state/layers'
import { performing } from '../state/mode'
import { snapshot } from '../state/panel'
import IconButton from './IconButton.vue'
import PanelTooltip from './PanelTooltip.vue'
import SymbolIcon from './SymbolIcon.vue'

// One toggle per layer, numbered from 1 (the base); a click shows that layer, on the device too. The layer shown is
// at full opacity inside a rounded outline, dashed while it is a new layer past the last one (as the draft page); the
// others are dimmed. In `edit` a `+` after the last toggle shows a new layer; none while one is shown. `gap-1` keeps
// the 20 px toggles 24 px apart: the minimum touch target spacing.
const ITEM =
  'flex h-5 min-w-5 items-center justify-center rounded-control px-1.5 text-value text-ink-1 opacity-45 hover:bg-white/14 hover:opacity-100 focus-visible:opacity-100 focus-visible:outline-2 focus-visible:outline-rim'
const LOOKS: Record<Look, string> = {
  shown: 'opacity-100 inset-ring inset-ring-ink-2',
  draft: 'opacity-100 outline-1 -outline-offset-1 outline-dashed outline-ink-2',
  dimmed: '',
}
const addable = computed(() => !performing.value && !draft.value)

// A click on the layer shown leaves no value: it stays shown.
function picked(value: unknown): void {
  if (typeof value === 'number') pickLayer(value)
}

function tip(layer: number): string {
  return draft.value && layer === shown.value
    ? `Layer ${layer}: new, gone once left without a binding`
    : `Layer ${layer}`
}
</script>

<template>
  <span class="flex items-center gap-1">
    <ToggleGroupRoot
      type="single"
      :model-value="shown"
      aria-label="Layer"
      class="flex items-center gap-1"
      @update:model-value="picked"
    >
      <PanelTooltip v-for="layer in layers" :key="layer" :text="tip(layer)">
        <ToggleGroupItem :value="layer" :aria-label="`Layer ${layer}`" :class="[ITEM, LOOKS[lookOf(layer, snapshot)]]">
          {{ layer }}
        </ToggleGroupItem>
      </PanelTooltip>
    </ToggleGroupRoot>
    <IconButton v-if="addable" label="Add a layer" class="size-5" @click="addLayer">
      <SymbolIcon name="add" :size="14" />
    </IconButton>
  </span>
</template>
