// Ctrl and Shift with a pointer event. The panel in TouchDesigner passes the page no keys: the host tells them.
import type { Keys } from '../protocol'
import type { Held } from '../select'
import { SELECTION } from '../selection'
import { act } from './map'
import { toggleNames } from './names'

let host: Held = { ctrl: false, shift: false }

export function told(message: Keys): void {
  host = message
}

export function keysOf(event: MouseEvent): Held {
  return { ctrl: event.ctrlKey || event.metaKey || host.ctrl, shift: event.shiftKey || host.shift }
}

// Outside a text field: Delete or Backspace clears the selected bindings, `?` shows or hides the control names.
function pressed(event: KeyboardEvent): void {
  if (event.target instanceof HTMLInputElement) return
  if (event.key === 'Delete' || event.key === 'Backspace') act('remove', SELECTION)
  if (event.key === '?') toggleNames()
}

export function watchKeys(): void {
  addEventListener('keydown', pressed)
}
