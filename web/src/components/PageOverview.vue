<script setup lang="ts">
import { computed } from 'vue'
import { overview } from '../overview'
import { controls, snapshot } from '../state/map'
import { bindings, show } from '../state/pages'
import IconButton from './IconButton.vue'

// Every page as a small map of the device: a dot per control, in the color of its binding on that page. A click
// shows the page.
const pages = computed(() => overview(bindings.value, snapshot.value?.pages ?? 0))
const columns = computed(() => Math.max(1, ...controls.value.map((control) => control.column)))
const tracks = computed(() => ({ gridTemplateColumns: `repeat(${columns.value}, 2px)` }))
</script>

<template>
  <nav class="flex items-center gap-1">
    <IconButton
      v-for="(colors, index) in pages"
      :key="index"
      :label="`Page ${index + 1}`"
      class="border p-0.5"
      :class="index + 1 === snapshot?.page ? 'border-ink' : 'border-line'"
      @click="show(index + 1)"
    >
      <span class="grid gap-px" :style="tracks">
        <span
          v-for="control in controls"
          :key="control.control"
          class="size-0.5"
          :style="{
            gridArea: `${control.row} / ${control.column}`,
            background: colors.has(control.control) ? `#${colors.get(control.control)}` : 'var(--color-line)',
          }"
        />
      </span>
    </IconButton>
  </nav>
</template>
