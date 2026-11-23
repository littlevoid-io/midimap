<script setup lang="ts">
import { TooltipProvider } from 'reka-ui'
import MapFooter from './components/MapFooter.vue'
import MapGrid from './components/MapGrid.vue'
import MapHeader from './components/MapHeader.vue'
import { dragged } from './state/drag'
import { begin } from './state/lasso'
import { names } from './state/names'

// How long the pointer rests on an element before its tooltip opens, ms; within SKIP_MS of closing one, the next
// opens at once.
const DELAY_MS = 400
const SKIP_MS = 300
</script>

<template>
  <!-- A tooltip closes when the pointer leaves its trigger: the pointer of the panel can jump. Focus opens one only
       from the keyboard: a closing popover focuses its trigger. -->
  <TooltipProvider
    :delay-duration="DELAY_MS"
    :skip-delay-duration="SKIP_MS"
    disable-hoverable-content
    ignore-non-keyboard-focus
  >
    <!-- A press anywhere but on an interactive element starts the selection rectangle. -->
    <div class="flex h-full touch-none flex-col" :class="{ dragging: dragged, names }" @pointerdown="begin">
      <MapHeader />
      <MapGrid class="min-h-0 grow" />
      <MapFooter />
    </div>
  </TooltipProvider>
</template>
