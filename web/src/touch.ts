// A control without a binding that is moved or pressed is touched: its cell draws the position in a neutral tone with
// the glow of a value change, until the glow fades.
import { ON, type Light } from './lights'
import type { ControlState } from './protocol'

function isTouch(before: ControlState | undefined, now: ControlState): boolean {
  if (!before || before.target || now.target) return false
  if (now.physical === null || now.physical === before.physical) return false
  return now.kind !== 'button' || now.physical >= ON
}

// The controls of `after` touched since `before`: unbound in both, at a new physical position (a button: pressed).
export function touchedIn(before: ControlState[], after: ControlState[]): string[] {
  const known = new Map(before.map((control) => [control.control, control]))
  return after.filter((control) => isTouch(known.get(control.control), control)).map((control) => control.control)
}

// The light of a touched control: its position from the bottom; a button lit.
export function touchLight(control: ControlState): Light {
  if (control.kind === 'button') return { shape: 'switch', on: true, hollow: false }
  return { shape: 'continuous', from: 0, to: control.physical ?? 0, origin: null }
}
