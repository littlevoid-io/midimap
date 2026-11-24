<script setup lang="ts">
import { ToggleGroupItem, ToggleGroupRoot } from 'reka-ui'
import { computed } from 'vue'
import { addLayer, draft, held, layers, pickLayer, shown } from '../state/layers'
import { performing } from '../state/mode'
import IconButton from './IconButton.vue'
import PanelTooltip from './PanelTooltip.vue'
import SymbolIcon from './SymbolIcon.vue'

// One toggle per layer, numbered from 1 (the base); a click shows that layer, on the device too. The layer held at
// the device has a dot; it is shown while held. A new layer past the last one is dashed, as the draft page. In `edit`
// a `+` after the last toggle shows a new layer; none while one is shown.
const ITEM =
  'flex h-5 min-w-5 items-center justify-center gap-1 rounded-control px-1.5 text-value text-ink-2 hover:bg-white/14 hover:text-ink-1 focus-visible:outline-2 focus-visible:outline-rim data-[state=on]:bg-white/20 data-[state=on]:text-ink-1'
const DRAFT = 'outline-1 -outline-offset-1 outline-dashed outline-white/40'
const addable = computed(() => !performing.value && !draft.value)

// A click on the pressed toggle leaves no value: the layer shown stays.
function picked(value: unknown): void {
  if (typeof value === 'number') pickLayer(value)
}

function tip(layer: number): string {
  if (layer === held.value) return `Layer ${layer}: held at the device`
  return draft.value && layer === shown.value
    ? `Layer ${layer}: new, gone once left without a binding`
    : `Layer ${layer}`
}
</script>

<template>
  <span class="flex items-center gap-0.5">
    <ToggleGroupRoot
      type="single"
      :model-value="shown"
      aria-label="Layer"
      class="flex items-center gap-0.5"
      @update:model-value="picked"
    >
      <PanelTooltip v-for="layer in layers" :key="layer" :text="tip(layer)">
        <ToggleGroupItem
          :value="layer"
          :aria-label="`Layer ${layer}`"
          :class="[ITEM, draft && layer === shown && DRAFT]"
        >
          <i v-if="layer === held" class="size-1.5 rounded-full bg-accent" />{{ layer }}
        </ToggleGroupItem>
      </PanelTooltip>
    </ToggleGroupRoot>
    <IconButton v-if="addable" label="Add a layer" class="size-5" @click="addLayer">
      <SymbolIcon name="add" :size="14" />
    </IconButton>
  </span>
</template>
