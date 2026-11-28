// The light of a control, by the type of its binding. One vocabulary on every kind: a float is continuous (from its
// origin when its range crosses zero), an int fills segments up to its value, a menu lights one segment, a toggle is
// solid when on and dim when off, a pulse, a momentary and an action are hollow at rest and solid while on. A switch is
// on by the `index` of its value (1), not by the position of its control: an encoder on a pulse shows off at rest.
import styles from '../../spec/styles.json'
import type { ControlState } from './protocol'

// Segments a kind draws at most: more steps draw an int as a float and a menu as a window that follows its item.
export const LIMITS: Record<string, number> = { encoder: 12, fader: 24, button: 5 }
// Light types drawn hollow at rest: the held styles (`pulse`, `momentary`) and an action.
const HELD = [...styles.held, 'action']
// A position from here on is on.
export const ON = 0.5

// `faded`: how far an unlit segment is muted where the window of a menu cuts items off: 0 not, 2 the most.
export type Segment = { lit: boolean; faded: 0 | 1 | 2 }
// Segments kept between the lit one and a cut end of the window, each more muted towards the end.
const AHEAD = 2
// The last move of a menu's window: towards the end (1) or the start (-1), and how many moves there were.
export type Shift = { direction: 1 | -1; count: number }
export type Light =
  | { shape: 'none' }
  | { shape: 'continuous'; from: number; to: number; origin: number | null }
  | { shape: 'segments'; segments: Segment[]; shift?: Shift }
  | { shape: 'switch'; on: boolean; hollow: boolean }

// The part of `count` items a window of `limit` shows, from where it started before (`start`): it moves only once
// fewer than `AHEAD` items show beyond `index` and more lie there. `before`, `after`: items are left out there.
export function windowed(count: number, index: number, limit: number, start = 0) {
  const size = Math.min(count, limit)
  const moved = Math.max(Math.min(start, index - AHEAD), index - size + 1 + AHEAD)
  const first = Math.min(Math.max(moved, 0), count - size)
  return { start: first, size, before: first > 0, after: first + size < count }
}

// How far the segment at `offset` of a window of `size` is muted: the `AHEAD` segments at a cut end, the last the most.
function muted(offset: number, size: number, before: boolean, after: boolean): 0 | 1 | 2 {
  const [head, tail] = [before ? AHEAD - offset : 0, after ? AHEAD - (size - 1 - offset) : 0]
  return Math.max(head, tail, 0) as 0 | 1 | 2
}

function menu(steps: number, index: number, limit: number, start: number): Segment[] {
  const { start: first, size, before, after } = windowed(steps, index, limit, start)
  return Array.from({ length: size }, (_, offset) => ({
    lit: first + offset === index,
    faded: first + offset === index ? 0 : muted(offset, size, before, after),
  }))
}

// After a move of the window, the unlit segments ahead of the lit one pulse in turn, the furthest first (0); null:
// no pulse.
export function pulses(segments: Segment[], shift: Shift | undefined): (number | null)[] {
  const lit = segments.findIndex((segment) => segment.lit)
  const ahead = segments.map((_, index) => (lit < 0 ? 0 : (index - lit) * (shift?.direction ?? 0)))
  const furthest = Math.max(...ahead)
  return ahead.map((distance) => (distance > 0 ? furthest - distance : null))
}

function filled(steps: number, index: number): Segment[] {
  return Array.from({ length: steps }, (_, step) => ({ lit: step <= index, faded: 0 }))
}

function continuous(control: ControlState): Light {
  const to = control.position ?? 0
  return { shape: 'continuous', from: control.origin ?? 0, to, origin: control.origin }
}

// `start`: where the window of a menu started before (`windowed`); `shift`: its last move.
export function lightOf(control: ControlState, start = 0, shift?: Shift): Light {
  if (!control.target) return { shape: 'none' }
  // An action has no value: it is on by its position (a press).
  const on = control.type === 'action' ? (control.position ?? 0) >= ON : control.index === 1
  if (control.type === 'toggle') return { shape: 'switch', on, hollow: false }
  if (HELD.includes(control.type)) return { shape: 'switch', on, hollow: true }
  const limit = LIMITS[control.kind] ?? 0
  const index = control.index ?? 0
  if (control.type === 'menu') return { shape: 'segments', segments: menu(control.steps, index, limit, start), shift }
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
