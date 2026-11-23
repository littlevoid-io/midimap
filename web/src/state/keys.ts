// Ctrl and Shift with a pointer event. The panel in TouchDesigner passes the page no keys: the host tells them.
import type { Keys } from '../protocol'
import type { Held } from '../select'
import { SELECTION } from '../selection'
import { act } from './panel'
import { performing } from './mode'
import { toggleNames } from './names'

let host: Held = { ctrl: false, shift: false }

export function told(message: Keys): void {
  host = message
}

// The keys the host holds over its panel.
export function hostKeys(): Held {
  return host
}

export function keysOf(event: MouseEvent): Held {
  return { ctrl: event.ctrlKey || event.metaKey || host.ctrl, shift: event.shiftKey || host.shift }
}

// Outside a text field: Delete or Backspace clears the selected bindings (not in `perform`), `?` shows or hides the
// control names.
function pressed(event: KeyboardEvent): void {
  if (event.target instanceof HTMLInputElement) return
  if ((event.key === 'Delete' || event.key === 'Backspace') && !performing.value) act('remove', SELECTION)
  if (event.key === '?') toggleNames()
}

export function watchKeys(): void {
  addEventListener('keydown', pressed)
}
