<script setup lang="ts">
import { building, snapshot, status } from '../state/panel'
import { names } from '../state/names'
import { tone, type Tone } from '../status'
import LayerToggle from './LayerToggle.vue'
import ModeToggle from './ModeToggle.vue'
import PageOverview from './PageOverview.vue'
import PanelTooltip from './PanelTooltip.vue'
import SymbolIcon from './SymbolIcon.vue'

const READY = 'ready'
// The host lets other machines in without a key (`exposed`): allowed, but always shown.
const EXPOSED = 'Open to the network without a key'
const EXPOSED_HELP = 'Anyone who reaches the port can open and drive this panel. Turn Key Required on to close it.'
const DOT: Record<Tone, string> = { ready: 'bg-online', busy: 'bg-busy', off: 'bg-ink-4', error: 'bg-alert' }
</script>

<template>
  <!-- The middle stays empty: the tab of a control in the first row grows into it. -->
  <!-- `pt-1` equals the top padding of the grid: a page thumb (30 px) has the same space above and below. -->
  <header class="flex h-9 shrink-0 items-center justify-between px-3 pt-1">
    <span class="flex min-w-0 items-center gap-1.75 text-value text-ink-3">
      <i class="size-1.75 shrink-0 rounded-full" :class="DOT[tone(status)]" />
      <b class="truncate font-medium text-ink-1">{{ snapshot?.device }}</b>
      <!-- The status shows with the names (`?`), and whenever the device is not ready; the preset note after it. -->
      <span v-if="names || status !== READY" class="truncate">{{ status }}</span>
      <span v-if="snapshot?.note" class="truncate">{{ snapshot.note }}</span>
      <PanelTooltip v-if="snapshot?.exposed" :text="EXPOSED_HELP">
        <span class="truncate text-warning">{{ EXPOSED }}</span>
      </PanelTooltip>
      <span v-if="building" class="flex items-center gap-1 text-ink-2">
        <SymbolIcon name="busy" :size="14" class="animate-spin" />Rebuilding
      </span>
    </span>
    <span class="flex shrink-0 items-center gap-1">
      <LayerToggle />
      <PageOverview />
      <ModeToggle />
    </span>
  </header>
</template>
