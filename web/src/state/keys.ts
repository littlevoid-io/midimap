// Ctrl and Shift with a pointer event. The panel in TouchDesigner passes the page no keys: the host tells them.
import type { Keys } from '../protocol'
import type { Held } from '../select'

let host: Held = { ctrl: false, shift: false }

export function told(message: Keys): void {
  host = message
}

export function keysOf(event: MouseEvent): Held {
  return { ctrl: event.ctrlKey || event.metaKey || host.ctrl, shift: event.shiftKey || host.shift }
}
