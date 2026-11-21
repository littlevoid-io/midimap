<script setup lang="ts">
import { computed } from 'vue'
import { insert } from '../state/drag'
import { controls, grouped, snapshot } from '../state/map'
import { changes } from '../state/preview'
import ControlCell from './ControlCell.vue'
import GroupTab from './GroupTab.vue'

// The grid of the device: the profile gives every control its row and column.
const tracks = computed(() => ({
  gridTemplateColumns: `repeat(${Math.max(1, ...controls.value.map((control) => control.column))}, 1fr)`,
  gridTemplateRows: `repeat(${Math.max(1, ...controls.value.map((control) => control.row))}, 1fr)`,
}))
</script>

<template>
  <main class="px-3 pt-4 pb-1">
    <div class="relative grid h-full touch-none gap-1.5" :style="tracks">
      <ControlCell
        v-for="control in controls"
        :key="control.control"
        :control
        :selected="control.control === snapshot?.selected"
        :grouped="grouped.includes(control)"
        :insert="control.control === insert"
        :change="changes.get(control.control)"
      />
      <GroupTab v-if="grouped[0]" :lead="grouped[0]" />
    </div>
  </main>
</template>
