<script setup lang="ts">
import type { ControlState } from '../../protocol'
import { Area } from './area'
import { Gesture } from './gesture'

// The gesture of a fader in `perform`, over its cell: a vertical drag from the press point moves the fader from where
// it is; the height of its track is the full range. The wheel steps it by STEP per notch (a value with steps: one
// step). Shift scales drag and wheel by FINE (not on touch). Two presses within DOUBLE ms reset it to its preset
// value. HOLD: ms a wheel notch counts from the notch before. In `edit` only the track grown by PAD px drives.
const FINE = 0.1
const STEP = 0.01
const DOUBLE = 400
const HOLD = 250
const PAD = 4
const TRACK = '[data-track]'
const props = defineProps<{ control: ControlState }>()
const area = new Area(TRACK, PAD)
const gesture = new Gesture(
  () => props.control,
  { horizontal: false, fine: FINE, step: STEP, double: DOUBLE, hold: HOLD },
  area,
)

// The track of the fader (`FaderTrack`) is in the cell around this element.
function pressed(event: PointerEvent): void {
  const track = (event.currentTarget as HTMLElement).parentElement?.querySelector(TRACK)
  if (track) gesture.pressed(event, track.clientHeight)
}
</script>

<template>
  <span
    class="drive absolute inset-0 touch-none"
    :class="{ 'cursor-ns-resize': area.shown.value, held: area.held.value, aimed: area.aimed.value }"
    @pointerdown="pressed"
    @pointermove="gesture.moved($event)"
    @pointerup="gesture.released($event)"
    @pointercancel="gesture.released($event)"
    @lostpointercapture="gesture.released($event)"
    @pointerleave="area.left()"
    @click="area.clicked($event)"
    @wheel="gesture.rolled($event)"
  />
</template>
