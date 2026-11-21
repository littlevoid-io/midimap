<script setup lang="ts">
import { TooltipContent, TooltipPortal, TooltipRoot, TooltipTrigger } from 'reka-ui'

// A button that shows an icon: `label` names it for assistive technology and is its tooltip on hover. Attributes
// go to the button.
defineOptions({ inheritAttrs: false })
defineProps<{ label: string }>()
</script>

<template>
  <TooltipRoot>
    <TooltipTrigger as-child>
      <button v-bind="$attrs" :aria-label="label" class="rounded-sm hover:bg-ink/15 disabled:opacity-35">
        <slot />
      </button>
    </TooltipTrigger>
    <TooltipPortal>
      <TooltipContent
        side="top"
        :side-offset="6"
        :collision-padding="4"
        class="z-30 rounded-sm border border-line bg-ground px-1.5 py-0.5 text-[11px]"
      >
        {{ label }}
      </TooltipContent>
    </TooltipPortal>
  </TooltipRoot>
</template>
