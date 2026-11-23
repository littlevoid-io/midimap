<script setup lang="ts">
import { PopoverContent, PopoverPortal, PopoverRoot, PopoverTrigger } from 'reka-ui'
import { ref } from 'vue'
import { current, presets, recall } from '../state/presets'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The presets in the folder, in a popover (as `ColorMenu`): a pick recalls one; the current one is checked.
const open = ref(false)

function pick(name: string): void {
  open.value = false
  recall(name)
}
</script>

<template>
  <PopoverRoot v-model:open="open">
    <PopoverTrigger as-child>
      <IconButton label="Recall a preset" class="h-7 w-5.5 shrink-0"><SymbolIcon name="expand" /></IconButton>
    </PopoverTrigger>
    <PopoverPortal>
      <PopoverContent
        side="bottom"
        align="start"
        :side-offset="6"
        :collision-padding="4"
        class="z-20 flex max-h-72 min-w-40 flex-col overflow-y-auto rounded-plate bg-glass p-2 inset-ring inset-ring-hair-2 backdrop-blur-glass"
      >
        <button
          v-for="name in presets"
          :key="name"
          class="flex h-7 items-center gap-1.5 rounded-control pr-2.5 pl-1.5 text-label hover:bg-white/14 hover:text-ink-1"
          :class="name === current ? 'text-ink-1' : 'text-ink-2'"
          :aria-current="name === current"
          @click="pick(name)"
        >
          <SymbolIcon name="check" :size="16" :class="{ invisible: name !== current }" />
          <span class="truncate">{{ name }}</span>
        </button>
        <span v-if="!presets.length" class="px-2 py-1 text-value text-ink-3">No presets</span>
      </PopoverContent>
    </PopoverPortal>
  </PopoverRoot>
</template>
