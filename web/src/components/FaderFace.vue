<script setup lang="ts">
import { LINE_TONES, NAME, type Line } from '../cells'
import type { Light } from '../lights'
import { knobOf, pickupOf } from '../pickup'
import type { ControlState } from '../protocol'
import { positions } from '../state/positions'
import FaderTrack from './FaderTrack.vue'

// A fader: label and value line at the top, name at the end of the value line, the track with the pickup indicator
// and the virtual knob below.
defineProps<{ control: ControlState; line: Line; light: Light }>()
</script>

<template>
  <span
    class="absolute top-1.25 left-2.25 truncate text-label font-medium"
    :class="control.pinned ? 'right-6' : 'right-2.25'"
  >
    {{ control.label }}
  </span>
  <span class="absolute top-5.5 right-2.25 left-2.25 flex items-baseline justify-between gap-1.5">
    <span class="truncate text-value" :class="LINE_TONES[line.tone]">{{ line.text }}</span>
    <span :class="NAME">{{ control.control }}</span>
  </span>
  <FaderTrack :light :pickup="pickupOf(control, positions)" :knob="knobOf(control)" />
</template>
