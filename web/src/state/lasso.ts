// The selection rectangle: a drag from empty space of the map, or from a control without a binding, selects the
// bound controls it touches (`swept`: Ctrl adds them, Shift takes them out). A press without a drag is a click: on
// the control, or on empty space, which clears the selection.
import { ref } from 'vue'
import { boundIn, type Box } from '../zones'
import { THRESHOLD } from './drag'
import { keysOf } from './keys'
import { click, select, sweep } from './map'

// The rectangle while it is dragged, in pixels of the page.
export const box = ref<Box | null>(null)
let origin: { x: number; y: number; control: string } | null = null

// A press on empty space, or on `control`.
export function begin(event: PointerEvent, control = ''): void {
  origin = { x: event.clientX, y: event.clientY, control }
}

function stretch(event: PointerEvent): void {
  if (!origin) return
  const far = Math.hypot(event.clientX - origin.x, event.clientY - origin.y) > THRESHOLD
  if (!box.value && !far) return
  box.value = {
    left: Math.min(origin.x, event.clientX),
    top: Math.min(origin.y, event.clientY),
    width: Math.abs(event.clientX - origin.x),
    height: Math.abs(event.clientY - origin.y),
  }
}

function finish(event: PointerEvent): void {
  if (!origin) return
  const held = keysOf(event)
  if (box.value) sweep(boundIn(box.value), held)
  else if (origin.control) click(origin.control, held)
  else if (!held.ctrl && !held.shift) select([])
  cancel()
}

function cancel(): void {
  origin = null
  box.value = null
}

export function watchLasso(): void {
  addEventListener('pointermove', stretch)
  addEventListener('pointerup', finish)
  addEventListener('pointercancel', cancel)
}
