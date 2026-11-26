// The selection rectangle: a drag from empty space of the page (header, footer, gaps and margins included), or from a
// control without a binding, selects the bound controls it touches (`swept`: Ctrl adds them, Shift takes them out). A
// press without a drag is a click: on the control, or on empty space, which clears the selection.
import { useEventListener } from '@vueuse/core'
import { ref } from 'vue'
import { boundIn, type Box } from '../zones'
import { THRESHOLD } from './drag'
import { keysOf } from './keys'
import { click, select, sweep } from './panel'
import { performing } from './mode'

// Elements with a press of their own: they start no rectangle. A cell is a button too; one without a binding does.
const INTERACTIVE = 'button, input, textarea, select, a[href], [role="button"], [role="toolbar"]'

// The rectangle while it is dragged, in pixels of the page.
export const box = ref<Box | null>(null)
let origin: { x: number; y: number; control: string } | null = null

// The control a press on `element` starts from: '' for empty space, null for an element with its own press.
function originOf(element: Element): string | null {
  const hit = element.closest(INTERACTIVE)
  if (!hit) return ''
  const control = hit.getAttribute('data-control')
  return control !== null && !hit.classList.contains('bound') ? control : null
}

// A press of the first button anywhere on the page (one listener on its root). Nothing is selected in `perform`.
export function begin(event: PointerEvent): void {
  if (event.button !== 0 || performing.value || !(event.target instanceof Element)) return
  const control = originOf(event.target)
  if (control !== null) origin = { x: event.clientX, y: event.clientY, control }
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

// While the panel is mounted (call in its setup).
export function watchLasso(): void {
  useEventListener('pointermove', stretch)
  useEventListener('pointerup', finish)
  useEventListener('pointercancel', cancel)
}
