<script setup lang="ts">
import type { ControlState } from '../../protocol'
import { driveAtOnce } from '../../state/drive'
import { Area } from './area'

// The gesture of a button in `perform`, over its cell: PRESSED on pointerdown, RELEASED when the pointer is released,
// cancelled or loses its capture. The host makes a toggle, menu or action of it. In `edit` only the light (LED or
// printed icon) grown by PAD px drives.
const PRESSED = 1
const RELEASED = 0
const PAD = 4
const props = defineProps<{ control: ControlState }>()
const area = new Area('[data-led]', PAD)
// The pointer that holds the button; null while it is up.
let pointer: number | null = null

function pressed(event: PointerEvent): void {
  if (!area.takes(event) || pointer !== null) return
  pointer = event.pointerId
  ;(event.currentTarget as HTMLElement).setPointerCapture(event.pointerId)
  area.hold(true)
  driveAtOnce(props.control.control, PRESSED)
}

function released(event: PointerEvent): void {
  if (pointer !== event.pointerId) return
  pointer = null
  area.hold(false)
  driveAtOnce(props.control.control, RELEASED)
}
</script>

<template>
  <span
    class="drive absolute inset-0 touch-none"
    :class="{ 'cursor-pointer': area.shown.value, held: area.held.value, aimed: area.aimed.value }"
    @pointerdown="pressed"
    @pointermove="area.hovered($event)"
    @pointerup="released"
    @pointercancel="released"
    @lostpointercapture="released"
    @pointerleave="area.left()"
    @click="area.clicked($event)"
  />
</template>
