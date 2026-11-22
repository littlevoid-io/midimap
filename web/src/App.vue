<script setup lang="ts">
import MapFooter from './components/MapFooter.vue'
import MapGrid from './components/MapGrid.vue'
import MapHeader from './components/MapHeader.vue'
import { dragged } from './state/drag'
import { names } from './state/names'
</script>

<template>
  <div class="flex h-full flex-col" :class="{ dragging: dragged, names }">
    <MapHeader />
    <MapGrid class="min-h-0 grow" />
    <MapFooter />
  </div>
</template>
