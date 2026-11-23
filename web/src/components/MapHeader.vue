<script setup lang="ts">
import { building, snapshot, status } from '../state/map'
import { performing } from '../state/mode'
import { names, toggleNames } from '../state/names'
import { addPage, removePage } from '../state/pages'
import { positions, togglePositions } from '../state/positions'
import IconButton from './IconButton.vue'
import ModeToggle from './ModeToggle.vue'
import PageOverview from './PageOverview.vue'
import SymbolIcon from './SymbolIcon.vue'

const READY = 'ready'
</script>

<template>
  <!-- The middle stays empty: the tab of a control in the first row grows into it. -->
  <header class="flex h-9 shrink-0 items-center justify-between px-3">
    <span class="flex min-w-0 items-center gap-1.75 text-value text-ink-3">
      <i class="size-1.75 shrink-0 rounded-full" :class="snapshot && status === READY ? 'bg-online' : 'bg-ink-4'" />
      <b class="truncate font-medium text-ink-1">{{ snapshot?.device }}</b>
      <!-- The status shows with the names (`?`), and whenever the device is not ready; the preset note after it. -->
      <span v-if="names || status !== READY" class="truncate">{{ status }}</span>
      <span v-if="snapshot?.note" class="truncate">{{ snapshot.note }}</span>
      <span v-if="building" class="flex items-center gap-1 text-ink-2">
        <SymbolIcon name="busy" :size="14" class="animate-spin" />Rebuilding
      </span>
    </span>
    <span class="flex shrink-0 items-center gap-0.5">
      <PageOverview class="mr-1.5" />
      <template v-if="!performing">
        <IconButton label="Add page" class="size-6.5" @click="addPage"><SymbolIcon name="add" /></IconButton>
        <IconButton label="Remove page" class="size-6.5" @click="removePage"><SymbolIcon name="remove" /></IconButton>
      </template>
      <span class="mx-1.5 h-4 w-px bg-hair-2" />
      <ModeToggle />
      <span class="mx-1.5 h-4 w-px bg-hair-2" />
      <IconButton
        label="Control positions"
        class="size-6.5"
        :class="{ 'bg-white/12 text-ink-1': positions }"
        :aria-pressed="positions"
        @click="togglePositions"
      >
        <SymbolIcon name="position" />
      </IconButton>
      <IconButton
        label="Control names"
        shortcut="?"
        class="size-6.5"
        :class="{ 'bg-white/12 text-ink-1': names }"
        :aria-pressed="names"
        @click="toggleNames"
      >
        <SymbolIcon name="help" />
      </IconButton>
    </span>
  </header>
</template>
