<script setup lang="ts">
import { PopoverAnchor, PopoverContent, PopoverPortal, PopoverRoot, PopoverTrigger } from 'reka-ui'
import { ref } from 'vue'
import { frame } from '../state/frame'
import { presets } from '../state/presets'
import IconButton from './IconButton.vue'
import PresetName from './PresetName.vue'
import PresetRow from './PresetRow.vue'
import SymbolIcon from './SymbolIcon.vue'

// The top line of the preset cell: the name and the button of the list, as wide as the line leaves beside the buttons
// of the slot; a cell too narrow for both puts the slot on a second line, cut at its end. The list is a popover (as
// `ColorMenu`) below
// `anchor`, the cell: the live state, a divider, then the presets in the folder. It closes on a recall and on New; a
// duplicate or a delete keeps it open.
defineProps<{ anchor: HTMLElement | null }>()
const open = ref(false)

// Closing focuses the trigger, unless the name field of a new preset has the focus already.
function closeFocus(event: Event): void {
  if (frame().tree.activeElement instanceof HTMLInputElement) event.preventDefault()
}
</script>

<template>
  <PopoverRoot v-model:open="open">
    <PopoverAnchor :reference="anchor ?? undefined" as-child>
      <span class="absolute top-px right-0.75 left-0.5 flex flex-wrap items-center gap-1">
        <span class="flex min-w-5 flex-1 items-center">
          <PresetName />
          <PopoverTrigger as-child>
            <IconButton label="Recall a preset" class="ml-auto h-6 w-5 shrink-0"><SymbolIcon name="expand" /></IconButton>
          </PopoverTrigger>
        </span>
        <slot />
      </span>
    </PopoverAnchor>
    <PopoverPortal :to="frame().portal">
      <PopoverContent
        side="bottom"
        align="start"
        :side-offset="6"
        :collision-padding="4"
        class="z-20 flex max-h-72 w-max max-w-64 min-w-48 flex-col overflow-y-auto rounded-plate bg-glass p-2 inset-ring inset-ring-hair-2 backdrop-blur-glass"
        @close-auto-focus="closeFocus"
      >
        <PresetRow name="" @close="open = false" />
        <i v-if="presets.length" class="mx-1.5 my-1 h-px shrink-0 bg-hair-2" />
        <PresetRow v-for="name in presets" :key="name" :name @close="open = false" />
      </PopoverContent>
    </PopoverPortal>
  </PopoverRoot>
</template>
