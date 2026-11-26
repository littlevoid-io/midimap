// Drop zones of the panel. The page owns the geometry: a point is looked up in the cells as they are laid out.
import { pointOf } from './gestures'
import type { Drop } from './protocol'
import type { Footprint } from './select'
import { frame } from './state/frame'

// A control ('' for none), and whether a drop there inserts before it.
export type Zone = Pick<Drop, 'control' | 'insert'>
type Cell = HTMLElement & { dataset: { control: string } }

const EDGE = 0.25
// The gap between the cells of the grid, px.
export const GAP = 8
// Where a cell is looked for around a point (x offset, y offset, in the gap before the cell): at the point, then, for
// a point in a gap of the grid, right of it, below it and below right. So a drag never crosses a place without a
// control between two cells.
const NEAR = [
  [0, 0, false],
  [GAP, 0, true],
  [0, GAP, false],
  [GAP, GAP, true],
] as const

function isCell(element: Element): element is Cell {
  return element instanceof HTMLElement && element.dataset.control !== undefined
}

// The control at a point of the page: on the left edge of its cell, or in the gap before it, a drop inserts.
export function zoneAt(x: number, y: number): Zone {
  const { tree } = frame()
  for (const [right, down, gap] of NEAR) {
    // Every element at the point: a cell also counts under the tab of a group.
    const cell = tree.elementsFromPoint(x + right, y + down).find(isCell)
    if (!cell) continue
    const box = cell.getBoundingClientRect()
    return { control: cell.dataset.control, insert: gap || (x - box.left) / box.width < EDGE }
  }
  return { control: '', insert: false }
}

// The zone at a point of the panel in TouchDesigner (u, v from its bottom left).
export function panelZone(u: number, v: number): Zone {
  const { x, y } = pointOf(u, v, frame().element.getBoundingClientRect())
  return zoneAt(x, y)
}

// Every cell of a control as laid out, in the order of the page.
export function footprints(): Footprint[] {
  const cells = [...frame().tree.querySelectorAll('[data-control]')].filter(isCell)
  return cells.map((cell) => ({
    control: cell.dataset.control,
    bound: cell.classList.contains('bound'),
    edges: cell.getBoundingClientRect(),
  }))
}
