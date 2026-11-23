<script setup lang="ts">
import { ToggleGroupItem, ToggleGroupRoot, type AcceptableValue } from 'reka-ui'
import type { SymbolName } from '../glyphs'
import type { Switch } from '../protocol'
import { mode, switchMode } from '../state/mode'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The mode of the surface: one toggle group, an item per mode; the host holds it, so a pick switches every page.
// Radii nest: the group (tab, 9) is an item (control, 6) and its padding (3).
const MODES: { mode: Switch['mode']; label: string; symbol: SymbolName }[] = [
  { mode: 'edit', label: 'Edit mode', symbol: 'edit' },
  { mode: 'perform', label: 'Perform mode', symbol: 'perform' },
]

// A click on the current mode empties the group's value: a mode is always set, so that changes nothing.
function pick(value: AcceptableValue | AcceptableValue[] | undefined): void {
  const option = MODES.find((entry) => entry.mode === value)
  if (option && option.mode !== mode.value) switchMode(option.mode)
}
</script>

<template>
  <ToggleGroupRoot
    type="single"
    :model-value="mode"
    aria-label="Mode"
    class="flex items-center gap-px rounded-tab bg-well p-0.75 inset-ring inset-ring-hair-2"
    @update:model-value="pick"
  >
    <ToggleGroupItem v-for="option in MODES" :key="option.mode" :value="option.mode" as-child>
      <IconButton :label="option.label" class="size-6.5 aria-pressed:bg-white/12 aria-pressed:text-ink-1">
        <SymbolIcon :name="option.symbol" />
      </IconButton>
    </ToggleGroupItem>
  </ToggleGroupRoot>
</template>
