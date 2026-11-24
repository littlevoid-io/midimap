<script setup lang="ts">
import { ToggleGroupItem, ToggleGroupRoot } from 'reka-ui'
import { held, layers, pickLayer, shown } from '../state/layers'
import PanelTooltip from './PanelTooltip.vue'

// One toggle per named layer; none pressed is the base layer. A click shows the layer, on the device too; a click on
// the pressed one shows the base layer. The layer held at the device has a dot; it is shown while held.
const ITEM =
  'flex h-5 items-center gap-1 rounded-control px-1.5 text-value text-ink-2 hover:bg-white/14 hover:text-ink-1 focus-visible:outline-2 focus-visible:outline-rim data-[state=on]:bg-white/20 data-[state=on]:text-ink-1'

function picked(value: unknown): void {
  pickLayer(typeof value === 'string' ? value : '')
}
</script>

<template>
  <ToggleGroupRoot
    v-if="layers.length"
    type="single"
    :model-value="shown"
    aria-label="Layer"
    class="flex items-center gap-0.5"
    @update:model-value="picked"
  >
    <PanelTooltip v-for="name in layers" :key="name" :text="name === shown ? 'Show the base layer' : `Show ${name}`">
      <ToggleGroupItem :value="name" :class="ITEM">
        <i v-if="name === held" class="size-1.5 rounded-full bg-accent" />{{ name }}
      </ToggleGroupItem>
    </PanelTooltip>
  </ToggleGroupRoot>
</template>
