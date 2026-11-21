<script setup lang="ts">
import { ChevronLeft, ChevronRight } from '@lucide/vue'
import { snapshot, status, turn } from '../state/map'
import IconButton from './IconButton.vue'
</script>

<template>
  <header class="flex min-h-10.5 items-center gap-3 px-3 py-2">
    <b class="text-sm">surface</b>
    <span class="text-dim">{{ status }}</span>
    <span class="grow" />
    <IconButton label="Previous page" class="border border-line bg-panel px-2.5 py-1" @click="turn(-1)">
      <ChevronLeft class="size-4" />
    </IconButton>
    <span v-if="snapshot">Page {{ snapshot.page }} / {{ snapshot.pages }}</span>
    <IconButton label="Next page" class="border border-line bg-panel px-2.5 py-1" @click="turn(1)">
      <ChevronRight class="size-4" />
    </IconButton>
  </header>
</template>
