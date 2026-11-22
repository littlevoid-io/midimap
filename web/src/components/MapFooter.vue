<script setup lang="ts">
import { computed } from 'vue'
import { picked, selected } from '../state/map'
import { names } from '../state/names'
import { note } from '../state/preview'

const HELP = 'Drop a parameter or an operator on a control. Ctrl or Shift selects more, Delete clears.'
// The selection: one control with its binding, or a count.
const name = computed(() =>
  picked.value.length > 1 ? `${picked.value.length} controls` : (selected.value?.control ?? ''),
)
const bound = computed(() => (picked.value.length === 1 && selected.value?.target ? selected.value : null))
</script>

<template>
  <footer class="flex h-7 shrink-0 items-center gap-2.5 px-3 text-value whitespace-nowrap text-ink-2">
    <span class="text-name text-ink-3">{{ name }}</span>
    <template v-if="bound">
      <b class="font-medium text-ink-1">{{ bound.label }}</b>
      <code class="max-w-80 shrink-0 truncate rounded-seam bg-card px-1.5 py-0.5 font-mono">{{ bound.text }}</code>
      <span class="truncate text-ink-3">
        <span class="font-mono">{{ bound.target }}</span>{{ bound.auto ? ' (auto)' : '' }}
      </span>
    </template>
    <span class="ml-auto truncate" :class="note ? 'text-ink-2' : 'text-ink-3'">{{ note || (names ? HELP : '') }}</span>
  </footer>
</template>
