<script setup lang="ts">
import type { SymbolName } from '../glyphs'
import type { Switch } from '../protocol'
import { mode, switchMode } from '../state/mode'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The mode of the surface, one icon per mode; the host holds it, so a click switches every page.
const MODES: { mode: Switch['mode']; label: string; symbol: SymbolName }[] = [
  { mode: 'edit', label: 'Edit mode', symbol: 'edit' },
  { mode: 'perform', label: 'Perform mode', symbol: 'perform' },
]
</script>

<template>
  <span class="flex items-center gap-0.5" role="group" aria-label="Mode">
    <IconButton
      v-for="option in MODES"
      :key="option.mode"
      :label="option.label"
      class="size-6.5"
      :class="{ 'bg-white/12 text-ink-1': mode === option.mode }"
      :aria-pressed="mode === option.mode"
      @click="switchMode(option.mode)"
    >
      <SymbolIcon :name="option.symbol" />
    </IconButton>
  </span>
</template>
