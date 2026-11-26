// The light of a control, by the type of its binding. One vocabulary on every kind: a float is continuous (from its
// origin when its range crosses zero), an int fills segments up to its value, a menu lights one segment, a toggle is
// solid when on and dim when off, a pulse, a momentary and an action are hollow at rest and solid while on. A switch is
// on by the `index` of its value (1), not by the position of its control: an encoder on a pulse shows off at rest.
import styles from '../../spec/styles.json'
import type { ControlState } from './protocol'

// Segments a kind draws at most: more steps draw an int as a float and a menu as a window that follows its item.
export const LIMITS: Record<string, number> = { encoder: 8, fader: 16, button: 5 }
// Light types drawn hollow at rest: the held styles (`pulse`, `momentary`) and an action.
const HELD = [...styles.held, 'action']
// A position from here on is on.
export const ON = 0.5

export type Segment = { lit: boolean; faded: boolean }
export type Light =
  | { shape: 'none' }
  | { shape: 'continuous'; from: number; to: number; origin: number | null }
  | { shape: 'segments'; segments: Segment[] }
  | { shape: 'switch'; on: boolean; hollow: boolean }

// The part of `count` items a window of `limit` shows: it keeps `index` inside, one item from its ends where it can.
// `before`, `after`: items are left out there.
export function windowed(count: number, index: number, limit: number) {
  const size = Math.min(count, limit)
  const start = Math.min(Math.max(index - Math.floor((size - 1) / 2), 0), count - size)
  return { start, size, before: start > 0, after: start + size < count }
}

function menu(steps: number, index: number, limit: number): Segment[] {
  const { start, size, before, after } = windowed(steps, index, limit)
  return Array.from({ length: size }, (_, offset) => ({
    lit: start + offset === index,
    faded: (offset === 0 && before) || (offset === size - 1 && after),
  }))
}

function filled(steps: number, index: number): Segment[] {
  return Array.from({ length: steps }, (_, step) => ({ lit: step <= index, faded: false }))
}

function continuous(control: ControlState): Light {
  const to = control.position ?? 0
  return { shape: 'continuous', from: control.origin ?? 0, to, origin: control.origin }
}

export function lightOf(control: ControlState): Light {
  if (!control.target) return { shape: 'none' }
  // An action has no value: it is on by its position (a press).
  const on = control.type === 'action' ? (control.position ?? 0) >= ON : control.index === 1
  if (control.type === 'toggle') return { shape: 'switch', on, hollow: false }
  if (HELD.includes(control.type)) return { shape: 'switch', on, hollow: true }
  const limit = LIMITS[control.kind] ?? 0
  const index = control.index ?? 0
  if (control.type === 'menu') return { shape: 'segments', segments: menu(control.steps, index, limit) }
  if (control.type === 'int' && control.steps <= limit)
    return { shape: 'segments', segments: filled(control.steps, index) }
  return continuous(control)
}

// The light of a button whose printed icon is the light: neutral without a binding, hollow at rest for a pulse, a
// momentary and an action, else lit from dim at `level` 0 to full at 1 (a switch is 0 or 1, a value its position).
export type IconLight = { state: 'none' | 'hollow' | 'level'; level: number }

// `light`: the light of the button (`lightOf`, or that of a touch); `position`: its value.
export function iconLightOf(light: Light, position: number | null): IconLight {
  if (light.shape === 'none') return { state: 'none', level: 0 }
  if (light.shape !== 'switch') return { state: 'level', level: position ?? 0 }
  if (light.hollow && !light.on) return { state: 'hollow', level: 0 }
  return { state: 'level', level: light.on ? 1 : 0 }
}
