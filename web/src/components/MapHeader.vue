<script setup lang="ts">
import { ChevronLeft, ChevronRight } from '@lucide/vue'
import { snapshot, status, turn } from '../state/map'
import UiButton from './UiButton.vue'
</script>

<template>
  <header class="flex min-h-10.5 items-center gap-3 px-3 py-2">
    <b class="text-sm">surface</b>
    <span class="text-dim">{{ status }}</span>
    <span class="grow" />
    <UiButton aria-label="Previous page" @click="turn(-1)"><ChevronLeft class="size-4" /></UiButton>
    <span v-if="snapshot">Page {{ snapshot.page }} / {{ snapshot.pages }}</span>
    <UiButton aria-label="Next page" @click="turn(1)"><ChevronRight class="size-4" /></UiButton>
  </header>
</template>
