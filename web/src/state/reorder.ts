// Page thumbs dragged to a new place among the pages, as the drags of the cells (`drag.ts`): a press holds a thumb,
// with the cursor of a drag; once the pointer is THRESHOLD away it drags, and the release moves the page to where
// it lands (`landing`). A release before that is a click: it shows the page. The thumb captures the pointer, so
// mouse, touch and pen drag alike, also beyond the overview.
import { useEventListener } from '@vueuse/core'
import { ref } from 'vue'
import { landing } from '../reorder'
import { THRESHOLD } from './drag'
import { movePage, show } from './pages'

// The page whose thumb is pressed, from 1; 0 for none.
export const held = ref(0)
// The place the held page lands at, from 1, once it is dragged; 0 before.
export const place = ref(0)
let press: { pointer: number; x: number; y: number; centers: number[] } | null = null
// The last press dragged a thumb: the click that follows it shows no page. A new press clears it.
let dragged = false

// A press on the thumb of `page`; `centers`: the centers of the thumbs of the pages with rows, px.
export function grab(page: number, event: PointerEvent, centers: number[]): void {
  ;(event.currentTarget as Element).setPointerCapture(event.pointerId)
  press = { pointer: event.pointerId, x: event.clientX, y: event.clientY, centers }
  held.value = page
}

function move(event: PointerEvent): void {
  if (press?.pointer !== event.pointerId) return
  if (!place.value && Math.hypot(event.clientX - press.x, event.clientY - press.y) <= THRESHOLD) return
  place.value = landing(event.clientX, press.centers, held.value)
}

function end(event: PointerEvent): void {
  if (press?.pointer !== event.pointerId) return
  const [page, to] = [held.value, place.value]
  dragged = to > 0
  cancel(event)
  if (dragged && to !== page) movePage(page, to)
}

function cancel(event: PointerEvent): void {
  if (press?.pointer !== event.pointerId) return
  press = null
  held.value = 0
  place.value = 0
}

// A click on the thumb of `page`: shows the page, unless the press it ends dragged. Enter and Space always show it.
export function clicked(page: number, event: MouseEvent): void {
  if (!dragged || event.detail === 0) show(page)
}

// While the panel is mounted (call in its setup).
export function watchReorder(): void {
  useEventListener('pointerdown', () => (dragged = false), true)
  useEventListener('pointermove', move)
  useEventListener('pointerup', end)
  useEventListener('pointercancel', cancel)
}
