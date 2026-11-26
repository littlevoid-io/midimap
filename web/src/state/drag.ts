// Drags over the panel. Inside the page: a bound cell dragged onto another control moves its binding there (one of
// several selected cells: all their bindings, to that control and the ones after it); the name
// of selected bindings in the tab drags them the same way. The tab of a group, dragged by its label, moves the group
// to start at a control. From the host: `hover`, `leave` and
// `locate` (items of TouchDesigner over the panel). Every drag previews its edit.
import { useEventListener } from '@vueuse/core'
import { ref } from 'vue'
import { dragEdit } from '../edits'
import type { Hover, Locate, Target } from '../protocol'
import { panelZone, zoneAt, type Zone } from '../zones'
import { send } from './host'
import { pins, select } from './panel'
import { preview, settle } from './preview'

// How far the pointer moves from its press before it drags, px.
export const THRESHOLD = 6
// The control with the insert bar: a drop inserts before it. '' for none.
export const insert = ref('')
// What is dragged inside the page, once the pointer is THRESHOLD away from its press.
export const dragged = ref<Target | null>(null)
// An item of the host is over the panel (`hover` until `leave` or `locate`).
export const dropping = ref(false)
let drag: { target: Target; x: number; y: number; active: boolean } | null = null

// Marks `zone` as the place of an insert. No mark: null, a drop that replaces (the preview marks what it changes),
// or a pinned control (a drop there does nothing).
function mark(zone: Zone | null, inserts = true): void {
  insert.value = zone && inserts && zone.insert && !pins.value.has(zone.control) ? zone.control : ''
}

// A press on `target`: it is dragged once the pointer is THRESHOLD away.
export function press(target: Target, event: PointerEvent): void {
  drag = { target, x: event.clientX, y: event.clientY, active: false }
}

function move(event: PointerEvent): void {
  if (!drag) return
  drag.active ||= Math.hypot(event.clientX - drag.x, event.clientY - drag.y) > THRESHOLD
  if (!drag.active) return
  dragged.value = drag.target
  const zone = zoneAt(event.clientX, event.clientY)
  mark(zone, drag.target.kind === 'control')
  preview(dragEdit(drag.target, zone))
}

// The pointer is released: a drag sends its edit and selects the control it ends on. Its marks stay (`settle`).
function end(event: PointerEvent): void {
  const edit = drag?.active ? dragEdit(drag.target, zoneAt(event.clientX, event.clientY)) : null
  if (!edit) return cancel()
  drag = null
  dragged.value = null
  mark(null)
  settle()
  send(edit)
  select([edit.control])
}

function cancel(): void {
  drag = null
  dragged.value = null
  mark(null)
  preview(null)
}

// Pointer events: mouse, touch and pen, on the window: a drag goes on beyond the panel. The browser cancels a drag it
// takes over. While the panel is mounted (call in its setup).
export function watchDrags(): void {
  useEventListener('pointermove', move)
  useEventListener('pointerup', end)
  useEventListener('pointercancel', cancel)
}

export function hover(message: Hover): void {
  const zone = panelZone(message.u, message.v)
  dropping.value = true
  mark(zone, message.insert)
  preview({ type: 'drop', ...zone })
}

export function leave(): void {
  dropping.value = false
  mark(null)
  preview(null)
}

// The drop of the host: the page answers with the zone at its point.
export function locate(message: Locate): void {
  dropping.value = false
  mark(null)
  settle()
  send({ type: 'hit', id: message.id, ...panelZone(message.u, message.v) })
}
