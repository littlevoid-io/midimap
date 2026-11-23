<script setup lang="ts">
import type { ControlState } from '../../protocol'
import { Area } from './area'
import { Gesture } from './gesture'

// The gesture of an encoder in `perform`, over its cell: a drag from the press point turns the encoder from where it
// is, up or right is more; TRAVEL px is the full range. The wheel steps it by STEP per notch (a value with steps: one
// step). Shift scales drag and wheel by FINE (not on touch). Two presses within DOUBLE ms reset it to its preset
// value. HOLD: ms a wheel notch counts from the notch before. In `edit` only the arc grown by PAD px drives.
const TRAVEL = 200
const FINE = 0.1
const STEP = 0.01
const DOUBLE = 400
const HOLD = 250
const PAD = 4
const props = defineProps<{ control: ControlState }>()
const area = new Area('[data-arc]', PAD)
const gesture = new Gesture(
  () => props.control,
  { horizontal: true, fine: FINE, step: STEP, double: DOUBLE, hold: HOLD },
  area,
)
</script>

<template>
  <span
    class="drive absolute inset-0 touch-none"
    :class="{ 'cursor-move': area.shown.value, held: area.held.value, aimed: area.aimed.value }"
    @pointerdown="gesture.pressed($event, TRAVEL)"
    @pointermove="gesture.moved($event)"
    @pointerup="gesture.released($event)"
    @pointercancel="gesture.released($event)"
    @lostpointercapture="gesture.released($event)"
    @pointerleave="area.left()"
    @click="area.clicked($event)"
    @wheel="gesture.rolled($event)"
  />
</template>
