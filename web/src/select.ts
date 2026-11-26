// Which controls a click or a rectangle selects.
import type { ControlState, Keys } from './protocol'

// The keys held with a pointer event.
export type Held = Pick<Keys, 'ctrl' | 'shift'>
// A rectangle in pixels of the page.
export type Box = { left: number; top: number; width: number; height: number }
// A cell as laid out: its control, whether it has a binding, and its edges in pixels of the page.
export interface Footprint {
  control: string
  bound: boolean
  edges: Pick<DOMRect, 'left' | 'right' | 'top' | 'bottom'>
}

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

function touches(edges: Footprint['edges'], box: Box): boolean {
  const across = edges.left <= box.left + box.width && edges.right >= box.left
  return across && edges.top <= box.top + box.height && edges.bottom >= box.top
}

// The selection after a rectangle `box` over `cells` (in the order of the page): it sweeps the bound cells it touches,
// edges included. The one rule of the drag (shown as selected) and of the release (sent to the host).
export function lassoed(selected: string[], cells: Footprint[], box: Box, held: Held): string[] {
  const names = cells.filter((cell) => cell.bound && touches(cell.edges, box)).map((cell) => cell.control)
  return swept(selected, names, held)
}
