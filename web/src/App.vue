<script setup lang="ts">
import { TooltipProvider } from 'reka-ui'
import PanelFooter from './components/PanelFooter.vue'
import PanelGrid from './components/PanelGrid.vue'
import PanelHeader from './components/PanelHeader.vue'
import ProtocolMismatch from './components/ProtocolMismatch.vue'
import { dragged, watchDrags } from './state/drag'
import { watchKeys } from './state/keys'
import { begin, watchLasso } from './state/lasso'
import { names } from './state/names'
import { held, watchReorder } from './state/reorder'
import { mismatched } from './state/version'

// How long the pointer rests on an element before its tooltip opens, ms; within SKIP_MS of closing one, the next
// opens at once.
const DELAY_MS = 400
const SKIP_MS = 300

// Listeners of the window and of the keys, removed on unmount.
watchDrags()
watchLasso()
watchReorder()
watchKeys()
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
    <ProtocolMismatch v-if="mismatched" />
    <!-- A press anywhere but on an interactive element starts the selection rectangle. -->
    <div
      v-else
      class="flex h-full touch-none flex-col"
      :class="{ dragging: dragged, reordering: held, names }"
      @pointerdown="begin"
    >
      <PanelHeader />
      <PanelGrid class="min-h-0 grow" />
      <PanelFooter />
    </div>
  </TooltipProvider>
</template>
