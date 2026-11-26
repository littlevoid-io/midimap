// Drop zones of the panel. The page owns the geometry: a point is looked up in the cells as they are laid out.
import { pointOf } from './gestures'
import type { Drop } from './protocol'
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

// A rectangle in pixels of the page.
export type Box = { left: number; top: number; width: number; height: number }

// The controls with a binding whose cell touches `box`, in the order of the page.
export function boundIn(box: Box): string[] {
  const cells = [...frame().tree.querySelectorAll('.bound')].filter(isCell)
  return cells.filter((cell) => touches(cell.getBoundingClientRect(), box)).map((cell) => cell.dataset.control)
}

function touches(cell: DOMRect, box: Box): boolean {
  const across = cell.left <= box.left + box.width && cell.right >= box.left
  return across && cell.top <= box.top + box.height && cell.bottom >= box.top
}
