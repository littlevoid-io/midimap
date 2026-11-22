<script setup lang="ts">
import { computed } from 'vue'
import { selected, selection } from '../state/map'
import { names } from '../state/names'
import { note } from '../state/preview'

const HELP = 'Drop a parameter or an operator on a control. Ctrl or Shift selects more, Delete clears.'
// The selection: one control with its binding, a count, or a whole group by its name and its controls.
const name = computed(() => {
  const { kind, picked } = selection.value
  if (kind === 'controls') return `${picked.length} controls`
  return kind === 'control' ? picked[0].control : ''
})
const bound = computed(() => (selected.value?.target ? selected.value : null))
const whole = computed(() => (selection.value.kind === 'group' ? selection.value.members : null))
</script>

<template>
  <footer class="flex h-7 shrink-0 items-center gap-2.5 px-3 text-value whitespace-nowrap text-ink-2">
    <span v-if="name" class="text-name text-ink-3">{{ name }}</span>
    <template v-if="whole">
      <b class="truncate font-medium text-ink-1">{{ whole[0].group }}</b>
      <span class="shrink-0 text-ink-3">{{ whole.length }} controls{{ whole[0].auto ? ' (auto)' : '' }}</span>
    </template>
    <template v-else-if="bound">
      <b class="font-medium text-ink-1">{{ bound.label }}</b>
      <code class="max-w-80 shrink-0 truncate rounded-seam bg-card px-1.5 py-0.5 font-mono">{{ bound.text }}</code>
      <span class="truncate text-ink-3">
        <span class="font-mono">{{ bound.target }}</span>{{ bound.auto ? ' (auto)' : '' }}
      </span>
    </template>
    <span class="ml-auto truncate" :class="note ? 'text-ink-2' : 'text-ink-3'">{{ note || (names ? HELP : '') }}</span>
  </footer>
</template>
