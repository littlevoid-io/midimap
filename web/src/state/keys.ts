// Ctrl and Shift with a pointer or key event. The panel in TouchDesigner passes the page no keys: the host tells them.
import { useEventListener } from '@vueuse/core'
import type { Keys } from '../protocol'
import type { Held } from '../select'
import { SELECTION } from '../selection'
import { frame } from './frame'
import { act, acting } from './panel'
import { performing } from './mode'
import { toggleNames } from './names'
import { tools } from './tools'
import { keyed } from './preview'

let host: Held = { ctrl: false, shift: false }

export function told(message: Keys): void {
  host = message
}

// The keys the host holds over its panel.
export function hostKeys(): Held {
  return host
}

export function keysOf(event: Pick<MouseEvent, 'ctrlKey' | 'metaKey' | 'shiftKey'>): Held {
  return { ctrl: event.ctrlKey || event.metaKey || host.ctrl, shift: event.shiftKey || host.shift }
}

// Ctrl or Cmd with C, X or V: copy, cut (a copy, then a clear) or paste of the selected bindings; the clipboard is
// the host's, not the system's.
function clipboard(event: KeyboardEvent): void {
  const key = event.key.toLowerCase()
  if (!(event.ctrlKey || event.metaKey) || !['c', 'x', 'v'].includes(key)) return
  event.preventDefault()
  if (key === 'v') return keyed(acting('paste', SELECTION))
  if (performing.value) return
  act('copy', SELECTION)
  if (key === 'x' && tools.value.clear) act('remove', SELECTION)
}

// Outside a text field: Delete or Backspace clears the selected bindings of the layer shown (not in `perform`), `?` shows or hides the
// control names, Ctrl or Cmd with C, X or V copies, cuts or pastes (a paste in `perform`: the host refuses it, with a note).
function pressed(event: KeyboardEvent): void {
  if (event.target instanceof HTMLInputElement) return
  const clears = event.key === 'Delete' || event.key === 'Backspace'
  if (clears && !performing.value && tools.value.clear) act('remove', SELECTION)
  if (event.key === '?') toggleNames()
  clipboard(event)
}

// While the panel is mounted (call in its setup): the keys of the window, or of the panel's own element.
export function watchKeys(): void {
  useEventListener<KeyboardEvent>(frame().keys, 'keydown', pressed)
}
