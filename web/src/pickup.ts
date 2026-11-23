// The pickup indicator of a bound encoder or fader: where the control is at the device, and, while it waits for soft
// takeover, the travel left to the position of its parameter. A control the host sets (an encoder of the XL3) is
// always where its parameter is: it has an indicator only while it waits. The virtual knob is where the parameter is:
// the position a drive of the page moves (`components/perform`).
import type { ControlState } from './protocol'

const KINDS = ['encoder', 'fader']

// `at`: the physical position; `travel`: the lower and the higher end of the travel left, null once picked up.
export type Pickup = { at: number; travel: [number, number] | null }

// Null while hidden, without a binding or a position, or before the control sent its position.
export function pickupOf(control: ControlState, shown: boolean): Pickup | null {
  const { physical, position } = control
  if (!shown || !control.target || physical === null || position === null) return null
  if (!KINDS.includes(control.kind) || (control.kind === 'encoder' && !control.pickup)) return null
  const ends: [number, number] = [Math.min(physical, position), Math.max(physical, position)]
  return { at: physical, travel: control.pickup ? ends : null }
}

// The position of the virtual knob of a bound encoder or fader: that of its parameter; null without one.
export function knobOf(control: ControlState): number | null {
  return control.target && KINDS.includes(control.kind) ? control.position : null
}

// The span of a vertical track from `from` to `to`, fractions from its bottom.
export function spanStyle(from: number, to: number): { bottom: string; height: string } {
  return { bottom: `${Math.min(from, to) * 100}%`, height: `${Math.abs(to - from) * 100}%` }
}
