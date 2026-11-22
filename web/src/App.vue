<script setup lang="ts">
import { TooltipProvider } from 'reka-ui'
import MapFooter from './components/MapFooter.vue'
import MapGrid from './components/MapGrid.vue'
import MapHeader from './components/MapHeader.vue'
import { dragged } from './state/drag'
</script>

<template>
  <!-- A tooltip closes when the pointer leaves its button: the pointer of a host can jump (it left the panel). -->
  <TooltipProvider :delay-duration="400" disable-hoverable-content>
    <div class="flex h-full flex-col" :class="{ dragging: dragged }">
      <MapHeader />
      <MapGrid class="min-h-0 grow" />
      <MapFooter />
    </div>
  </TooltipProvider>
</template>
