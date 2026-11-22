<script setup lang="ts">
import { computed } from 'vue'
import { picked, selected } from '../state/map'
import { note } from '../state/preview'

const HINT = 'Drop a parameter or an operator on a control'
const target = computed(() => {
  if (picked.value.length > 1) return ''
  return selected.value ? selected.value.target || `not mapped. ${HINT}` : HINT
})
// Label and value of the binding of the selected control.
const value = computed(() => {
  const control = selected.value
  if (!control?.target) return ''
  return [control.label, control.text, control.auto ? '(auto)' : ''].filter(Boolean).join(' ')
})
</script>

<template>
  <footer class="flex min-h-10.5 items-center gap-3 px-3 py-2">
    <b>{{ picked.length > 1 ? `${picked.length} controls` : selected?.control }}</b>
    <span class="text-dim">{{ target }}</span>
    <span>{{ value }}</span>
    <span v-if="note" class="ml-auto text-accent">{{ note }}</span>
  </footer>
</template>
