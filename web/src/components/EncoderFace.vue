<script setup lang="ts">
import { LINE_TONES, NAME, type Line } from '../cells'
import type { Light } from '../lights'
import type { ControlState } from '../protocol'
import EncoderArc from './EncoderArc.vue'

// An encoder: label, value line, name, ring.
defineProps<{ control: ControlState; line: Line; light: Light }>()
</script>

<template>
  <span
    class="absolute top-1.75 left-2.25 truncate text-label font-medium"
    :class="control.pinned ? 'right-6' : 'right-2.25'"
  >
    {{ control.label }}
  </span>
  <span class="absolute right-9 bottom-1.75 left-2.25 flex items-baseline justify-between gap-1">
    <span class="truncate text-value" :class="LINE_TONES[line.tone]">{{ line.text }}</span>
    <span :class="NAME">{{ control.control }}</span>
  </span>
  <EncoderArc class="absolute right-1.5 bottom-1.25" :light />
</template>
