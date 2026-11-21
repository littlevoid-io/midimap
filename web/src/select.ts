// Which controls a click or a rectangle selects.
import type { ControlState, Keys } from './protocol'

// The keys held with a pointer event.
export type Held = Pick<Keys, 'ctrl' | 'shift'>

function between(value: number, one: number, other: number): boolean {
  return value >= Math.min(one, other) && value <= Math.max(one, other)
}

// Shift click: the bound controls in the rows and columns from `from` to `to`, both included.
export function ranged(controls: ControlState[], from: ControlState, to: ControlState): string[] {
  const inside = controls.filter(
    (control) =>
      control.target && between(control.row, from.row, to.row) && between(control.column, from.column, to.column),
  )
  return inside.map((control) => control.control)
}

// Ctrl click: `name` joins `selected`, or leaves it.
export function toggled(selected: string[], name: string): string[] {
  return selected.includes(name) ? selected.filter((other) => other !== name) : [...selected, name]
}

// A rectangle over `names`: they are the selection. With Shift they leave `selected`, with Ctrl they join it.
export function swept(selected: string[], names: string[], held: Held): string[] {
  if (held.shift) return selected.filter((name) => !names.includes(name))
  return held.ctrl ? [...new Set([...selected, ...names])] : names
}
