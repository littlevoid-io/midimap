<script setup lang="ts">
import { TooltipContent, TooltipPortal, TooltipRoot, TooltipTrigger } from 'reka-ui'
import { computed, ref } from 'vue'
import { dragged, dropping } from '../state/drag'
import { frame } from '../state/frame'
import { box } from '../state/lasso'
import { held } from '../state/reorder'

// The tooltip of every element of the page: the slot is its trigger. `shortcut`: the key that does the same, shown
// after the text. It never opens while something is dragged, a rectangle is drawn or the host drops: a request to
// open then is dropped, so it stays closed until the pointer enters again. The content takes no pointer: it never
// hides a cell from a drag, the lasso or `zoneAt`. `disabled`: it does not open (e.g. a name that is not cut).
defineProps<{ text: string; shortcut?: string; disabled?: boolean }>()
const busy = computed(() => Boolean(dragged.value || box.value || dropping.value || held.value))
const open = ref(false)

function change(value: boolean): void {
  open.value = value && !busy.value
}
</script>

<template>
  <TooltipRoot :open="open && !busy" :disabled @update:open="change">
    <TooltipTrigger as-child>
      <slot />
    </TooltipTrigger>
    <TooltipPortal :to="frame().portal">
      <TooltipContent
        side="top"
        :side-offset="6"
        :collision-padding="4"
        class="pointer-events-none z-30 flex items-center gap-1.5 rounded-control bg-raised px-2 py-1 text-legend whitespace-nowrap text-ink-1 shadow-md inset-ring inset-ring-hair-2 data-[state=delayed-open]:animate-tip"
      >
        {{ text }}
        <kbd v-if="shortcut" class="font-mono text-ink-3">{{ shortcut }}</kbd>
      </TooltipContent>
    </TooltipPortal>
  </TooltipRoot>
</template>
