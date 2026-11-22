<script setup lang="ts">
import { ChevronLeft, ChevronRight, Minus, Plus } from '@lucide/vue'
import { snapshot, status, turn } from '../state/map'
import { addPage, removePage } from '../state/pages'
import IconButton from './IconButton.vue'
import PageOverview from './PageOverview.vue'
</script>

<template>
  <header class="flex min-h-10.5 items-center gap-3 px-3 py-2">
    <b class="text-sm">surface</b>
    <span class="text-dim">{{ status }}</span>
    <span class="grow" />
    <PageOverview />
    <IconButton label="Previous page" class="border border-line bg-panel px-2.5 py-1" @click="turn(-1)">
      <ChevronLeft class="size-4" />
    </IconButton>
    <span v-if="snapshot">Page {{ snapshot.page }} / {{ snapshot.pages }}</span>
    <IconButton label="Next page" class="border border-line bg-panel px-2.5 py-1" @click="turn(1)">
      <ChevronRight class="size-4" />
    </IconButton>
    <IconButton label="Add a page after this one" class="border border-line bg-panel px-2.5 py-1" @click="addPage">
      <Plus class="size-4" />
    </IconButton>
    <IconButton label="Remove this page" class="border border-line bg-panel px-2.5 py-1" @click="removePage">
      <Minus class="size-4" />
    </IconButton>
  </header>
</template>
