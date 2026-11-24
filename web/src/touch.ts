// A control without a binding that is moved or pressed is touched: its cell draws the position in a neutral tone. An
// encoder or a fader glows and fades with the glow; a button stays lit while it is held at the device.
import { ON, type Light } from './lights'
import type { ControlState } from './protocol'

// A button held down at the device.
export function isHeld(control: ControlState): boolean {
  return control.kind === 'button' && (control.physical ?? 0) >= ON
}

function isTouch(before: ControlState | undefined, now: ControlState): boolean {
  if (!before || before.target || now.target) return false
  if (now.physical === null || now.physical === before.physical) return false
  return now.kind !== 'button' || now.physical >= ON
}

function names(controls: ControlState[]): string[] {
  return controls.map((control) => control.control)
}

// The controls of `after` touched since `before`: unbound in both, at a new physical position (a button: pressed).
export function touchedIn(before: ControlState[], after: ControlState[]): string[] {
  const known = new Map(before.map((control) => [control.control, control]))
  return names(after.filter((control) => isTouch(known.get(control.control), control)))
}

// The buttons of `after` released at the device since `before`, whatever their binding: a press of an unbound button
// ends at its physical release, also after a layer change or a page turn bound the control.
export function releasedIn(before: ControlState[], after: ControlState[]): string[] {
  const held = new Set(names(before.filter(isHeld)))
  return names(after.filter((control) => held.has(control.control) && !isHeld(control)))
}

// The light of a touched control: its position from the bottom; a button lit.
export function touchLight(control: ControlState): Light {
  if (control.kind === 'button') return { shape: 'switch', on: true, hollow: false }
  return { shape: 'continuous', from: 0, to: control.physical ?? 0, origin: null }
}
