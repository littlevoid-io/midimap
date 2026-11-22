<script setup lang="ts">
import { CircleQuestionMark, Minus, Plus } from '@lucide/vue'
import { snapshot, status } from '../state/map'
import { names, toggleNames } from '../state/names'
import { addPage, removePage } from '../state/pages'
import IconButton from './IconButton.vue'
import PageOverview from './PageOverview.vue'

const READY = 'ready'
</script>

<template>
  <!-- The middle stays empty: the tab of a control in the first row grows into it. -->
  <header class="flex h-9 shrink-0 items-center justify-between px-3">
    <span class="flex min-w-0 items-center gap-1.75 text-value text-ink-3">
      <i class="size-1.75 shrink-0 rounded-full" :class="snapshot && status === READY ? 'bg-online' : 'bg-ink-4'" />
      <b class="font-medium text-ink-1">surface</b>
      <span class="truncate">{{ status }}</span>
    </span>
    <span class="flex shrink-0 items-center gap-0.5">
      <PageOverview class="mr-1.5" />
      <IconButton label="Add a page after this one" class="size-6.5" @click="addPage"
        ><Plus class="size-4"
      /></IconButton>
      <IconButton label="Remove this page" class="size-6.5" @click="removePage"><Minus class="size-4" /></IconButton>
      <span class="mx-1.5 h-4 w-px bg-hair-2" />
      <IconButton
        label="Control names (?)"
        class="size-6.5"
        :class="{ 'bg-white/12 text-ink-1': names }"
        :aria-pressed="names"
        @click="toggleNames"
      >
        <CircleQuestionMark class="size-4" />
      </IconButton>
    </span>
  </header>
</template>
