<script setup lang="ts">
import PanelTooltip from './PanelTooltip.vue'

// A button that shows an icon. `label` names it for assistive technology and is its tooltip; `shortcut` the key that
// does the same. Attributes go to the button.
defineOptions({ inheritAttrs: false })
defineProps<{ label: string; shortcut?: string }>()
</script>

<template>
  <PanelTooltip :text="label" :shortcut>
    <button
      v-bind="$attrs"
      :aria-label="label"
      :aria-keyshortcuts="shortcut"
      class="grid place-items-center rounded-control text-ink-2 hover:bg-white/14 hover:text-ink-1 active:bg-white/20 disabled:opacity-35 disabled:hover:bg-transparent"
    >
      <slot />
    </button>
  </PanelTooltip>
</template>
