// The selection rectangle: a drag from empty space of the page (header, footer, gaps and margins included), or from a
// control without a binding, selects the bound controls it touches (`lassoed`: Ctrl adds them, Shift takes them out).
// While it is dragged the cells show what its release would select (`chosen`); the host hears only of the release. A
// press without a drag is a click: on the control, or on empty space, which clears the selection.
import { useEventListener } from '@vueuse/core'
import { ref } from 'vue'
import { lassoed, type Box, type Held } from '../select'
import { footprints } from '../zones'
import { THRESHOLD } from './drag'
import { frame } from './frame'
import { keysOf } from './keys'
import { click, select, snapshot } from './panel'
import { performing } from './mode'

// Elements with a press of their own: they start no rectangle. A cell is a button too; one without a binding does.
const INTERACTIVE = 'button, input, textarea, select, a[href], [role="button"], [role="toolbar"]'

// The rectangle while it is dragged, in pixels of the page.
export const box = ref<Box | null>(null)
// The controls shown as selected in place of the host's selection: while the rectangle is dragged, and after its
// release until the next state (else the selection from before would show for a moment); else null.
export const chosen = ref<string[] | null>(null)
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

// What a release of `rectangle` with `held` selects.
function outcome(rectangle: Box, held: Held): string[] {
  return lassoed(snapshot.value?.selected ?? [], footprints(), rectangle, held)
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
  chosen.value = outcome(box.value, keysOf(event))
}

// Ctrl or Shift pressed or let go while the rectangle is dragged: the cells show the release with those keys.
function rekey(event: KeyboardEvent): void {
  if (box.value) chosen.value = outcome(box.value, keysOf(event))
}

function finish(event: PointerEvent): void {
  if (!origin) return
  const held = keysOf(event)
  const swept = box.value && outcome(box.value, held)
  if (swept) select(swept)
  else if (origin.control) click(origin.control, held)
  else if (!held.ctrl && !held.shift) select([])
  end(swept)
}

// The drag is over; `kept` shows until the next state (null: the host's selection shows).
function end(kept: string[] | null): void {
  origin = null
  box.value = null
  chosen.value = kept
}

// A new state of the host: the selection it holds shows again, unless a rectangle is dragged.
export function landed(): void {
  if (!box.value) chosen.value = null
}

// While the panel is mounted (call in its setup).
export function watchLasso(): void {
  useEventListener('pointermove', stretch)
  useEventListener('pointerup', finish)
  useEventListener('pointercancel', () => end(null))
  useEventListener<KeyboardEvent>(frame().keys, ['keydown', 'keyup'], rekey)
}
