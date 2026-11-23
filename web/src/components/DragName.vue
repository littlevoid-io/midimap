<script setup lang="ts">
import type { Target } from '../protocol'
import { press } from '../state/drag'
import PanelTooltip from './PanelTooltip.vue'

// A name in the tab bar that drags `target` (`press`, the drag of the cells); not while it is `fixed` (pinned).
// `tip`: its tooltip.
defineProps<{ target: Target; text: string; tip: string; fixed?: boolean }>()
defineEmits<{ click: [] }>()
</script>

<template>
  <PanelTooltip :text="tip">
    <span
      role="button"
      class="flex h-6 items-center rounded-control px-1.75 text-label font-medium hover:bg-white/12 active:bg-white/20"
      :class="fixed ? 'cursor-default' : 'cursor-grab'"
      @pointerdown="fixed || press(target, $event)"
      @click="$emit('click')"
    >
      {{ text }}
    </span>
  </PanelTooltip>
</template>
