<script setup lang="ts">
import { LINE_TONES, NAME, type Line } from '../cells'
import type { Light } from '../lights'
import { knobOf, pickupOf } from '../pickup'
import type { ControlState } from '../protocol'
import { positions } from '../state/positions'
import EncoderArc from './EncoderArc.vue'

// An encoder: label, value line, name, ring with the pickup indicator and the virtual knob.
defineProps<{ control: ControlState; line: Line; light: Light }>()
</script>

<template>
  <span
    class="absolute top-1.25 left-2.25 truncate text-label font-medium"
    :class="control.pinned ? 'right-6' : 'right-2.25'"
  >
    {{ control.label }}
  </span>
  <span class="absolute right-9 bottom-1.75 left-2.25 flex items-baseline justify-between gap-1">
    <span class="truncate text-value" :class="LINE_TONES[line.tone]">{{ line.text }}</span>
    <span :class="NAME">{{ control.control }}</span>
  </span>
  <EncoderArc
    class="absolute right-1.5 bottom-1.25"
    :light
    :pickup="pickupOf(control, positions)"
    :knob="knobOf(control)"
    data-arc
  />
</template>
