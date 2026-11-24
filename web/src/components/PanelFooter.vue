<script setup lang="ts">
import { computed } from 'vue'
import { selected, selection } from '../state/panel'
import { performing } from '../state/mode'
import { names, toggleNames } from '../state/names'
import { note, warning } from '../state/preview'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

const HELP =
  'Drop a parameter or an operator on a control. Ctrl or Shift selects more, Delete clears, Ctrl+C, Ctrl+X and Ctrl+V copy, cut and paste.'
const PERFORM_HELP = 'Drag a fader or an encoder up or down, with Shift in fine steps. Press a button.'
// `perform` shows no selection.
// The selection: one control with its binding, a count, or a whole group by its name and its controls.
const name = computed(() => {
  const { kind, picked, control } = selection.value
  if (performing.value) return ''
  if (kind === 'controls') return `${picked.length} controls`
  return control?.control ?? ''
})
const bound = computed(() => (selected.value?.target && !performing.value ? selected.value : null))
const whole = computed(() => (selection.value.kind === 'group' && !performing.value ? selection.value.members : null))
const help = computed(() => (performing.value ? PERFORM_HELP : HELP))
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
    <span v-if="warning" class="ml-auto truncate text-warning">{{ warning }}</span>
    <span v-else class="ml-auto truncate" :class="note ? 'text-ink-2' : 'text-ink-3'">{{
      note || (names ? help : '')
    }}</span>
    <!-- Quieter than the header icons until on or hovered. -->
    <IconButton
      label="Control names"
      shortcut="?"
      class="size-6.5 shrink-0 text-ink-3 aria-pressed:bg-white/12 aria-pressed:text-ink-1"
      :aria-pressed="names"
      @click="toggleNames"
    >
      <SymbolIcon name="help" />
    </IconButton>
  </footer>
</template>
