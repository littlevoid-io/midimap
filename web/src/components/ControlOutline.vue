<script setup lang="ts">
import { computed, useId } from 'vue'
import { platePath } from '../plate'
import { controlPlace } from '../state/geometry'

// The outline of the tab of one selected control of a group (`controlTab`): the ring of the selected cell, drawn on
// past the cell up into a row with the group tab and the buttons of the control (`ControlTab`). The row has the
// neutral glass of the default color. It lies under the group tab, which covers part of it. The ring is the inner
// half of a stroke clipped by its own shape: 2 px inside, as the ring of a selected cell (`ControlCell.css`).
const id = useId()
const path = computed(() => controlPlace.value && platePath(controlPlace.value))
const glass = computed(() => {
  const found = controlPlace.value
  if (!found) return null
  const { buttons, foot } = found
  return { top: `${buttons.y}px`, height: `${foot - buttons.y}px`, clipPath: `path('${platePath(found, -buttons.y)}')` }
})
</script>

<template>
  <template v-if="path && glass">
    <div class="absolute inset-x-0 bg-glass backdrop-blur-glass" :style="glass" />
    <svg class="absolute inset-0 size-full overflow-visible">
      <clipPath :id>
        <path :d="path" />
      </clipPath>
      <path :d="path" :clip-path="`url(#${id})`" class="fill-none stroke-ink-1 stroke-4" />
    </svg>
  </template>
</template>
